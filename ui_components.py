"""
============================================================================
UI_COMPONENTS.PY - UI Components Module
Smart Route Pro v19 - Optimized Edition
============================================================================
Komponen-komponen UI yang reusable dan modular.
Memisahkan logika rendering dari logika bisnis.
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from typing import List, Dict
from config import CONFIG
from styles import get_theme_colors
from utils import extract_coordinates, extract_address, generate_whatsapp_text, prepare_export_dataframe
from map_components import render_map

# ============================================================================
# HEADER COMPONENTS
# ============================================================================

def render_header():
    """
    Render header utama aplikasi dengan title dan subtitle.
    """
    st.markdown(
        '<h1 class="main-header">🚚 Smart Route Pro</h1>', 
        unsafe_allow_html=True
    )
    st.markdown(
        '<p class="subtitle">Sistem Optimasi Rute Delivery Terpintar • '
        'Real-time GPS • Dark Mode • Export Instant</p>',
        unsafe_allow_html=True
    )

# ============================================================================
# SIDEBAR COMPONENTS
# ============================================================================

def render_sidebar() -> int:
    """
    Render complete sidebar dengan semua controls.
    
    Returns:
        int: Jumlah order yang dipilih user
    """
    with st.sidebar:
        # ========== THEME CONTROLS ==========
        st.markdown("### ⚙️ Pengaturan Tampilan")
        
        col1, col2 = st.columns(2)
        
        # Dark mode toggle
        with col1:
            dark_icon = "🌙" if not st.session_state.dark_mode else "☀️"
            if st.button(dark_icon, use_container_width=True):
                st.session_state.dark_mode = not st.session_state.dark_mode
                st.rerun()
        
        # Compact view toggle
        with col2:
            compact_icon = "📱" if not st.session_state.compact_view else "🖥️"
            if st.button(compact_icon, use_container_width=True):
                st.session_state.compact_view = not st.session_state.compact_view
                st.rerun()
        
        # Animation toggle
        st.checkbox(
            "✨ Animasi",
            value=st.session_state.show_animations,
            key='show_animations'
        )
        
        st.markdown("---")
        
        # ========== DRIVER LOCATION ==========
        st.markdown("### 🚚 Posisi Driver")
        
        col1, col2 = st.columns(2)
        with col1:
            driver_lat = st.number_input(
                "Latitude",
                value=st.session_state.driver_location[0],
                format="%.6f",
                key="driver_lat_input"
            )
        with col2:
            driver_lon = st.number_input(
                "Longitude",
                value=st.session_state.driver_location[1],
                format="%.6f",
                key="driver_lon_input"
            )
        
        # Update session state
        st.session_state.driver_location = (driver_lat, driver_lon)
        
        st.markdown("---")
        
        # ========== ORDER SETTINGS ==========
        st.markdown("### 📦 Pengaturan Order")
        
        num_orders = st.slider(
            "Jumlah Order",
            min_value=1,
            max_value=CONFIG.MAX_ORDERS,
            value=min(3, len(st.session_state.orders)) if st.session_state.orders else 3,
            key="num_orders_slider"
        )
        
        # ========== ADVANCED SETTINGS ==========
        with st.expander("🔧 Pengaturan Lanjutan"):
            speed = st.number_input(
                "Kecepatan Rata-rata (km/h)",
                value=CONFIG.SPEED_KMH,
                min_value=10,
                max_value=100,
                key="speed_setting"
            )
            CONFIG.SPEED_KMH = speed
            
            fuel_efficiency = st.number_input(
                "Efisiensi BBM (km/L)",
                value=CONFIG.FUEL_KM_PER_LITER,
                min_value=5.0,
                max_value=50.0,
                step=0.5,
                key="fuel_eff_setting"
            )
            CONFIG.FUEL_KM_PER_LITER = fuel_efficiency
            
            fuel_price = st.number_input(
                "Harga BBM (Rp/L)",
                value=CONFIG.FUEL_PRICE,
                min_value=5000,
                max_value=30000,
                step=500,
                key="fuel_price_setting"
            )
            CONFIG.FUEL_PRICE = fuel_price
        
        st.markdown("---")
        
        # ========== RESET BUTTON ==========
        if st.button("🔄 Reset Semua", use_container_width=True):
            st.session_state.orders = []
            st.session_state.result = None
            st.rerun()
        
        # ========== INFO BOX ==========
        st.markdown("---")
        mode_text = "🌙 Dark" if st.session_state.dark_mode else "☀️ Light"
        view_text = "📱 Compact" if st.session_state.compact_view else "🖥️ Normal"
        anim_text = "✨ On" if st.session_state.show_animations else "⏸️ Off"
        
        st.info(f"""
        **Mode:** {mode_text}  
        **Tampilan:** {view_text}  
        **Animasi:** {anim_text}
        """)
    
    return num_orders

# ============================================================================
# ORDER INPUT COMPONENTS
# ============================================================================

def render_order_input() -> List[Dict]:
    """
    Render section input order dan return list of orders.
    
    Returns:
        List[Dict]: List of order dictionaries yang sudah lengkap
    """
    st.markdown('<h2 class="section-header">📝 Input Order</h2>', unsafe_allow_html=True)
    
    num_orders = st.session_state.get('num_orders_slider', 3)
    orders = []
    
    for i in range(num_orders):
        with st.expander(f"📦 Order #{i+1}", expanded=(i == 0)):
            col1, col2 = st.columns(2)
            
            # ========== PICKUP INPUT ==========
            with col1:
                st.markdown("#### 🟢 Lokasi Pickup")
                
                p_mode = st.radio(
                    "Pilih metode",
                    ["🔗 Google Maps", "📍 Koordinat"],
                    key=f"p_mode_{i}",
                    horizontal=True,
                    label_visibility="collapsed"
                )
                
                p_lat = p_lon = p_addr = None
                
                if p_mode == "🔗 Google Maps":
                    p_link = st.text_input(
                        "Link Google Maps",
                        key=f"p_link_{i}",
                        placeholder="https://maps.google.com/..."
                    )
                    
                    if p_link:
                        with st.spinner("🔍 Memproses..."):
                            p_lat, p_lon = extract_coordinates(p_link)
                            if p_lat:
                                p_addr = extract_address(p_link)
                                st.success(f"✅ {p_lat:.6f}, {p_lon:.6f}")
                            else:
                                st.error("❌ Gagal ekstrak koordinat")
                
                # Manual coordinate input
                if not p_lat:
                    p_lat = st.number_input(
                        "Latitude",
                        format="%.6f",
                        value=-6.175000,
                        key=f"p_lat_{i}"
                    )
                    p_lon = st.number_input(
                        "Longitude",
                        format="%.6f",
                        value=106.865000,
                        key=f"p_lon_{i}"
                    )
                    p_addr = st.text_input(
                        "Nama Lokasi",
                        key=f"p_addr_{i}",
                        placeholder="Nama tempat pickup"
                    )
            
            # ========== DELIVERY INPUT ==========
            with col2:
                st.markdown("#### 🔴 Lokasi Delivery")
                
                d_mode = st.radio(
                    "Pilih metode",
                    ["🔗 Google Maps", "📍 Koordinat"],
                    key=f"d_mode_{i}",
                    horizontal=True,
                    label_visibility="collapsed"
                )
                
                d_lat = d_lon = d_addr = None
                
                if d_mode == "🔗 Google Maps":
                    d_link = st.text_input(
                        "Link Google Maps",
                        key=f"d_link_{i}",
                        placeholder="https://maps.google.com/..."
                    )
                    
                    if d_link:
                        with st.spinner("🔍 Memproses..."):
                            d_lat, d_lon = extract_coordinates(d_link)
                            if d_lat:
                                d_addr = extract_address(d_link)
                                st.success(f"✅ {d_lat:.6f}, {d_lon:.6f}")
                            else:
                                st.error("❌ Gagal ekstrak koordinat")
                
                # Manual coordinate input
                if not d_lat:
                    d_lat = st.number_input(
                        "Latitude",
                        format="%.6f",
                        value=-6.200000,
                        key=f"d_lat_{i}"
                    )
                    d_lon = st.number_input(
                        "Longitude",
                        format="%.6f",
                        value=106.845000,
                        key=f"d_lon_{i}"
                    )
                    d_addr = st.text_input(
                        "Nama Lokasi",
                        key=f"d_addr_{i}",
                        placeholder="Nama tempat delivery"
                    )
            
            # ========== ADD TO ORDERS ==========
            if p_lat and d_lat:
                orders.append({
                    'id': i + 1,
                    'pickup': (p_lat, p_lon),
                    'pickup_addr': p_addr or f"Pickup #{i+1}",
                    'delivery': (d_lat, d_lon),
                    'delivery_addr': d_addr or f"Delivery #{i+1}"
                })
    
    return orders

# ============================================================================
# RESULTS DISPLAY
# ============================================================================

def render_results():
    """
    Render section hasil perhitungan dengan tabs.
    """
    result = st.session_state.result
    trips = result['trips']
    totals = result['totals']
    
    st.markdown("---")
    st.markdown('<h2 class="section-header">📋 Rincian Perjalanan</h2>', unsafe_allow_html=True)
    
    # Create tabs
    tab1, tab2, tab3 = st.tabs(["📋 Daftar Detail", "🗺️ Peta Rute", "📤 Export"])
    
    with tab1:
        render_trip_list(trips)
    
    with tab2:
        render_map(trips, st.session_state.driver_location)
    
    with tab3:
        render_export_section(trips, totals, result['timestamp'])

def render_trip_list(trips: List[Dict]):
    """
    Render daftar trip dalam bentuk cards.
    
    Args:
        trips: List of trip dictionaries
    """
    colors = get_theme_colors()
    compact_class = "compact" if st.session_state.compact_view else ""
    
    for trip in trips:
        card_class = "pickup" if trip['type'] == 'pickup' else "delivery"
        emoji = "🟢" if trip['type'] == 'pickup' else "🔴"
        
        st.markdown(f"""
        <div class="trip-card {card_class} {compact_class}">
            <div class="trip-header {compact_class}">
                {emoji} {trip['step']}. {trip['action']}
            </div>
            <div class="trip-address">📍 {trip['address']}</div>
            <div class="trip-stats {compact_class}">
                <span>🛣️ {trip['distance']:.2f} km</span>
                <span>⏱️ {trip['duration']} menit</span>
                <span>⛽ {trip['fuel']:.2f} L</span>
                <span>💰 Rp {trip['cost']:,}</span>
                <span>📊 Total: {trip['cumulative_km']} km</span>
            </div>
            <a href="{trip['location_url']}" target="_blank" class="maps-link {compact_class}">
                📍 Buka Lokasi
            </a>
            <a href="{trip['direction_url']}" target="_blank" class="maps-link {compact_class}" 
               style="margin-left: 0.5rem;">
                🧭 Navigasi
            </a>
        </div>
        """, unsafe_allow_html=True)

def render_export_section(trips: List[Dict], totals: Dict, timestamp: str):
    """
    Render section export dengan berbagai format.
    
    Args:
        trips: List of trip dictionaries
        totals: Dictionary dengan total metrics
        timestamp: String timestamp
    """
    colors = get_theme_colors()
    
    # ========== WHATSAPP EXPORT ==========
    st.markdown("### 📱 Export ke WhatsApp")
    
    wa_text = generate_whatsapp_text(trips, totals, timestamp)
    st.text_area(
        "📋 Copy text ini untuk WhatsApp", 
        wa_text, 
        height=400,
        key="wa_export_text"
    )
    
    st.markdown("---")
    
    # ========== FILE DOWNLOADS ==========
    st.markdown("### 📥 Download File")
    
    col1, col2 = st.columns(2)
    
    # CSV Export
    with col1:
        export_data = prepare_export_dataframe(trips)
        df = pd.DataFrame(export_data)
        csv = df.to_csv(index=False)
        
        st.download_button(
            "📥 Download CSV",
            csv,
            f"smart_route_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            "text/csv",
            use_container_width=True
        )
    
    # TSV/Excel Export
    with col2:
        excel_lines = ["No\tAksi\tAlamat\tJarak\tWaktu\tBBM\tBiaya\tTotal KM\tLink Lokasi\tLink Navigasi"]
        for trip in trips:
            excel_lines.append(
                f"{trip['step']}\t{trip['action']}\t{trip['address']}\t"
                f"{trip['distance']}\t{trip['duration']}\t{trip['fuel']}\t"
                f"{trip['cost']}\t{trip['cumulative_km']}\t"
                f"{trip['location_url']}\t{trip['direction_url']}"
            )
        excel_text = "\n".join(excel_lines)
        
        st.download_button(
            "📊 Download Excel (TSV)",
            excel_text,
            f"smart_route_{datetime.now().strftime('%Y%m%d_%H%M%S')}.tsv",
            "text/tab-separated-values",
            use_container_width=True
        )
    
    # ========== SUMMARY CARD ==========
    st.markdown("---")
    st.markdown(f"""
    <div class="card" style="text-align: center;">
        <h3 style="color: {colors['accent1']} !important; margin-bottom: 1rem;">
            📊 Ringkasan Perjalanan
        </h3>
        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 1rem; margin-top: 1rem;">
            <div style="padding: 1rem; background: {colors['hover_bg']}; border-radius: 8px;">
                <div style="font-size: 2rem; font-weight: bold; color: {colors['accent1']} !important;">
                    {totals['distance']}
                </div>
                <div style="font-size: 0.9rem; color: {colors['text_secondary']} !important;">
                    Total Kilometer
                </div>
            </div>
            <div style="padding: 1rem; background: {colors['hover_bg']}; border-radius: 8px;">
                <div style="font-size: 2rem; font-weight: bold; color: {colors['accent1']} !important;">
                    {totals['duration']}
                </div>
                <div style="font-size: 0.9rem; color: {colors['text_secondary']} !important;">
                    Total Menit
                </div>
            </div>
            <div style="padding: 1rem; background: {colors['hover_bg']}; border-radius: 8px;">
                <div style="font-size: 2rem; font-weight: bold; color: {colors['accent1']} !important;">
                    {totals['fuel']}
                </div>
                <div style="font-size: 0.9rem; color: {colors['text_secondary']} !important;">
                    Liter BBM
                </div>
            </div>
            <div style="padding: 1rem; background: {colors['hover_bg']}; border-radius: 8px;">
                <div style="font-size: 2rem; font-weight: bold; color: {colors['accent1']} !important;">
                    Rp {totals['cost']:,}
                </div>
                <div style="font-size: 0.9rem; color: {colors['text_secondary']} !important;">
                    Total Biaya
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)