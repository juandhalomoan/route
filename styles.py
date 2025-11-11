"""
============================================================================
STYLES MODULE
Cached CSS generation for better performance
============================================================================
"""
import streamlit as st
from config import THEME_COLORS

# ============================================================================
# THEME MANAGEMENT
# ============================================================================
@st.cache_resource
def get_theme_colors() -> dict:
    """
    Get current theme colors
    Cached to prevent repeated lookups
    """
    theme = 'dark' if st.session_state.get('dark_mode', False) else 'light'
    return THEME_COLORS[theme]

@st.cache_resource
def generate_css(_colors: dict) -> str:
    """
    Generate CSS based on theme colors
    Cached with hash of colors to prevent regeneration
    The underscore prefix prevents Streamlit from hashing the dict
    """
    animation_class = "animated" if st.session_state.get('show_animations', True) else ""
    
    return f"""
    <style>
        /* ========== GLOBAL STYLES ========== */
        .main {{
            background: {_colors['bg_primary']};
            transition: all 0.3s ease;
        }}
        
        .main * {{
            color: {_colors['text_primary']} !important;
            transition: color 0.3s ease;
        }}
        
        /* ========== ANIMATIONS ========== */
        @keyframes fadeInUp {{
            from {{
                opacity: 0;
                transform: translateY(20px);
            }}
            to {{
                opacity: 1;
                transform: translateY(0);
            }}
        }}
        
        @keyframes slideInRight {{
            from {{
                opacity: 0;
                transform: translateX(-20px);
            }}
            to {{
                opacity: 1;
                transform: translateX(0);
            }}
        }}
        
        @keyframes pulse {{
            0%, 100% {{
                transform: scale(1);
            }}
            50% {{
                transform: scale(1.05);
            }}
        }}
        
        .{animation_class} {{
            animation: fadeInUp 0.6s ease-out;
        }}
        
        /* ========== HEADER ========== */
        .main-header {{
            font-size: 2.8rem;
            font-weight: 800;
            background: linear-gradient(135deg, {_colors['accent1']} 0%, {_colors['accent2']} 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.5rem;
            text-align: center;
            letter-spacing: -0.02em;
        }}
        
        .subtitle {{
            text-align: center;
            color: {_colors['text_secondary']} !important;
            font-size: 1.1rem;
            margin-bottom: 2rem;
            font-weight: 500;
        }}
        
        /* ========== CARDS ========== */
        .card {{
            background: {_colors['bg_card']};
            padding: 1.5rem;
            border-radius: 16px;
            box-shadow: 0 4px 12px {_colors['shadow']};
            margin-bottom: 1rem;
            border: 2px solid {_colors['border']};
            transition: all 0.3s ease;
        }}
        
        .card:hover {{
            transform: translateY(-4px);
            box-shadow: 0 8px 24px {_colors['shadow']};
        }}
        
        /* ========== METRICS ========== */
        div[data-testid="stMetricValue"] {{
            font-size: 2.2rem;
            font-weight: 700;
            background: linear-gradient(135deg, {_colors['accent1']} 0%, {_colors['accent2']} 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        
        div[data-testid="stMetricLabel"] {{
            font-size: 0.875rem;
            color: {_colors['text_secondary']} !important;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}
        
        div[data-testid="metric-container"] {{
            background: {_colors['bg_card']};
            padding: 1.25rem;
            border-radius: 12px;
            border: 2px solid {_colors['border']};
            box-shadow: 0 2px 8px {_colors['shadow']};
            transition: all 0.3s ease;
        }}
        
        div[data-testid="metric-container"]:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 16px {_colors['shadow']};
        }}
        
        /* ========== BUTTONS ========== */
        .stButton>button {{
            width: 100%;
            background: linear-gradient(135deg, {_colors['accent1']} 0%, {_colors['accent2']} 100%);
            color: white !important;
            border: none;
            padding: 0.875rem 1.5rem;
            font-weight: 600;
            border-radius: 12px;
            font-size: 1rem;
            transition: all 0.3s ease;
            box-shadow: 0 4px 12px rgba(14, 165, 233, 0.3);
            cursor: pointer;
        }}
        
        .stButton>button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(14, 165, 233, 0.4);
            background: linear-gradient(135deg, #0284c7 0%, #4f46e5 100%);
        }}
        
        .stButton>button:active {{
            transform: translateY(0);
        }}
        
        /* ========== INPUT FIELDS ========== */
        .stTextInput>div>div>input,
        .stNumberInput>div>div>input {{
            border-radius: 8px;
            border: 2px solid {_colors['border']};
            background: {_colors['input_bg']} !important;
            color: {_colors['text_primary']} !important;
            padding: 0.75rem;
            font-size: 0.95rem;
            transition: all 0.2s ease;
        }}
        
        .stTextInput>div>div>input:focus,
        .stNumberInput>div>div>input:focus {{
            border-color: {_colors['accent1']};
            box-shadow: 0 0 0 3px rgba(14, 165, 233, 0.2);
            outline: none;
        }}
        
        .stTextInput label,
        .stNumberInput label {{
            color: {_colors['text_primary']} !important;
            font-weight: 600;
            font-size: 0.95rem;
        }}
        
        /* ========== RADIO BUTTONS ========== */
        .stRadio>div {{
            background: {_colors['bg_card']};
            padding: 0.5rem;
            border-radius: 8px;
            border: 2px solid {_colors['border']};
        }}
        
        /* ========== EXPANDER ========== */
        div[data-testid="stExpander"] {{
            background: {_colors['bg_card']};
            border-radius: 12px;
            border: 2px solid {_colors['border']};
            margin-bottom: 1rem;
            box-shadow: 0 2px 8px {_colors['shadow']};
            transition: all 0.3s ease;
        }}
        
        div[data-testid="stExpander"]:hover {{
            box-shadow: 0 4px 16px {_colors['shadow']};
        }}
        
        div[data-testid="stExpander"] summary {{
            color: {_colors['text_primary']} !important;
            font-weight: 600;
            font-size: 1.1rem;
            padding: 1rem;
        }}
        
        div[data-testid="stExpander"] summary:hover {{
            background: {_colors['hover_bg']};
            border-radius: 10px;
        }}
        
        /* ========== SIDEBAR ========== */
        section[data-testid="stSidebar"] {{
            background: {_colors['bg_secondary']};
            border-right: 2px solid {_colors['border']};
        }}
        
        section[data-testid="stSidebar"] label {{
            color: {_colors['text_primary']} !important;
            font-weight: 600;
        }}
        
        /* ========== SECTION HEADERS ========== */
        .section-header {{
            font-size: 1.5rem;
            font-weight: 700;
            background: linear-gradient(135deg, {_colors['accent1']} 0%, {_colors['accent2']} 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin: 2rem 0 1rem 0;
            padding-bottom: 0.5rem;
            border-bottom: 3px solid {_colors['accent1']};
        }}
        
        /* ========== TRIP CARDS ========== */
        .trip-card {{
            background: {_colors['bg_card']};
            border-radius: 12px;
            padding: 1.25rem;
            margin-bottom: 0.75rem;
            border-left: 4px solid {_colors['accent1']};
            box-shadow: 0 2px 8px {_colors['shadow']};
            transition: all 0.3s ease;
        }}
        
        .trip-card:hover {{
            box-shadow: 0 4px 16px {_colors['shadow']};
            transform: translateX(4px);
        }}
        
        .trip-card.pickup {{
            border-left-color: #10b981;
        }}
        
        .trip-card.delivery {{
            border-left-color: #ef4444;
        }}
        
        .trip-card.compact {{
            padding: 0.75rem;
            margin-bottom: 0.5rem;
        }}
        
        .trip-header {{
            font-weight: 700;
            font-size: 1.1rem;
            margin-bottom: 0.5rem;
            color: {_colors['text_primary']} !important;
        }}
        
        .trip-header.compact {{
            font-size: 1rem;
        }}
        
        .trip-address {{
            color: {_colors['text_secondary']} !important;
            margin-bottom: 0.5rem;
            font-size: 0.95rem;
        }}
        
        .trip-stats {{
            display: flex;
            gap: 1rem;
            flex-wrap: wrap;
            font-size: 0.85rem;
            color: {_colors['text_secondary']} !important;
        }}
        
        .trip-stats.compact {{
            font-size: 0.8rem;
            gap: 0.5rem;
        }}
        
        .maps-link {{
            display: inline-block;
            background: linear-gradient(135deg, {_colors['accent1']} 0%, {_colors['accent2']} 100%);
            color: white !important;
            padding: 0.5rem 1rem;
            border-radius: 8px;
            text-decoration: none;
            font-weight: 600;
            font-size: 0.9rem;
            margin-top: 0.5rem;
            transition: all 0.2s ease;
        }}
        
        .maps-link:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(14, 165, 233, 0.4);
        }}
        
        .maps-link.compact {{
            padding: 0.4rem 0.8rem;
            font-size: 0.85rem;
        }}
        
        /* ========== TABS ========== */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 0.5rem;
            background: {_colors['bg_card']};
            padding: 0.5rem;
            border-radius: 12px;
            border: 2px solid {_colors['border']};
        }}
        
        .stTabs [data-baseweb="tab"] {{
            border-radius: 8px;
            padding: 0.75rem 1.5rem;
            font-weight: 600;
        }}
        
        .stTabs [aria-selected="true"] {{
            background: linear-gradient(135deg, {_colors['accent1']} 0%, {_colors['accent2']} 100%);
            color: white !important;
        }}
        
        /* ========== SCROLLBAR ========== */
        ::-webkit-scrollbar {{
            width: 8px;
            height: 8px;
        }}
        
        ::-webkit-scrollbar-track {{
            background: {_colors['bg_secondary']};
        }}
        
        ::-webkit-scrollbar-thumb {{
            background: {_colors['accent1']};
            border-radius: 4px;
        }}
        
        ::-webkit-scrollbar-thumb:hover {{
            background: {_colors['accent2']};
        }}
        
        /* ========== LOADING ANIMATION ========== */
        .loading-pulse {{
            animation: pulse 2s infinite;
        }}
        
        /* ========== SPINNER ========== */
        .stSpinner > div {{
            border-top-color: {_colors['accent1']} !important;
        }}
        
        /* ========== ALERTS ========== */
        .stAlert {{
            background: {_colors['bg_card']} !important;
            border: 2px solid {_colors['border']};
            border-radius: 8px;
        }}
    </style>
    """

def apply_theme():
    """Apply current theme to the app"""
    colors = get_theme_colors()
    css = generate_css(colors)
    st.markdown(css, unsafe_allow_html=True)