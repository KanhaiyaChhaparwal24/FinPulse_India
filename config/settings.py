import os

# General settings for FinPulse India
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
MODELS_DIR = os.path.join(BASE_DIR, 'models')
LOG_LEVEL = 'INFO'
CACHE_TIMEOUT = 300
