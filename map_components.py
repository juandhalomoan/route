"""
============================================================================
MAP COMPONENTS MODULE
Cached map rendering for better performance
============================================================================
"""
import streamlit as st
import folium
from streamlit_folium import st_folium
from typing import List, Dict, Tuple
from config import CONFIG

# ============================================================================
# MAP GENERATION (CACHED)
# ============================================================================
@st.cache_resource(show_spinner=False)
def create_folium_map(
    driver_loc: Tuple[float, float],
    trips_data: tuple,  # Hashable version of trips
    dark_mode: bool
) -> folium.Map:
    """
    Create Folium map with all markers and routes
    Cached based on driver location, trips, and theme
    """
    # Choose map style based on theme
    map_tiles = 'CartoDB dark_matter' if dark_mode else 'OpenStreetMap'
    
    # Create base map
    m = folium.Map(
        location=driver_loc,
        zoom_start=CONFIG.MAP_ZOOM,
        tiles=map_tiles
    )
    
    # Add driver marker
    folium.Marker(
        driver_loc,
        popup="<b>🚚 Posisi Driver</b>",
        icon=folium.Icon(color='blue', icon='home', prefix='fa'),
        tooltip="Driver Start"
    ).add_to(m)
    
    # Convert trips_data back to list of dicts
    trips = [dict(zip(['step', 'action', 'address', 'distance', 'duration', 'fuel', 
                       'cost', 'coords', 'location_url', 'direction_url', 'type'], trip))
             for trip in trips_data]
    
    # Route coordinates
    route_coords = [driver_loc]
    
    # Add trip markers
    for trip in trips:
        color = 'green' if trip['type'] == 'pickup' else 'red'
        coords = trip['coords']
        
        # Enhanced popup
        popup_html = f"""
        <div style="font-family: Arial, sans-serif; min-width: 280px; max-width: 320px;">
            <h4 style="margin: 0 0 12px 0; color: #0ea5e9; font-size: 1.1rem;">
                {'🟢' if trip['type'] == 'pickup' else '🔴'} {trip['action']}
            </h4>
            <div style="background: #f8fafc; padding: 10px; border-radius: 8px; margin-bottom: 10px;">
                <p style="margin: 5px 0; font-size: 0.9rem;"><b>📍 Alamat:</b><br>{trip['address'][:70]}</p>
                <hr style="margin: 8px 0; border: none; border-top: 1px solid #e2e8f0;">
                <p style="margin: 5px 0; font-size: 0.85rem;"><b>🛣️ Jarak:</b> {trip['distance']:.2f} km</p>
                <p style="margin: 5px 0; font-size: 0.85rem;"><b>⏱️ Waktu:</b> {trip['duration']} menit</p>
                <p style="margin: 5px 0; font-size: 0.85rem;"><b>⛽ BBM:</b> {trip['fuel']:.2f} L</p>
                <p style="margin: 5px 0; font-size: 0.85rem;"><b>💰 Biaya:</b> Rp {trip['cost']:,}</p>
            </div>
            <a href="{trip['location_url']}" target="_blank" 
               style="display: inline-block; background: linear-gradient(135deg, #0ea5e9 0%, #6366f1 100%); 
                      color: white; padding: 10px 16px; text-decoration: none; border-radius: 8px; 
                      margin: 5px 5px 5px 0; font-weight: 600; font-size: 0.9rem;">
                📍 Buka Lokasi
            </a>
            <a href="{trip['direction_url']}" target="_blank" 
               style="display: inline-block; background: linear-gradient(135deg, #10b981 0%, #059669 100%); 
                      color: white; padding: 10px 16px; text-decoration: none; border-radius: 8px; 
                      margin: 5px 0; font-weight: 600; font-size: 0.9rem;">
                🧭 Navigasi
            </a>
        </div>
        """
        
        folium.Marker(
            coords,
            popup=folium.Popup(popup_html, max_width=350),
            icon=folium.Icon(color=color, icon='map-marker', prefix='fa'),
            tooltip=f"#{trip['step']} - {trip['action']}"
        ).add_to(m)
        
        route_coords.append(coords)
    
    # Draw route line
    if len(route_coords) > 1:
        folium.PolyLine(
            route_coords,
            color='#0ea5e9',
            weight=5,
            opacity=0.8
        ).add_to(m)
    
    # Add step numbers
    for trip in trips:
        folium.Marker(
            trip['coords'],
            icon=folium.DivIcon(html=f'''
                <div style="
                    background: {'linear-gradient(135deg, #10b981 0%, #059669 100%)' if trip['type'] == 'pickup' else 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)'};
                    color: white;
                    border-radius: 50%;
                    width: 30px;
                    height: 30px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-weight: bold;
                    font-size: 14px;
                    border: 3px solid white;
                    box-shadow: 0 4px 8px rgba(0,0,0,0.3);
                    font-family: Arial, sans-serif;
                ">{trip['step']}</div>
            ''')
        ).add_to(m)
    
    return m

# ============================================================================
# MAP RENDERING
# ============================================================================
def render_map(trips: List[Dict], driver_location: Tuple[float, float]):
    """
    Render map with caching
    Converts trips to hashable tuple for caching
    """
    try:
        # Convert trips to hashable format
        trips_hashable = tuple(
            (t['step'], t['action'], t['address'], t['distance'], 
             t['duration'], t['fuel'], t['cost'], t['coords'],
             t['location_url'], t['direction_url'], t['type'])
            for t in trips
        )
        
        # Get dark mode setting
        dark_mode = st.session_state.get('dark_mode', False)
        
        # Create cached map
        m = create_folium_map(driver_location, trips_hashable, dark_mode)
        
        # Display map
        st_folium(m, width=None, height=CONFIG.MAP_HEIGHT, returned_objects=[])
        
    except Exception as e:
        st.error(f"❌ Error menampilkan map: {str(e)}")
        st.info("💡 Coba refresh halaman atau kurangi jumlah order")