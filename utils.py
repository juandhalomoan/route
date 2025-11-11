"""
============================================================================
UTILITY FUNCTIONS MODULE
Core functions with caching and optimization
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
    Cached for repeated calculations
    """
    lat1, lon1 = map(radians, point1)
    lat2, lon2 = map(radians, point2)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    return 2 * CONFIG.EARTH_RADIUS * asin(sqrt(a))

# ============================================================================
# COORDINATE EXTRACTION (CACHED)
# ============================================================================
@st.cache_data(ttl=CONFIG.CACHE_TTL, show_spinner=False)
def extract_coordinates(url: str) -> Tuple[Optional[float], Optional[float]]:
    """
    Extract lat/lon from Google Maps URL with caching
    Cache prevents repeated API calls for same URL
    """
    if not url or not url.strip():
        return None, None
    
    try:
        response = requests.get(
            url, 
            allow_redirects=True, 
            timeout=CONFIG.REQUEST_TIMEOUT
        )
        final_url = response.url
        
        patterns = [
            r'@(-?\d+\.\d+),(-?\d+\.\d+)',
            r'!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)',
            r'q=(-?\d+\.\d+),(-?\d+\.\d+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, final_url)
            if match:
                return float(match.group(1)), float(match.group(2))
        return None, None
        
    except requests.Timeout:
        st.warning(f"⏱️ Timeout untuk URL: {url[:50]}...")
        return None, None
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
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
        title_match = re.search(r'<title>(.*?)</title>', response.text)
        if title_match:
            address = title_match.group(1).replace(" - Google Maps", "").strip()
            return address if "@" not in address else "Lokasi dari Maps"
        return "Alamat dari Maps"
    except:
        return "Alamat dari Maps"

# ============================================================================
# ASYNC BATCH PROCESSING (NEW)
# ============================================================================
async def fetch_single_coordinate(session: aiohttp.ClientSession, url: str) -> Tuple[Optional[float], Optional[float]]:
    """Async fetch single coordinate"""
    try:
        async with session.get(url, timeout=CONFIG.REQUEST_TIMEOUT, allow_redirects=True) as response:
            final_url = str(response.url)
            
            patterns = [
                r'@(-?\d+\.\d+),(-?\d+\.\d+)',
                r'!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)',
                r'q=(-?\d+\.\d+),(-?\d+\.\d+)'
            ]
            
            for pattern in patterns:
                match = re.search(pattern, final_url)
                if match:
                    return float(match.group(1)), float(match.group(2))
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