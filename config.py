"""
============================================================================
CONFIGURATION MODULE
All app configurations and constants
============================================================================
"""
from dataclasses import dataclass

@dataclass
class Config:
    """Application configuration"""
    
    # Performance settings
    SPEED_KMH: int = 30
    FUEL_KM_PER_LITER: float = 35.0
    FUEL_PRICE: int = 13500
    
    # Geographic constants
    EARTH_RADIUS: int = 6371
    DEFAULT_LAT: float = -6.2088
    DEFAULT_LNG: float = 106.8456
    
    # Request settings
    REQUEST_TIMEOUT: int = 3  # Reduced from 5 to 3
    MAX_RETRIES: int = 2
    
    # App limits
    MAX_ORDERS: int = 20  # Increased from 8
    ITEMS_PER_PAGE: int = 10
    
    # Cache settings
    CACHE_TTL: int = 3600  # 1 hour
    MAP_CACHE_TTL: int = 1800  # 30 minutes
    
    # UI settings
    MAP_ZOOM: int = 12
    MAP_HEIGHT: int = 650

# Create global config instance
CONFIG = Config()

# Theme colors configuration
THEME_COLORS = {
    'dark': {
        'bg_primary': '#0f172a',
        'bg_secondary': '#1e293b',
        'bg_card': '#1e293b',
        'text_primary': '#f1f5f9',
        'text_secondary': '#cbd5e1',
        'border': '#334155',
        'accent1': '#0ea5e9',
        'accent2': '#6366f1',
        'shadow': 'rgba(0, 0, 0, 0.5)',
        'input_bg': '#0f172a',
        'hover_bg': '#334155'
    },
    'light': {
        'bg_primary': 'linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%)',
        'bg_secondary': 'linear-gradient(180deg, #f8fafc 0%, #e2e8f0 100%)',
        'bg_card': '#ffffff',
        'text_primary': '#000000',
        'text_secondary': '#475569',
        'border': '#e2e8f0',
        'accent1': '#0ea5e9',
        'accent2': '#6366f1',
        'shadow': 'rgba(0, 0, 0, 0.1)',
        'input_bg': '#ffffff',
        'hover_bg': '#f8fafc'
    }
}