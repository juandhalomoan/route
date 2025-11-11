"""
============================================================================
UTILITY FUNCTIONS MODULE - ANDROID FIX
Enhanced untuk handle URL dari Android Google Maps app
============================================================================
"""
import streamlit as st
import requests
import re
from math import radians, sin, cos, asin, sqrt
from typing import Tuple, List, Dict, Optional
from urllib.parse import unquote
from config import CONFIG

# ============================================================================
# DISTANCE CALCULATION
# ============================================================================
def haversine(point1: Tuple[float, float], point2: Tuple[float, float]) -> float:
    """Calculate distance between two points using Haversine formula"""
    lat1, lon1 = map(radians, point1)
    lat2, lon2 = map(radians, point2)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    return 2 * CONFIG.EARTH_RADIUS * asin(sqrt(a))

# ============================================================================
# COORDINATE EXTRACTION - ANDROID COMPATIBLE
# ============================================================================
@st.cache_data(ttl=CONFIG.CACHE_TTL, show_spinner=False)
def extract_coordinates(url: str) -> Tuple[Optional[float], Optional[float]]:
    """
    Extract lat/lon from Google Maps URL
    
    PROBLEM: Android app menghasilkan URL yang berbeda dari browser
    
    SOLUTION: Multiple redirect following dengan berbagai pattern
    """
    if not url or not url.strip():
        return None, None
    
    try:
        # STEP 1: Follow ALL redirects dengan session
        session = requests.Session()
        session.max_redirects = 10
        
        response = session.get(
            url, 
            allow_redirects=True,
            timeout=CONFIG.REQUEST_TIMEOUT * 2,  # Increase timeout
            headers={
                'User-Agent': 'Mozilla/5.0 (Linux; Android 10; SM-G973F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.120 Mobile Safari/537.36'
            }
        )
        
        final_url = response.url
        page_content = response.text
        
        # Debug info
        with st.expander("🔍 Debug Info", expanded=False):
            st.code(f"Original URL: {url[:100]}")
            st.code(f"Final URL: {final_url[:200]}")
            st.code(f"Status Code: {response.status_code}")
        
        # STEP 2: Try ALL patterns pada URL final
        patterns = [
            # Desktop standard
            (r'@(-?\d+\.?\d*),(-?\d+\.?\d*),', 'Desktop @lat,lng'),
            (r'@(-?\d+\.?\d*),(-?\d+\.?\d*)/', 'Desktop @lat,lng/'),
            
            # Android !3d!4d (latitude first!)
            (r'!3d(-?\d+\.?\d*)!4d(-?\d+\.?\d*)', 'Android !3d!4d'),
            
            # Android !2d!3d (longitude first! - REVERSED)
            (r'!2d(-?\d+\.?\d*)!4d(-?\d+\.?\d*)', 'Android !2d!4d (lng,lat)'),
            
            # Query params
            (r'[?&]q=(-?\d+\.?\d*),(-?\d+\.?\d*)', 'Query q='),
            (r'[?&]ll=(-?\d+\.?\d*),(-?\d+\.?\d*)', 'Query ll='),
            (r'center=(-?\d+\.?\d*)[,+](-?\d+\.?\d*)', 'Center param'),
            
            # Place with coords
            (r'/place/[^/@]*/@(-?\d+\.?\d*),(-?\d+\.?\d*)', 'Place with @'),
            
            # Data params (reversed order)
            (r'!1d(-?\d+\.?\d*)!2d(-?\d+\.?\d*)', '!1d!2d (lng,lat)'),
        ]
        
        for pattern, name in patterns:
            match = re.search(pattern, final_url)
            if match:
                # Parse coordinates
                num1 = float(match.group(1))
                num2 = float(match.group(2))
                
                # IMPORTANT: Some patterns have lng,lat (reversed)
                if 'lng,lat' in name or '!2d' in name or '!1d' in name:
                    lng, lat = num1, num2
                else:
                    lat, lng = num1, num2
                
                # Validate
                if -90 <= lat <= 90 and -180 <= lng <= 180:
                    st.success(f"✅ Pattern: {name} → {lat:.6f}, {lng:.6f}")
                    return lat, lng
                else:
                    st.warning(f"⚠️ Pattern {name} found but coords invalid: {lat}, {lng}")
        
        # STEP 3: Parse dari HTML content (fallback)
        st.info("🔎 Trying to parse from HTML content...")
        lat, lng = extract_from_page_content(page_content)
        if lat and lng:
            st.success(f"✅ From HTML: {lat:.6f}, {lng:.6f}")
            return lat, lng
        
        # FAILED
        st.error("❌ Tidak dapat menemukan koordinat")
        st.warning("💡 Coba: Buka URL di browser → Copy URL dari address bar")
        return None, None
        
    except requests.Timeout:
        st.error(f"⏱️ Timeout - URL terlalu lama merespons")
        return None, None
    except requests.RequestException as e:
        st.error(f"🌐 Network error: {str(e)}")
        return None, None
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
        return None, None

def extract_from_page_content(html: str) -> Tuple[Optional[float], Optional[float]]:
    """
    Extract coordinates dari page content sebagai fallback
    Android app URLs sering punya coords di dalam HTML/JS
    """
    try:
        # Pattern 1: JSON format in scripts
        patterns = [
            r'"center":\{"lat":(-?\d+\.?\d*),"lng":(-?\d+\.?\d*)\}',
            r'"lat":(-?\d+\.?\d*),"lng":(-?\d+\.?\d*)',
            r'"latitude":(-?\d+\.?\d*),"longitude":(-?\d+\.?\d*)',
            r'\[(-?\d+\.?\d*),(-?\d+\.?\d*)\]',
            r'center:\s*\{lat:\s*(-?\d+\.?\d*),\s*lng:\s*(-?\d+\.?\d*)\}',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, html)
            if matches:
                for match in matches:
                    lat = float(match[0])
                    lng = float(match[1])
                    
                    if -90 <= lat <= 90 and -180 <= lng <= 180:
                        return lat, lng
        
        return None, None
    except:
        return None, None

@st.cache_data(ttl=CONFIG.CACHE_TTL, show_spinner=False)
def extract_address(url: str) -> str:
    """Extract address from Google Maps URL"""
    try:
        response = requests.get(
            url, 
            allow_redirects=True, 
            timeout=CONFIG.REQUEST_TIMEOUT,
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
        )
        
        # Try from title
        title_match = re.search(r'<title>(.*?)</title>', response.text, re.IGNORECASE)
        if title_match:
            title = title_match.group(1)
            # Clean up
            title = title.replace(' - Google Maps', '')
            title = title.replace(' - Google Haritalar', '')  # Turkish
            title = title.replace(' - Карты Google', '')  # Russian
            title = re.sub(r'\s+-\s+Google.*$', '', title)  # Any Google suffix
            
            if title and len(title) > 3 and '@' not in title:
                return title.strip()[:100]
        
        # Try from URL path
        place_match = re.search(r'/place/([^/@?]+)', response.url)
        if place_match:
            place_name = unquote(place_match.group(1))
            place_name = place_name.replace('+', ' ')
            return place_name[:100]
        
        return "Lokasi dari Maps"
    except:
        return "Lokasi dari Maps"

# ============================================================================
# URL VALIDATOR
# ============================================================================
def validate_google_maps_url(url: str) -> Tuple[bool, str]:
    """Validate if URL is from Google Maps"""
    if not url or not url.strip():
        return False, "URL kosong"
    
    valid_patterns = [
        'maps.google.com',
        'www.google.com/maps',
        'goo.gl/maps',
        'maps.app.goo.gl',
        'google.com/maps',
        'maps.app.goo',
    ]
    
    url_lower = url.lower()
    if any(pattern in url_lower for pattern in valid_patterns):
        return True, "URL Google Maps valid"
    
    return False, "Bukan URL Google Maps"

# ============================================================================
# BATCH URL TESTING (untuk debugging)
# ============================================================================
def test_multiple_urls(urls: List[str]) -> List[Dict]:
    """
    Test multiple URLs and return results
    Useful untuk debugging
    """
    results = []
    
    for i, url in enumerate(urls, 1):
        st.write(f"### Testing URL #{i}")
        lat, lng = extract_coordinates(url)
        
        results.append({
            'url': url,
            'success': lat is not None,
            'coordinates': (lat, lng) if lat else None
        })
        
        st.markdown("---")
    
    return results

# ============================================================================
# METRICS CALCULATION
# ============================================================================
@st.cache_data(show_spinner=False)
def calculate_metrics(distance: float) -> Dict:
    """Calculate trip metrics"""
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
# EXPORT UTILITIES
# ============================================================================
def generate_whatsapp_text(trips: List[Dict], totals: Dict, timestamp: str) -> str:
    """Generate WhatsApp message"""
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
    """Prepare data for export"""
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
