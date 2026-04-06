import os

# Data paths
DATA_PATH = os.path.join(os.path.dirname(__file__), 'data')

# Supported encodings for CSV files
SUPPORTED_ENCODINGS = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']

# App configuration
APP_TITLE = "IPL Analytics Dashboard"
APP_VERSION = "1.0.0"

# Chart colors
COLOR_SCHEMES = {
    'primary': '#0066CC',
    'secondary': '#FF4B4B',
    'success': '#00CC66',
    'warning': '#FFA500'
}