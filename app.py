"""
============================================================================
SMART ROUTE ULTIMATE PRO v19 - OPTIMIZED EDITION
Separated modules, cached operations, async processing
============================================================================

File Structure:
- app.py (this file) - Main application
- config.py - Configuration & constants
- utils.py - Utility functions (cached)
- algorithms.py - Route optimization
- styles.py - Theme & CSS (cached)
- ui_components.py - UI components
- map_components.py - Map rendering (cached)
"""
import streamlit as st
from datetime import datetime

# Import custom modules
from config import CONFIG
from styles import apply_theme
from utils import (
    calculate_metrics,
    gmaps_url,
    gmaps_location_url,
    haversine
)
from algorithms import nearest_neighbor_route, optimize_delivery_sequence
from ui_components import (
    render_sidebar,
    render_header,
    render_order_input,
    render_results
)

# ============================================================================
# PAGE CONFIG
# ============================================================================
st.set_page_config(
    page_title="Smart Route Pro",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# SESSION STATE INIT
# ============================================================================
def init_session_state():
    """Initialize all session state variables"""
    defaults = {
        'orders': [],
        'result': None,
        'driver_location': (CONFIG.DEFAULT_LAT, CONFIG.DEFAULT_LNG),
        'dark_mode': False,
        'compact_view': False,
        'show_animations': True,
        'processing': False
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_session_state()

# ============================================================================
# APPLY THEME
# ============================================================================
apply_theme()

# ============================================================================
# SIDEBAR
# ============================================================================
render_sidebar()

# ============================================================================
# MAIN HEADER
# ============================================================================
render_header()

# ============================================================================
# QUICK STATS
# ============================================================================
if st.session_state.result:
    totals = st.session_state.result['totals']
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🛣️ TOTAL JARAK", f"{totals['distance']} km")
    with col2:
        hours = totals['duration'] // 60
        minutes = totals['duration'] % 60
        time_str = f"{hours}j {minutes}m" if hours > 0 else f"{minutes} menit"
        st.metric("⏱️ TOTAL WAKTU", time_str)
    with col3:
        st.metric("⛽ BENSIN", f"{totals['fuel']} L")
    with col4:
        st.metric("💰 BIAYA", f"Rp {totals['cost']:,}")
    
    st.markdown("---")

# ============================================================================
# ORDER INPUT
# ============================================================================
orders = render_order_input()

# ============================================================================
# CALCULATE BUTTON
# ============================================================================
st.markdown("---")
col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    if st.button("🚀 HITUNG RUTE OPTIMAL", use_container_width=True, type="primary"):
        if not orders:
            st.error("⚠️ Minimal 1 order lengkap!")
            st.stop()
        
        st.session_state.processing = True
        
        with st.spinner("⚡ Menghitung rute optimal..."):
            try:
                driver_loc = st.session_state.driver_location
                
                # Calculate routes
                pickup_sequence = nearest_neighbor_route(orders, driver_loc)
                last_pickup = pickup_sequence[-1]['pickup'] if pickup_sequence else driver_loc
                delivery_sequence = optimize_delivery_sequence(orders, last_pickup)
                
                trips = []
                current_location = driver_loc
                cumulative_km = 0
                
                # Pickup trips
                for order in pickup_sequence:
                    from utils import haversine
                    distance = haversine(current_location, order['pickup'])
                    metrics = calculate_metrics(distance)
                    cumulative_km += metrics['distance']
                    
                    trips.append({
                        'step': len(trips) + 1,
                        'action': f"Pickup Order #{order['id']}",
                        'address': order['pickup_addr'],
                        'distance': metrics['distance'],
                        'duration': metrics['duration'],
                        'fuel': metrics['fuel'],
                        'cost': metrics['cost'],
                        'cumulative_km': round(cumulative_km, 2),
                        'direction_url': gmaps_url(current_location, order['pickup']),
                        'location_url': gmaps_location_url(order['pickup'][0], order['pickup'][1]),
                        'coords': order['pickup'],
                        'type': 'pickup'
                    })
                    current_location = order['pickup']
                
                # Delivery trips
                for order in delivery_sequence:
                    from utils import haversine
                    distance = haversine(current_location, order['delivery'])
                    metrics = calculate_metrics(distance)
                    cumulative_km += metrics['distance']
                    
                    trips.append({
                        'step': len(trips) + 1,
                        'action': f"Delivery Order #{order['id']}",
                        'address': order['delivery_addr'],
                        'distance': metrics['distance'],
                        'duration': metrics['duration'],
                        'fuel': metrics['fuel'],
                        'cost': metrics['cost'],
                        'cumulative_km': round(cumulative_km, 2),
                        'direction_url': gmaps_url(current_location, order['delivery']),
                        'location_url': gmaps_location_url(order['delivery'][0], order['delivery'][1]),
                        'coords': order['delivery'],
                        'type': 'delivery'
                    })
                    current_location = order['delivery']
                
                totals = {
                    'distance': round(cumulative_km, 2),
                    'duration': sum(t['duration'] for t in trips),
                    'fuel': round(sum(t['fuel'] for t in trips), 2),
                    'cost': sum(t['cost'] for t in trips)
                }
                
                st.session_state.result = {
                    'trips': trips,
                    'totals': totals,
                    'timestamp': datetime.now().strftime("%d/%m/%Y %H:%M")
                }
                
                st.balloons()
                st.success("✅ Rute optimal berhasil dihitung!")
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
            finally:
                st.session_state.processing = False

# ============================================================================
# DISPLAY RESULTS
# ============================================================================
if st.session_state.result:
    render_results()

# ============================================================================
# FOOTER
# ============================================================================
st.markdown("---")
from styles import get_theme_colors
colors = get_theme_colors()

st.markdown(f"""
<div style="text-align: center; padding: 2rem 0; color: {colors['text_secondary']};">
    <p style="font-size: 1rem; margin: 0; font-weight: 600;">
        🚚 <strong>Smart Route Pro v19 Optimized</strong>
    </p>
    <p style="font-size: 0.85rem; margin-top: 0.5rem;">
        Dibuat dengan ❤️ menggunakan Streamlit & Folium
    </p>
    <p style="font-size: 0.8rem; margin-top: 0.5rem; color: {colors['text_secondary']};">
        ✨ Premium Edition • Dark Mode • Optimized Performance
    </p>
</div>
""", unsafe_allow_html=True)