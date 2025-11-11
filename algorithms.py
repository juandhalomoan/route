"""
============================================================================
ROUTE OPTIMIZATION ALGORITHMS
Optimized nearest neighbor with caching
============================================================================
"""
import streamlit as st
from typing import List, Dict, Tuple
from utils import haversine

# ============================================================================
# NEAREST NEIGHBOR ALGORITHM
# ============================================================================
@st.cache_data(show_spinner=False)
def nearest_neighbor_route(orders: List[Dict], start: Tuple[float, float]) -> List[Dict]:
    """
    Calculate route using nearest neighbor algorithm
    Cached based on order locations and start point
    
    Note: Orders must be hashable, so we convert to tuple for caching
    """
    # Create a hashable representation for caching
    orders_key = tuple(
        (o['id'], o['pickup'], o['delivery']) 
        for o in sorted(orders, key=lambda x: x['id'])
    )
    
    return _nearest_neighbor_impl(orders_key, start, orders)

def _nearest_neighbor_impl(orders_key: tuple, start: Tuple[float, float], orders: List[Dict]) -> List[Dict]:
    """Internal implementation of nearest neighbor"""
    remaining = orders.copy()
    route = []
    current = start
    
    while remaining:
        # Find nearest pickup point
        nearest = min(remaining, key=lambda o: haversine(current, o['pickup']))
        route.append(nearest)
        current = nearest['pickup']
        remaining.remove(nearest)
    
    return route

# ============================================================================
# DELIVERY OPTIMIZATION
# ============================================================================
@st.cache_data(show_spinner=False)
def optimize_delivery_sequence(orders: List[Dict], last_pickup: Tuple[float, float]) -> List[Dict]:
    """
    Optimize delivery sequence using nearest neighbor from last pickup
    Cached for repeated calculations
    """
    # Create hashable key for caching
    orders_key = tuple(
        (o['id'], o['delivery']) 
        for o in sorted(orders, key=lambda x: x['id'])
    )
    
    return _optimize_delivery_impl(orders_key, last_pickup, orders)

def _optimize_delivery_impl(orders_key: tuple, last_pickup: Tuple[float, float], orders: List[Dict]) -> List[Dict]:
    """Internal implementation of delivery optimization"""
    return sorted(orders, key=lambda o: haversine(last_pickup, o['delivery']))

# ============================================================================
# ADVANCED OPTIMIZATION (Optional - for future)
# ============================================================================
def two_opt_optimization(route: List[Dict], start: Tuple[float, float]) -> List[Dict]:
    """
    2-opt optimization algorithm for better routes
    Can be enabled for larger route sets
    Currently not used due to complexity vs benefit trade-off
    """
    improved = True
    best_route = route.copy()
    
    while improved:
        improved = False
        for i in range(1, len(best_route) - 1):
            for j in range(i + 1, len(best_route)):
                # Try reversing segment
                new_route = best_route[:i] + best_route[i:j][::-1] + best_route[j:]
                
                # Calculate total distance
                if _calculate_route_distance(new_route, start) < _calculate_route_distance(best_route, start):
                    best_route = new_route
                    improved = True
                    break
            if improved:
                break
    
    return best_route

def _calculate_route_distance(route: List[Dict], start: Tuple[float, float]) -> float:
    """Calculate total distance of a route"""
    total = 0
    current = start
    
    for order in route:
        total += haversine(current, order['pickup'])
        current = order['pickup']
    
    for order in route:
        total += haversine(current, order['delivery'])
        current = order['delivery']
    
    return total

# ============================================================================
# ROUTE VALIDATION
# ============================================================================
def validate_route(orders: List[Dict]) -> Tuple[bool, str]:
    """
    Validate route feasibility
    Returns (is_valid, error_message)
    """
    if not orders:
        return False, "Tidak ada order yang valid"
    
    if len(orders) > 20:
        return False, "Maksimal 20 order per rute"
    
    # Check for duplicate orders
    order_ids = [o['id'] for o in orders]
    if len(order_ids) != len(set(order_ids)):
        return False, "Terdapat order duplikat"
    
    # Check for valid coordinates
    for order in orders:
        pickup = order.get('pickup')
        delivery = order.get('delivery')
        
        if not pickup or not delivery:
            return False, f"Order #{order['id']} tidak memiliki koordinat lengkap"
        
        # Check if coordinates are valid
        if not (-90 <= pickup[0] <= 90 and -180 <= pickup[1] <= 180):
            return False, f"Koordinat pickup Order #{order['id']} tidak valid"
        
        if not (-90 <= delivery[0] <= 90 and -180 <= delivery[1] <= 180):
            return False, f"Koordinat delivery Order #{order['id']} tidak valid"
    
    return True, "Route valid"

# ============================================================================
# ROUTE STATISTICS
# ============================================================================
def calculate_route_stats(trips: List[Dict]) -> Dict:
    """Calculate comprehensive route statistics"""
    pickup_trips = [t for t in trips if t['type'] == 'pickup']
    delivery_trips = [t for t in trips if t['type'] == 'delivery']
    
    return {
        'total_stops': len(trips),
        'pickup_count': len(pickup_trips),
        'delivery_count': len(delivery_trips),
        'avg_distance': sum(t['distance'] for t in trips) / len(trips) if trips else 0,
        'max_distance': max((t['distance'] for t in trips), default=0),
        'min_distance': min((t['distance'] for t in trips), default=0),
        'total_distance': sum(t['distance'] for t in trips),
        'total_duration': sum(t['duration'] for t in trips),
        'estimated_arrival': None  # Can be calculated based on start time
    }