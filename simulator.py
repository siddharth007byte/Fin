"""
Real-Time Trading Simulation Engine
Supports simulation for 500+ concurrent users with live market data
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import threading
from collections import defaultdict


class TradingSimulator:
    """
    Real-time trading simulator with portfolio tracking
    """
    
    def __init__(self, initial_capital=10000):
        """
        Initialize simulator
        
        Args:
            initial_capital (float): Starting capital
        """
        self.initial_capital = initial_capital
        self.capital = initial_capital
        self.positions = {}  # {symbol: {'shares': n, 'avg_price': p}}
        self.trades = []
        self.portfolio_value_history = []
        self.trade_history = []
        
    def execute_trade(self, symbol, price, shares, trade_type='buy', timestamp=None):
        """
        Execute a trade
        
        Args:
            symbol (str): Trading symbol
            price (float): Execution price
            shares (int): Number of shares
            trade_type (str): 'buy' or 'sell'
            timestamp: Trade timestamp
            
        Returns:
            dict: Trade result
        """
        if timestamp is None:
            timestamp = datetime.now()
        
        cost = price * shares
        fee = cost * 0.001  # 0.1% trading fee
        
        if trade_type == 'buy':
            total_cost = cost + fee
            
            if total_cost > self.capital:
                return {
                    'success': False,
                    'message': 'Insufficient capital',
                    'required': total_cost,
                    'available': self.capital
                }
            
            # Update capital
            self.capital -= total_cost
            
            # Update position
            if symbol in self.positions:
                current_shares = self.positions[symbol]['shares']
                current_value = current_shares * self.positions[symbol]['avg_price']
                new_value = cost
                total_shares = current_shares + shares
                self.positions[symbol] = {
                    'shares': total_shares,
                    'avg_price': (current_value + new_value) / total_shares
                }
            else:
                self.positions[symbol] = {
                    'shares': shares,
                    'avg_price': price
                }
            
            trade_record = {
                'timestamp': timestamp,
                'symbol': symbol,
                'type': 'buy',
                'shares': shares,
                'price': price,
                'total': total_cost,
                'fee': fee
            }
            
        else:  # sell
            if symbol not in self.positions:
                return {
                    'success': False,
                    'message': f'No position in {symbol}'
                }
            
            if self.positions[symbol]['shares'] < shares:
                return {
                    'success': False,
                    'message': f'Insufficient shares. Have {self.positions[symbol]["shares"]}, trying to sell {shares}'
                }
            
            # Update capital
            proceeds = cost - fee
            self.capital += proceeds
            
            # Calculate P&L
            avg_cost = self.positions[symbol]['avg_price'] * shares
            pnl = proceeds - avg_cost
            pnl_pct = (pnl / avg_cost) * 100
            
            # Update position
            self.positions[symbol]['shares'] -= shares
            if self.positions[symbol]['shares'] == 0:
                del self.positions[symbol]
            
            trade_record = {
                'timestamp': timestamp,
                'symbol': symbol,
                'type': 'sell',
                'shares': shares,
                'price': price,
                'total': proceeds,
                'fee': fee,
                'pnl': pnl,
                'pnl_pct': pnl_pct
            }
        
        self.trades.append(trade_record)
        return {
            'success': True,
            'trade': trade_record
        }
    
    def get_portfolio_value(self, current_prices):
        """
        Calculate current portfolio value
        
        Args:
            current_prices (dict): {symbol: price}
            
        Returns:
            float: Total portfolio value
        """
        positions_value = sum(
            self.positions[symbol]['shares'] * current_prices.get(symbol, 0)
            for symbol in self.positions
        )
        return self.capital + positions_value
    
    def get_portfolio_metrics(self, current_prices):
        """
        Get comprehensive portfolio metrics
        
        Args:
            current_prices (dict): Current market prices
            
        Returns:
            dict: Portfolio metrics
        """
        total_value = self.get_portfolio_value(current_prices)
        total_return = total_value - self.initial_capital
        total_return_pct = (total_return / self.initial_capital) * 100
        
        # Calculate position details
        position_details = []
        for symbol, pos in self.positions.items():
            current_price = current_prices.get(symbol, 0)
            market_value = pos['shares'] * current_price
            cost_basis = pos['shares'] * pos['avg_price']
            unrealized_pnl = market_value - cost_basis
            unrealized_pnl_pct = (unrealized_pnl / cost_basis) * 100 if cost_basis > 0 else 0
            
            position_details.append({
                'symbol': symbol,
                'shares': pos['shares'],
                'avg_price': round(pos['avg_price'], 2),
                'current_price': round(current_price, 2),
                'market_value': round(market_value, 2),
                'unrealized_pnl': round(unrealized_pnl, 2),
                'unrealized_pnl_pct': round(unrealized_pnl_pct, 2)
            })
        
        return {
            'total_value': round(total_value, 2),
            'cash': round(self.capital, 2),
            'positions_value': round(total_value - self.capital, 2),
            'total_return': round(total_return, 2),
            'total_return_pct': round(total_return_pct, 2),
            'num_positions': len(self.positions),
            'num_trades': len(self.trades),
            'positions': position_details
        }
    
    def calculate_performance_metrics(self, returns_series):
        """
        Calculate performance metrics from returns
        
        Args:
            returns_series (pd.Series): Daily returns
            
        Returns:
            dict: Performance metrics
        """
        if len(returns_series) < 2:
            return {}
        
        # Sharpe Ratio
        sharpe = np.sqrt(252) * returns_series.mean() / returns_series.std() if returns_series.std() > 0 else 0
        
        # Maximum Drawdown
        cumulative = (1 + returns_series).cumprod()
        running_max = cumulative.cummax()
        drawdown = (cumulative - running_max) / running_max
        max_drawdown = drawdown.min() * 100
        
        # Win Rate
        winning_days = (returns_series > 0).sum()
        total_days = len(returns_series)
        win_rate = (winning_days / total_days) * 100 if total_days > 0 else 0
        
        # Volatility
        volatility = returns_series.std() * np.sqrt(252) * 100
        
        return {
            'sharpe_ratio': round(sharpe, 2),
            'max_drawdown': round(max_drawdown, 2),
            'win_rate': round(win_rate, 2),
            'volatility': round(volatility, 2),
            'avg_return': round(returns_series.mean() * 100, 2),
            'total_return': round(((1 + returns_series).prod() - 1) * 100, 2)
        }
    
    def reset(self):
        """Reset simulator to initial state"""
        self.capital = self.initial_capital
        self.positions = {}
        self.trades = []
        self.portfolio_value_history = []


class MultiUserSimulator:
    """
    Manages simulations for multiple concurrent users (500+)
    """
    
    def __init__(self):
        self.user_simulators = {}
        self.lock = threading.Lock()
        
    def create_user_session(self, user_id, initial_capital=10000):
        """
        Create a new user simulation session
        
        Args:
            user_id (str): User identifier
            initial_capital (float): Starting capital
            
        Returns:
            str: Session ID
        """
        with self.lock:
            session_id = f"{user_id}_{datetime.now().timestamp()}"
            self.user_simulators[session_id] = TradingSimulator(initial_capital)
            return session_id
    
    def get_simulator(self, session_id):
        """Get simulator for a session"""
        return self.user_simulators.get(session_id)
    
    def execute_user_trade(self, session_id, symbol, price, shares, trade_type='buy'):
        """
        Execute trade for a user session
        
        Args:
            session_id (str): User session ID
            symbol (str): Trading symbol
            price (float): Price
            shares (int): Number of shares
            trade_type (str): 'buy' or 'sell'
            
        Returns:
            dict: Trade result
        """
        simulator = self.get_simulator(session_id)
        if not simulator:
            return {'success': False, 'message': 'Invalid session'}
        
        return simulator.execute_trade(symbol, price, shares, trade_type)
    
    def get_active_sessions(self):
        """Get number of active sessions"""
        return len(self.user_simulators)
    
    def cleanup_old_sessions(self, max_age_hours=24):
        """
        Remove old inactive sessions
        
        Args:
            max_age_hours (int): Maximum session age in hours
        """
        with self.lock:
            current_time = datetime.now().timestamp()
            to_remove = []
            
            for session_id in self.user_simulators:
                session_time = float(session_id.split('_')[1])
                age_hours = (current_time - session_time) / 3600
                
                if age_hours > max_age_hours:
                    to_remove.append(session_id)
            
            for session_id in to_remove:
                del self.user_simulators[session_id]


class BacktestEngine:
    """
    Backtesting engine for strategy evaluation
    """
    
    def __init__(self, initial_capital=10000):
        self.initial_capital = initial_capital
        
    def backtest_strategy(self, df, signals, transaction_cost=0.001):
        """
        Backtest a trading strategy
        
        Args:
            df (pd.DataFrame): Historical price data
            signals (pd.Series): Trading signals (1=buy, -1=sell, 0=hold)
            transaction_cost (float): Transaction cost as decimal
            
        Returns:
            dict: Backtest results
        """
        capital = self.initial_capital
        position = 0
        portfolio_values = []
        trades = []
        
        for i in range(len(df)):
            current_price = df['close'].iloc[i]
            signal = signals.iloc[i] if i < len(signals) else 0
            
            # Execute trades based on signals
            if signal == 1 and position == 0:  # Buy signal
                shares = int(capital / current_price)
                cost = shares * current_price * (1 + transaction_cost)
                if cost <= capital:
                    capital -= cost
                    position = shares
                    trades.append({
                        'date': df.index[i],
                        'type': 'buy',
                        'price': current_price,
                        'shares': shares
                    })
            
            elif signal == -1 and position > 0:  # Sell signal
                proceeds = position * current_price * (1 - transaction_cost)
                capital += proceeds
                trades.append({
                    'date': df.index[i],
                    'type': 'sell',
                    'price': current_price,
                    'shares': position
                })
                position = 0
            
            # Calculate portfolio value
            portfolio_value = capital + (position * current_price)
            portfolio_values.append(portfolio_value)
        
        # Calculate returns
        returns = pd.Series(portfolio_values).pct_change().dropna()
        
        # Calculate metrics
        final_value = portfolio_values[-1]
        total_return = ((final_value - self.initial_capital) / self.initial_capital) * 100
        
        metrics = {
            'initial_capital': self.initial_capital,
            'final_value': round(final_value, 2),
            'total_return': round(total_return, 2),
            'num_trades': len(trades),
            'sharpe_ratio': round(np.sqrt(252) * returns.mean() / returns.std() if returns.std() > 0 else 0, 2),
            'max_drawdown': self._calculate_max_drawdown(portfolio_values),
            'win_rate': self._calculate_win_rate(trades)
        }
        
        return {
            'metrics': metrics,
            'portfolio_values': portfolio_values,
            'trades': trades
        }
    
    def _calculate_max_drawdown(self, portfolio_values):
        """Calculate maximum drawdown"""
        values = pd.Series(portfolio_values)
        running_max = values.cummax()
        drawdown = ((values - running_max) / running_max) * 100
        return round(drawdown.min(), 2)
    
    def _calculate_win_rate(self, trades):
        """Calculate win rate from trades"""
        if len(trades) < 2:
            return 0
        
        winning_trades = 0
        for i in range(1, len(trades)):
            if trades[i]['type'] == 'sell' and i > 0:
                if trades[i]['price'] > trades[i-1]['price']:
                    winning_trades += 1
        
        total_closed_trades = sum(1 for t in trades if t['type'] == 'sell')
        return round((winning_trades / total_closed_trades * 100) if total_closed_trades > 0 else 0, 2)
