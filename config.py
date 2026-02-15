"""
AlgoWealth Configuration Module
Central configuration for the trading platform
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Main configuration class"""
    
    # Application Settings
    APP_NAME = "AlgoWealth"
    VERSION = "1.0.0"
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    
    # Trading Settings
    INITIAL_CAPITAL = float(os.getenv('INITIAL_CAPITAL', '10000'))
    DEFAULT_TRANSACTION_COST = float(os.getenv('DEFAULT_TRANSACTION_COST', '0.001'))
    MAX_POSITION_SIZE = float(os.getenv('MAX_POSITION_SIZE', '0.20'))
    ENABLE_PAPER_TRADING = os.getenv('ENABLE_PAPER_TRADING', 'true').lower() == 'true'
    
    # Data Settings
    DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
    CACHE_TIMEOUT = int(os.getenv('CACHE_TIMEOUT', '300'))
    
    # ML Model Settings
    MODEL_DIR = os.path.join(os.path.dirname(__file__), 'models')
    MODEL_UPDATE_INTERVAL = int(os.getenv('MODEL_UPDATE_INTERVAL', '86400'))
    TRAINING_DATA_DAYS = int(os.getenv('TRAINING_DATA_DAYS', '365'))
    SIGNAL_CONFIDENCE_THRESHOLD = float(os.getenv('SIGNAL_CONFIDENCE_THRESHOLD', '0.70'))
    
    # API Configuration
    FINANCIAL_API_KEY = os.getenv('FINANCIAL_API_KEY', '')
    ALPHA_VANTAGE_KEY = os.getenv('ALPHA_VANTAGE_KEY', '')
    COINMARKETCAP_KEY = os.getenv('COINMARKETCAP_KEY', '')
    
    # Solana Configuration
    SOLANA_RPC_URL = os.getenv('SOLANA_RPC_URL', 'https://api.mainnet-beta.solana.com')
    SOLANA_WALLET_ADDRESS = os.getenv('SOLANA_WALLET_ADDRESS', '')
    
    # Database Configuration
    DATABASE_URL = os.getenv('DATABASE_URL', '')
    REDIS_URL = os.getenv('REDIS_URL', '')
    
    # Performance Settings
    MAX_CONCURRENT_USERS = int(os.getenv('MAX_CONCURRENT_USERS', '500'))
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.path.join(os.path.dirname(__file__), 'logs', 'algowealth.log')
    
    # Security
    SECRET_KEY = os.getenv('SECRET_KEY', 'default-secret-key-change-in-production')
    SESSION_TIMEOUT = int(os.getenv('SESSION_TIMEOUT', '3600'))
    
    # Monitoring
    ENABLE_METRICS = os.getenv('ENABLE_METRICS', 'true').lower() == 'true'
    METRICS_PORT = int(os.getenv('METRICS_PORT', '9090'))


class TradingStrategies:
    """Trading strategy configurations"""
    
    CONSERVATIVE = {
        'name': 'Conservative',
        'max_position_size': 0.05,
        'stop_loss': 0.02,
        'take_profit': 0.05,
        'max_leverage': 1.0,
        'allowed_instruments': ['stocks', 'bonds']
    }
    
    MODERATE = {
        'name': 'Moderate',
        'max_position_size': 0.10,
        'stop_loss': 0.05,
        'take_profit': 0.10,
        'max_leverage': 1.5,
        'allowed_instruments': ['stocks', 'etfs', 'crypto']
    }
    
    AGGRESSIVE = {
        'name': 'Aggressive',
        'max_position_size': 0.20,
        'stop_loss': 0.10,
        'take_profit': 0.25,
        'max_leverage': 2.0,
        'allowed_instruments': ['stocks', 'crypto', 'options']
    }


class IndicatorSettings:
    """Technical indicator default settings"""
    
    RSI_PERIOD = 14
    RSI_OVERBOUGHT = 70
    RSI_OVERSOLD = 30
    
    MACD_FAST = 12
    MACD_SLOW = 26
    MACD_SIGNAL = 9
    
    BB_PERIOD = 20
    BB_STD = 2
    
    SMA_SHORT = 20
    SMA_MEDIUM = 50
    SMA_LONG = 200
    
    ATR_PERIOD = 14


# Create necessary directories
os.makedirs(Config.DATA_DIR, exist_ok=True)
os.makedirs(Config.MODEL_DIR, exist_ok=True)
os.makedirs(os.path.dirname(Config.LOG_FILE), exist_ok=True)


def get_strategy_config(risk_level):
    """
    Get strategy configuration based on risk level
    
    Args:
        risk_level (str): 'conservative', 'moderate', or 'aggressive'
        
    Returns:
        dict: Strategy configuration
    """
    strategies = {
        'conservative': TradingStrategies.CONSERVATIVE,
        'moderate': TradingStrategies.MODERATE,
        'aggressive': TradingStrategies.AGGRESSIVE
    }
    
    return strategies.get(risk_level.lower(), TradingStrategies.MODERATE)


if __name__ == '__main__':
    # Print configuration for verification
    print(f"AlgoWealth Configuration v{Config.VERSION}")
    print(f"Initial Capital: ${Config.INITIAL_CAPITAL:,.2f}")
    print(f"Transaction Cost: {Config.DEFAULT_TRANSACTION_COST*100:.2f}%")
    print(f"Max Concurrent Users: {Config.MAX_CONCURRENT_USERS}")
    print(f"Data Directory: {Config.DATA_DIR}")
    print(f"Model Directory: {Config.MODEL_DIR}")
    print(f"Cache Timeout: {Config.CACHE_TIMEOUT}s")
