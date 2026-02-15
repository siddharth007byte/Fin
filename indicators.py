"""
Technical Indicators Module
Implements various technical indicators for trading strategies
"""

import pandas as pd
import numpy as np
from ta.trend import SMAIndicator, EMAIndicator, MACD
from ta.momentum import RSIIndicator, StochasticOscillator
from ta.volatility import BollingerBands, AverageTrueRange
from ta.volume import OnBalanceVolumeIndicator


class TechnicalIndicators:
    """Calculate technical indicators for trading analysis"""
    
    def __init__(self, df):
        """
        Initialize with price data
        
        Args:
            df (pd.DataFrame): DataFrame with OHLCV data
        """
        self.df = df.copy()
        
    def add_sma(self, period=20):
        """Add Simple Moving Average"""
        sma = SMAIndicator(close=self.df['close'], window=period)
        self.df[f'sma_{period}'] = sma.sma_indicator()
        return self
    
    def add_ema(self, period=20):
        """Add Exponential Moving Average"""
        ema = EMAIndicator(close=self.df['close'], window=period)
        self.df[f'ema_{period}'] = ema.ema_indicator()
        return self
    
    def add_rsi(self, period=14):
        """Add Relative Strength Index"""
        rsi = RSIIndicator(close=self.df['close'], window=period)
        self.df['rsi'] = rsi.rsi()
        return self
    
    def add_macd(self):
        """Add MACD indicator"""
        macd = MACD(close=self.df['close'])
        self.df['macd'] = macd.macd()
        self.df['macd_signal'] = macd.macd_signal()
        self.df['macd_diff'] = macd.macd_diff()
        return self
    
    def add_bollinger_bands(self, period=20, std=2):
        """Add Bollinger Bands"""
        bb = BollingerBands(close=self.df['close'], window=period, window_dev=std)
        self.df['bb_upper'] = bb.bollinger_hband()
        self.df['bb_middle'] = bb.bollinger_mavg()
        self.df['bb_lower'] = bb.bollinger_lband()
        self.df['bb_width'] = bb.bollinger_wband()
        return self
    
    def add_stochastic(self, period=14):
        """Add Stochastic Oscillator"""
        stoch = StochasticOscillator(
            high=self.df['high'],
            low=self.df['low'],
            close=self.df['close'],
            window=period
        )
        self.df['stoch_k'] = stoch.stoch()
        self.df['stoch_d'] = stoch.stoch_signal()
        return self
    
    def add_atr(self, period=14):
        """Add Average True Range"""
        atr = AverageTrueRange(
            high=self.df['high'],
            low=self.df['low'],
            close=self.df['close'],
            window=period
        )
        self.df['atr'] = atr.average_true_range()
        return self
    
    def add_obv(self):
        """Add On-Balance Volume"""
        obv = OnBalanceVolumeIndicator(
            close=self.df['close'],
            volume=self.df['volume']
        )
        self.df['obv'] = obv.on_balance_volume()
        return self
    
    def add_all_indicators(self):
        """Add all technical indicators"""
        self.add_sma(20).add_sma(50).add_sma(200)
        self.add_ema(12).add_ema(26)
        self.add_rsi()
        self.add_macd()
        self.add_bollinger_bands()
        self.add_stochastic()
        self.add_atr()
        self.add_obv()
        return self
    
    def get_dataframe(self):
        """Return the dataframe with indicators"""
        return self.df
    
    def generate_signals(self):
        """
        Generate trading signals based on indicators
        
        Returns:
            pd.Series: Trading signals (1=Buy, -1=Sell, 0=Hold)
        """
        signals = pd.Series(0, index=self.df.index)
        
        # RSI signals
        signals[(self.df['rsi'] < 30)] = 1  # Oversold - Buy
        signals[(self.df['rsi'] > 70)] = -1  # Overbought - Sell
        
        # MACD signals
        signals[(self.df['macd_diff'] > 0) & (self.df['macd_diff'].shift(1) <= 0)] = 1
        signals[(self.df['macd_diff'] < 0) & (self.df['macd_diff'].shift(1) >= 0)] = -1
        
        # Bollinger Bands signals
        signals[self.df['close'] < self.df['bb_lower']] = 1
        signals[self.df['close'] > self.df['bb_upper']] = -1
        
        return signals


def calculate_sharpe_ratio(returns, risk_free_rate=0.02):
    """
    Calculate Sharpe Ratio
    
    Args:
        returns (pd.Series): Returns series
        risk_free_rate (float): Risk-free rate (annual)
        
    Returns:
        float: Sharpe ratio
    """
    excess_returns = returns - risk_free_rate / 252
    return np.sqrt(252) * excess_returns.mean() / excess_returns.std()


def calculate_max_drawdown(returns):
    """
    Calculate Maximum Drawdown
    
    Args:
        returns (pd.Series): Returns series
        
    Returns:
        float: Maximum drawdown as percentage
    """
    cumulative = (1 + returns).cumprod()
    running_max = cumulative.cummax()
    drawdown = (cumulative - running_max) / running_max
    return drawdown.min()


def calculate_win_rate(signals, returns):
    """
    Calculate win rate of signals
    
    Args:
        signals (pd.Series): Trading signals
        returns (pd.Series): Returns series
        
    Returns:
        float: Win rate as percentage
    """
    signal_returns = returns[signals != 0] * signals[signals != 0]
    winning_trades = (signal_returns > 0).sum()
    total_trades = (signals != 0).sum()
    
    if total_trades == 0:
        return 0
    
    return (winning_trades / total_trades) * 100
