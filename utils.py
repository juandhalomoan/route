"""
============================================================================
UTILITY FUNCTIONS MODULE - FIXED VERSION
Enhanced URL parsing for all Google Maps formats
============================================================================
"""
import streamlit as st
import requests
import re
import asyncio
import aiohttp
from math import radians, sin, cos, asin, sqrt
from typing import Tuple, List, Dict, Optional
from config import CONFIG

# ============================================================================
# DISTANCE CALCULATION
# ============================================================================
def haversine(point1: Tuple[float, float], point2: Tuple[float, float]) -> float:
    """
    Calculate distance between two points using Haversine formula
    """
    lat1, lon1 = map(radians, point1)
    lat2, lon2 = map(radians, point2)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    return 2 * CONFIG.EARTH_RADIUS * asin(sqrt(a))

# ============================================================================
# COORDINATE EXTRACTION (CACHED) - FIXED VERSION
# ============================================================================
@st.cache_data(ttl=CONFIG.CACHE_TTL, show_spinner=False)
def extract_coordinates(url: str) -> Tuple[Optional[float], Optional[float]]:
    """
    Extract lat/lon from Google Maps URL with enhanced pattern matching
    Supports multiple formats:
    - Desktop: @lat,lng
    - Mobile: !3dlat!4dlng
    - Place: /place/Name/@lat,lng
    - Query: ?q=lat,lng
    - Data: !2dlat!3dlng or !1dlat!2dlng
    """
    if not url or not url.strip():
        return None, None
    
    try:
        # Follow redirects to get final URL
        response = requests.get(
            url, 
            allow_redirects=True, 
            timeout=CONFIG.REQUEST_TIMEOUT,
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
        )
        final_url = response.url
        
        # Debug: tampilkan URL final
        st.info(f"🔍 URL Final: {final_url[:100]}...")
        
        # Extended pattern list - ordered by reliability
        patterns = [
            # Pattern 1: Standard @lat,lng (paling umum di desktop)
            r'@(-?\d+\.?\d*),(-?\d+\.?\d*)',
            
            # Pattern 2: !3d!4d format (Android app)
            r'!3d(-?\d+\.?\d*)!4d(-?\d+\.?\d*)',
            
            # Pattern 3: Query parameter q=lat,lng
            r'[?&]q=(-?\d+\.?\d*),(-?\d+\.?\d*)',
            
            # Pattern 4: /place/ format dengan koordinat
            r'/place/[^/]+/@(-?\d+\.?\d*),(-?\d+\.?\d*)',
            
            # Pattern 5: Data format !2d!3d
            r'!2d(-?\d+\.?\d*)!3d(-?\d+\.?\d*)',
            
            # Pattern 6: Alternative data format !1d!2d
            r'!1d(-?\d+\.?\d*)!2d(-?\d+\.?\d*)',
            
            # Pattern 7: Center parameter
            r'center=(-?\d+\.?\d*),(-?\d+\.?\d*)',
            
            # Pattern 8: ll parameter (latitude longitude)
            r'[?&]ll=(-?\d+\.?\d*),(-?\d+\.?\d*)',
        ]
        
        for i, pattern in enumerate(patterns, 1):
            match = re.search(pattern, final_url)
            if match:
                lat = float(match.group(1))
                lng = float(match.group(2))
                
                # Validate coordinates are in valid range
                if -90 <= lat <= 90 and -180 <= lng <= 180:
                    st.success(f"✅ Pattern #{i} berhasil: {lat:.6f}, {lng:.6f}")
                    return lat, lng
                else:
                    st.warning(f"⚠️ Pattern #{i} dapat koordinat tapi di luar range")
                    continue
        
        # If all patterns fail, try to parse from page content
        st.warning("⚠️ Tidak ditemukan koordinat di URL, mencoba parse HTML...")
        lat, lng = extract_from_html(response.text)
        if lat and lng:
            st.success(f"✅ Berhasil dari HTML: {lat:.6f}, {lng:.6f}")
            return lat, lng
            
        st.error("❌ Tidak dapat menemukan koordinat dari URL ini")
        return None, None
        
    except requests.Timeout:
        st.warning(f"⏱️ Timeout untuk URL: {url[:50]}...")
        return None, None
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
        return None, None

def extract_from_html(html_content: str) -> Tuple[Optional[float], Optional[float]]:
    """
    Extract coordinates from HTML page content as fallback
    """
    try:
        # Look for coordinates in meta tags or script tags
        patterns = [
            r'"lat":(-?\d+\.?\d*),"lng":(-?\d+\.?\d*)',
            r'"latitude":(-?\d+\.?\d*),"longitude":(-?\d+\.?\d*)',
            r'center:\s*\{lat:(-?\d+\.?\d*),lng:(-?\d+\.?\d*)\}',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, html_content)
            if match:
                lat = float(match.group(1))
                lng = float(match.group(2))
                if -90 <= lat <= 90 and -180 <= lng <= 180:
                    return lat, lng
        
        return None, None
    except:
        return None, None

@st.cache_data(ttl=CONFIG.CACHE_TTL, show_spinner=False)
def extract_address(url: str) -> str:
    """Extract address from Google Maps URL with caching"""
    try:
        response = requests.get(
            url, 
            allow_redirects=True, 
            timeout=CONFIG.REQUEST_TIMEOUT
        )
        
        # Try to get from title
        title_match = re.search(r'<title>(.*?)</title>', response.text)
        if title_match:
            address = title_match.group(1).replace(" - Google Maps", "").strip()
            # Clean up the address
            if "@" not in address and "Google" not in address:
                return address[:100]  # Limit to 100 chars
        
        # Try to get from URL path
        place_match = re.search(r'/place/([^/@]+)', response.url)
        if place_match:
            place_name = place_match.group(1).replace('+', ' ')
            return place_name[:100]
            
        return "Lokasi dari Maps"
    except:
        return "Lokasi dari Maps"

# ============================================================================
# ASYNC BATCH PROCESSING
# ============================================================================
async def fetch_single_coordinate(session: aiohttp.ClientSession, url: str) -> Tuple[Optional[float], Optional[float]]:
    """Async fetch single coordinate"""
    try:
        async with session.get(url, timeout=CONFIG.REQUEST_TIMEOUT, allow_redirects=True) as response:
            final_url = str(response.url)
            
            patterns = [
                r'@(-?\d+\.?\d*),(-?\d+\.?\d*)',
                r'!3d(-?\d+\.?\d*)!4d(-?\d+\.?\d*)',
                r'[?&]q=(-?\d+\.?\d*),(-?\d+\.?\d*)',
                r'!2d(-?\d+\.?\d*)!3d(-?\d+\.?\d*)',
            ]
            
            for pattern in patterns:
                match = re.search(pattern, final_url)
                if match:
                    lat = float(match.group(1))
                    lng = float(match.group(2))
                    if -90 <= lat <= 90 and -180 <= lng <= 180:
                        return lat, lng
            return None, None
    except:
        return None, None

async def extract_coordinates_batch(urls: List[str]) -> List[Tuple[Optional[float], Optional[float]]]:
    """
    Extract coordinates from multiple URLs in parallel
    Much faster than sequential processing
    """
    async with aiohttp.ClientSession() as session:
        tasks = [fetch_single_coordinate(session, url) for url in urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Handle exceptions
        processed_results = []
        for result in results:
            if isinstance(result, Exception):
                processed_results.append((None, None))
            else:
                processed_results.append(result)
        
        return processed_results

# ============================================================================
# METRICS CALCULATION
# ============================================================================
@st.cache_data(show_spinner=False)
def calculate_metrics(distance: float) -> Dict:
    """Calculate trip metrics with caching"""
    return {
        'distance': round(distance, 2),
        'duration': int((distance / CONFIG.SPEED_KMH) * 60),
        'fuel': round(distance / CONFIG.FUEL_KM_PER_LITER, 2),
        'cost': int((distance / CONFIG.FUEL_KM_PER_LITER) * CONFIG.FUEL_PRICE)
    }

# ============================================================================
# URL GENERATION
# ============================================================================
def gmaps_url(origin: Tuple[float, float], destination: Tuple[float, float]) -> str:
    """Generate Google Maps direction URL"""
    return (f"https://www.google.com/maps/dir/?api=1"
            f"&origin={origin[0]},{origin[1]}"
            f"&destination={destination[0]},{destination[1]}"
            f"&travelmode=driving")

def gmaps_location_url(lat: float, lon: float) -> str:
    """Generate Google Maps location URL"""
    return f"https://www.google.com/maps?q={lat},{lon}"

# ============================================================================
# URL VALIDATOR
# ============================================================================
def validate_google_maps_url(url: str) -> Tuple[bool, str]:
    """
    Validate if URL is a valid Google Maps URL
    Returns (is_valid, message)
    """
    if not url or not url.strip():
        return False, "URL kosong"
    
    valid_domains = [
        'maps.google.com',
        'www.google.com/maps',
        'goo.gl/maps',
        'maps.app.goo.gl',
        'google.com/maps'
    ]
    
    url_lower = url.lower()
    if any(domain in url_lower for domain in valid_domains):
        return True, "URL valid"
    else:
        return False, "Bukan URL Google Maps yang valid"

# ============================================================================
# DATA EXPORT UTILITIES
# ============================================================================
def generate_whatsapp_text(trips: List[Dict], totals: Dict, timestamp: str) -> str:
    """Generate formatted WhatsApp message"""
    lines = [
        "🚚 *RUTE DELIVERY OPTIMAL*",
        f"📅 {timestamp}",
        "=" * 30,
        ""
    ]
    
    for trip in trips:
        emoji = "🟢" if trip['type'] == 'pickup' else "🔴"
        lines.extend([
            f"*{trip['step']}. {emoji} {trip['action']}*",
            f"📍 {trip['address']}",
            f"🛣️ {trip['distance']:.2f} km • ⏱️ {trip['duration']} mnt • 💰 Rp {trip['cost']:,}",
            f"🗺️ {trip['location_url']}",
            ""
        ])
    
    lines.extend([
        "=" * 30,
        "📊 *RINGKASAN TOTAL*",
        "",
        f"🛣️ Total Jarak: *{totals['distance']} km*",
        f"⏱️ Total Waktu: *{totals['duration']} menit*",
        f"⛽ Total BBM: *{totals['fuel']} L*",
        f"💰 Total Biaya: *Rp {totals['cost']:,}*",
        "",
        "_Dibuat dengan Smart Route Pro_ 🚚"
    ])
    
    return "\n".join(lines)

def prepare_export_dataframe(trips: List[Dict]):
    """Prepare data for CSV/Excel export"""
    export_data = []
    for trip in trips:
        export_data.append({
            'No': trip['step'],
            'Aksi': trip['action'],
            'Alamat': trip['address'],
            'Jarak (km)': trip['distance'],
            'Waktu (mnt)': trip['duration'],
            'Bensin (L)': trip['fuel'],
            'Biaya (Rp)': trip['cost'],
            'Total KM': trip['cumulative_km'],
            'Link Lokasi': trip['location_url'],
            'Link Navigasi': trip['direction_url']
        })
    return export_data
