"""
Data Fetching Module
Handles data ingestion from financial APIs
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import time


class DataFetcher:
    """
    Fetch market data from various sources
    """
    
    def __init__(self):
        self.cache = {}
        self.cache_timeout = 300  # 5 minutes
        
    def fetch_stock_data(self, symbol, period='1mo', interval='1d'):
        """
        Fetch stock data using yfinance
        
        Args:
            symbol (str): Stock symbol (e.g., 'AAPL', 'GOOGL')
            period (str): Data period ('1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', 'max')
            interval (str): Data interval ('1m', '5m', '15m', '30m', '1h', '1d', '1wk', '1mo')
            
        Returns:
            pd.DataFrame: OHLCV data
        """
        cache_key = f"{symbol}_{period}_{interval}"
        
        # Check cache
        if cache_key in self.cache:
            cached_data, timestamp = self.cache[cache_key]
            if time.time() - timestamp < self.cache_timeout:
                return cached_data
        
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)
            
            if df.empty:
                print(f"No data found for {symbol}")
                return None
            
            # Standardize column names
            df.columns = [col.lower() for col in df.columns]
            
            # Cache the data
            self.cache[cache_key] = (df, time.time())
            
            return df
            
        except Exception as e:
            print(f"Error fetching data for {symbol}: {e}")
            return None
    
    def fetch_crypto_data(self, symbol, period='1mo', interval='1d'):
        """
        Fetch cryptocurrency data
        
        Args:
            symbol (str): Crypto symbol (e.g., 'BTC-USD', 'ETH-USD')
            period (str): Data period
            interval (str): Data interval
            
        Returns:
            pd.DataFrame: OHLCV data
        """
        # Ensure proper crypto format
        if not symbol.endswith('-USD'):
            symbol = f"{symbol}-USD"
        
        return self.fetch_stock_data(symbol, period, interval)
    
    def fetch_multiple_symbols(self, symbols, period='1mo', interval='1d'):
        """
        Fetch data for multiple symbols
        
        Args:
            symbols (list): List of symbols
            period (str): Data period
            interval (str): Data interval
            
        Returns:
            dict: {symbol: DataFrame}
        """
        data = {}
        for symbol in symbols:
            df = self.fetch_stock_data(symbol, period, interval)
            if df is not None:
                data[symbol] = df
            time.sleep(0.1)  # Rate limiting
        
        return data
    
    def get_latest_price(self, symbol):
        """
        Get the latest price for a symbol
        
        Args:
            symbol (str): Trading symbol
            
        Returns:
            float: Latest price
        """
        df = self.fetch_stock_data(symbol, period='1d', interval='1m')
        if df is not None and not df.empty:
            return df['close'].iloc[-1]
        return None
    
    def get_market_info(self, symbol):
        """
        Get comprehensive market information
        
        Args:
            symbol (str): Trading symbol
            
        Returns:
            dict: Market information
        """
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            return {
                'symbol': symbol,
                'name': info.get('longName', 'N/A'),
                'current_price': info.get('currentPrice', 0),
                'market_cap': info.get('marketCap', 0),
                'volume': info.get('volume', 0),
                'avg_volume': info.get('averageVolume', 0),
                'pe_ratio': info.get('trailingPE', 0),
                'dividend_yield': info.get('dividendYield', 0),
                '52w_high': info.get('fiftyTwoWeekHigh', 0),
                '52w_low': info.get('fiftyTwoWeekLow', 0),
                'beta': info.get('beta', 0)
            }
        except Exception as e:
            print(f"Error fetching market info for {symbol}: {e}")
            return {}
    
    def generate_synthetic_data(self, symbol='SYNTHETIC', days=90, start_price=100):
        """
        Generate synthetic market data for testing
        
        Args:
            symbol (str): Symbol name
            days (int): Number of days
            start_price (float): Starting price
            
        Returns:
            pd.DataFrame: Synthetic OHLCV data
        """
        dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
        
        # Generate random walk with drift
        returns = np.random.normal(0.0005, 0.02, days)
        prices = start_price * (1 + returns).cumprod()
        
        # Generate OHLC
        data = {
            'open': prices * (1 + np.random.normal(0, 0.005, days)),
            'high': prices * (1 + np.abs(np.random.normal(0.01, 0.01, days))),
            'low': prices * (1 - np.abs(np.random.normal(0.01, 0.01, days))),
            'close': prices,
            'volume': np.random.randint(1000000, 10000000, days)
        }
        
        df = pd.DataFrame(data, index=dates)
        
        # Ensure high is highest and low is lowest
        df['high'] = df[['open', 'high', 'close']].max(axis=1)
        df['low'] = df[['open', 'low', 'close']].min(axis=1)
        
        return df


class RealTimeDataStream:
    """
    Simulates real-time data streaming
    """
    
    def __init__(self):
        self.subscribers = {}
        self.active = False
        
    def subscribe(self, symbol, callback):
        """
        Subscribe to real-time updates
        
        Args:
            symbol (str): Trading symbol
            callback (function): Callback function for updates
        """
        if symbol not in self.subscribers:
            self.subscribers[symbol] = []
        self.subscribers[symbol].append(callback)
    
    def unsubscribe(self, symbol, callback):
        """Unsubscribe from updates"""
        if symbol in self.subscribers:
            self.subscribers[symbol].remove(callback)
    
    def start_streaming(self):
        """Start the data stream (simulated)"""
        self.active = True
        # In production, this would connect to a WebSocket or similar
    
    def stop_streaming(self):
        """Stop the data stream"""
        self.active = False
    
    def simulate_tick(self, symbol, price, volume):
        """
        Simulate a price tick
        
        Args:
            symbol (str): Trading symbol
            price (float): Current price
            volume (int): Volume
        """
        if symbol in self.subscribers:
            tick_data = {
                'symbol': symbol,
                'price': price,
                'volume': volume,
                'timestamp': datetime.now()
            }
            
            for callback in self.subscribers[symbol]:
                callback(tick_data)


# Popular symbols for quick access
POPULAR_STOCKS = [
    'AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA',
    'META', 'NVDA', 'JPM', 'V', 'WMT'
]

POPULAR_CRYPTO = [
    'BTC-USD', 'ETH-USD', 'BNB-USD', 'SOL-USD', 'ADA-USD'
]

MAJOR_INDICES = [
    '^GSPC',  # S&P 500
    '^DJI',   # Dow Jones
    '^IXIC',  # NASDAQ
    '^VIX'    # VIX
]


def get_popular_symbols():
    """Get list of popular trading symbols"""
    return {
        'Stocks': POPULAR_STOCKS,
        'Crypto': POPULAR_CRYPTO,
        'Indices': MAJOR_INDICES
    }


def validate_symbol(symbol):
    """
    Validate if a symbol exists
    
    Args:
        symbol (str): Trading symbol
        
    Returns:
        bool: True if valid
    """
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        return 'currentPrice' in info or 'regularMarketPrice' in info
    except:
        return False
