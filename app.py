"""
AlgoWealth - Algorithmic Trading Platform
Main Streamlit Application
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta

from data_fetcher import DataFetcher, get_popular_symbols
from indicators import TechnicalIndicators, calculate_sharpe_ratio, calculate_max_drawdown, calculate_win_rate
from ml_strategy import StrategyRecommender, SignalEnhancer
from risk_profile import RiskProfiler, create_sample_profile
from simulator import TradingSimulator, BacktestEngine


# Page configuration
st.set_page_config(
    page_title="AlgoWealth - Algorithmic Trading Platform",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .success-text {
        color: #28a745;
        font-weight: bold;
    }
    .danger-text {
        color: #dc3545;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables"""
    if 'data_fetcher' not in st.session_state:
        st.session_state.data_fetcher = DataFetcher()
    
    if 'strategy_recommender' not in st.session_state:
        st.session_state.strategy_recommender = StrategyRecommender()
    
    if 'risk_profiler' not in st.session_state:
        st.session_state.risk_profiler = RiskProfiler()
    
    if 'simulator' not in st.session_state:
        st.session_state.simulator = TradingSimulator()
    
    if 'risk_profile' not in st.session_state:
        st.session_state.risk_profile = None
    
    if 'current_data' not in st.session_state:
        st.session_state.current_data = None


def render_header():
    """Render application header"""
    st.markdown('<h1 class="main-header">📈 AlgoWealth</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; color: #666;">ML-Powered Algorithmic Trading Platform</p>', 
                unsafe_allow_html=True)
    st.markdown("---")


def render_sidebar():
    """Render sidebar navigation"""
    st.sidebar.title("Navigation")
    
    page = st.sidebar.radio(
        "Select Page",
        ["Dashboard", "Risk Profile", "Strategy Recommendation", "Live Trading", "Backtesting", "Analytics"]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### Quick Stats")
    
    # Display quick stats
    if st.session_state.simulator:
        metrics = st.session_state.simulator.get_portfolio_metrics({})
        st.sidebar.metric("Portfolio Value", f"${metrics['total_value']:,.2f}")
        st.sidebar.metric("Total Return", f"{metrics['total_return_pct']:.2f}%")
        st.sidebar.metric("Active Positions", metrics['num_positions'])
    
    return page


def page_dashboard():
    """Dashboard page"""
    st.header("Market Dashboard")
    
    # Symbol selection
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        symbol = st.text_input("Enter Symbol", value="AAPL", help="e.g., AAPL, GOOGL, BTC-USD")
    
    with col2:
        period = st.selectbox("Period", ["1mo", "3mo", "6mo", "1y", "2y"], index=1)
    
    with col3:
        if st.button("Fetch Data", type="primary"):
            with st.spinner("Fetching market data..."):
                df = st.session_state.data_fetcher.fetch_stock_data(symbol, period=period)
                if df is not None:
                    st.session_state.current_data = df
                    st.success(f"Successfully fetched {len(df)} data points for {symbol}")
                else:
                    st.error(f"Failed to fetch data for {symbol}")
    
    if st.session_state.current_data is not None:
        df = st.session_state.current_data
        
        # Calculate indicators
        tech_indicators = TechnicalIndicators(df)
        tech_indicators.add_all_indicators()
        df_with_indicators = tech_indicators.get_dataframe()
        
        # Price chart
        st.subheader("Price Chart with Indicators")
        
        fig = go.Figure()
        
        # Candlestick
        fig.add_trace(go.Candlestick(
            x=df_with_indicators.index,
            open=df_with_indicators['open'],
            high=df_with_indicators['high'],
            low=df_with_indicators['low'],
            close=df_with_indicators['close'],
            name='Price'
        ))
        
        # Add moving averages
        fig.add_trace(go.Scatter(
            x=df_with_indicators.index,
            y=df_with_indicators['sma_20'],
            name='SMA 20',
            line=dict(color='orange')
        ))
        
        fig.add_trace(go.Scatter(
            x=df_with_indicators.index,
            y=df_with_indicators['sma_50'],
            name='SMA 50',
            line=dict(color='blue')
        ))
        
        fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Price",
            height=500,
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Technical indicators
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("RSI Indicator")
            fig_rsi = go.Figure()
            fig_rsi.add_trace(go.Scatter(
                x=df_with_indicators.index,
                y=df_with_indicators['rsi'],
                name='RSI',
                line=dict(color='purple')
            ))
            fig_rsi.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="Overbought")
            fig_rsi.add_hline(y=30, line_dash="dash", line_color="green", annotation_text="Oversold")
            fig_rsi.update_layout(height=300)
            st.plotly_chart(fig_rsi, use_container_width=True)
        
        with col2:
            st.subheader("MACD Indicator")
            fig_macd = go.Figure()
            fig_macd.add_trace(go.Scatter(
                x=df_with_indicators.index,
                y=df_with_indicators['macd'],
                name='MACD',
                line=dict(color='blue')
            ))
            fig_macd.add_trace(go.Scatter(
                x=df_with_indicators.index,
                y=df_with_indicators['macd_signal'],
                name='Signal',
                line=dict(color='red')
            ))
            fig_macd.update_layout(height=300)
            st.plotly_chart(fig_macd, use_container_width=True)
        
        # Market metrics
        st.subheader("Market Metrics")
        
        returns = df['close'].pct_change().dropna()
        volatility = returns.std() * np.sqrt(252) * 100
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Current Price", f"${df['close'].iloc[-1]:.2f}")
        
        with col2:
            price_change = df['close'].iloc[-1] - df['close'].iloc[-2]
            price_change_pct = (price_change / df['close'].iloc[-2]) * 100
            st.metric("24h Change", f"${price_change:.2f}", f"{price_change_pct:.2f}%")
        
        with col3:
            st.metric("Volatility (Annual)", f"{volatility:.2f}%")
        
        with col4:
            st.metric("RSI", f"{df_with_indicators['rsi'].iloc[-1]:.2f}")


def page_risk_profile():
    """Risk profile assessment page"""
    st.header("Risk Profile Assessment")
    
    st.write("Complete this questionnaire to determine your risk tolerance and get personalized strategy recommendations.")
    
    profiler = st.session_state.risk_profiler
    answers = {}
    
    for question in profiler.questions:
        st.subheader(question['question'])
        answer = st.radio(
            "Select your answer:",
            options=list(question['options'].keys()),
            key=question['id']
        )
        answers[question['id']] = answer
    
    if st.button("Calculate Risk Profile", type="primary"):
        profile = profiler.calculate_risk_score(answers)
        st.session_state.risk_profile = profile
        
        st.success("Risk profile calculated successfully!")
        
        # Display results
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Risk Score", f"{profile['risk_score']:.1f}/10")
            st.metric("Category", profile['category'])
        
        with col2:
            st.info(profile['description'])
        
        # Display recommended allocation
        st.subheader("Recommended Asset Allocation")
        
        allocation = profile['recommended_allocation']
        fig = go.Figure(data=[go.Pie(
            labels=list(allocation.keys()),
            values=list(allocation.values()),
            hole=.3
        )])
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)


def page_strategy_recommendation():
    """Strategy recommendation page"""
    st.header("AI Strategy Recommendation")
    
    if st.session_state.risk_profile is None:
        st.warning("Please complete the Risk Profile Assessment first!")
        if st.button("Go to Risk Profile"):
            st.rerun()
        return
    
    if st.session_state.current_data is None:
        st.warning("Please fetch market data from the Dashboard first!")
        return
    
    df = st.session_state.current_data
    
    # Add indicators
    tech_indicators = TechnicalIndicators(df)
    tech_indicators.add_all_indicators()
    df_with_indicators = tech_indicators.get_dataframe()
    
    if st.button("Get Strategy Recommendation", type="primary"):
        with st.spinner("Analyzing market conditions and your risk profile..."):
            recommender = st.session_state.strategy_recommender
            recommendation = recommender.recommend_strategy(
                df_with_indicators,
                st.session_state.risk_profile
            )
            
            st.success("Strategy recommendation generated!")
            
            # Display recommendation
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.subheader("Recommended Strategy")
                st.markdown(f"### {recommendation['strategy']}")
                st.metric("Confidence", f"{recommendation['confidence']:.1f}%")
                
                if 'reasoning' in recommendation:
                    st.info(f"**Reasoning:** {recommendation['reasoning']}")
            
            with col2:
                st.subheader("Alternative Strategies")
                if 'all_probabilities' in recommendation:
                    for strategy, prob in recommendation['all_probabilities'].items():
                        if strategy != recommendation['strategy']:
                            st.write(f"**{strategy}:** {prob:.1f}%")


def page_live_trading():
    """Live trading simulation page"""
    st.header("Live Trading Simulation")
    
    simulator = st.session_state.simulator
    
    # Trading interface
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Place Order")
        
        symbol = st.text_input("Symbol", value="AAPL")
        
        col_a, col_b, col_c = st.columns(3)
        
        with col_a:
            shares = st.number_input("Shares", min_value=1, value=10)
        
        with col_b:
            price = st.number_input("Price", min_value=0.01, value=100.0, step=0.01)
        
        with col_c:
            trade_type = st.selectbox("Type", ["buy", "sell"])
        
        if st.button("Execute Trade", type="primary"):
            result = simulator.execute_trade(symbol, price, shares, trade_type)
            
            if result['success']:
                st.success(f"Trade executed successfully!")
                st.json(result['trade'])
            else:
                st.error(result['message'])
    
    with col2:
        st.subheader("Quick Info")
        
        # Fetch current price
        current_price = st.session_state.data_fetcher.get_latest_price(symbol)
        if current_price:
            st.metric("Current Price", f"${current_price:.2f}")
    
    # Portfolio overview
    st.subheader("Portfolio Overview")
    
    # Get current prices for positions
    current_prices = {}
    for sym in simulator.positions.keys():
        price = st.session_state.data_fetcher.get_latest_price(sym)
        if price:
            current_prices[sym] = price
    
    metrics = simulator.get_portfolio_metrics(current_prices)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Value", f"${metrics['total_value']:,.2f}")
    
    with col2:
        st.metric("Cash", f"${metrics['cash']:,.2f}")
    
    with col3:
        return_color = "normal" if metrics['total_return'] >= 0 else "inverse"
        st.metric("Total Return", f"${metrics['total_return']:,.2f}", 
                 f"{metrics['total_return_pct']:.2f}%", delta_color=return_color)
    
    with col4:
        st.metric("Positions", metrics['num_positions'])
    
    # Positions table
    if metrics['positions']:
        st.subheader("Current Positions")
        positions_df = pd.DataFrame(metrics['positions'])
        st.dataframe(positions_df, use_container_width=True)
    
    # Trade history
    if simulator.trades:
        st.subheader("Recent Trades")
        trades_df = pd.DataFrame(simulator.trades[-10:])
        st.dataframe(trades_df, use_container_width=True)


def page_backtesting():
    """Backtesting page"""
    st.header("Strategy Backtesting")
    
    if st.session_state.current_data is None:
        st.warning("Please fetch market data from the Dashboard first!")
        return
    
    df = st.session_state.current_data
    
    col1, col2 = st.columns(2)
    
    with col1:
        initial_capital = st.number_input("Initial Capital", value=10000, step=1000)
    
    with col2:
        transaction_cost = st.number_input("Transaction Cost (%)", value=0.1, step=0.1) / 100
    
    if st.button("Run Backtest", type="primary"):
        with st.spinner("Running backtest..."):
            # Add indicators
            tech_indicators = TechnicalIndicators(df)
            tech_indicators.add_all_indicators()
            df_with_indicators = tech_indicators.get_dataframe()
            
            # Generate signals
            signals = tech_indicators.generate_signals()
            
            # Run backtest
            backtest_engine = BacktestEngine(initial_capital)
            results = backtest_engine.backtest_strategy(
                df_with_indicators,
                signals,
                transaction_cost
            )
            
            # Display results
            st.success("Backtest completed!")
            
            # Metrics
            st.subheader("Performance Metrics")
            
            col1, col2, col3, col4 = st.columns(4)
            
            metrics = results['metrics']
            
            with col1:
                st.metric("Initial Capital", f"${metrics['initial_capital']:,.2f}")
            
            with col2:
                st.metric("Final Value", f"${metrics['final_value']:,.2f}")
            
            with col3:
                st.metric("Total Return", f"{metrics['total_return']:.2f}%")
            
            with col4:
                st.metric("Sharpe Ratio", f"{metrics['sharpe_ratio']:.2f}")
            
            col5, col6, col7, col8 = st.columns(4)
            
            with col5:
                st.metric("Max Drawdown", f"{metrics['max_drawdown']:.2f}%")
            
            with col6:
                st.metric("Win Rate", f"{metrics['win_rate']:.2f}%")
            
            with col7:
                st.metric("Number of Trades", metrics['num_trades'])
            
            # Portfolio value chart
            st.subheader("Portfolio Value Over Time")
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df.index,
                y=results['portfolio_values'],
                name='Portfolio Value',
                line=dict(color='green')
            ))
            fig.update_layout(
                xaxis_title="Date",
                yaxis_title="Portfolio Value ($)",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Trades
            if results['trades']:
                st.subheader("Trade History")
                trades_df = pd.DataFrame(results['trades'])
                st.dataframe(trades_df, use_container_width=True)


def page_analytics():
    """Analytics and insights page"""
    st.header("Analytics & Insights")
    
    if st.session_state.current_data is None:
        st.warning("Please fetch market data from the Dashboard first!")
        return
    
    df = st.session_state.current_data
    
    # Calculate returns
    returns = df['close'].pct_change().dropna()
    
    # Performance metrics
    st.subheader("Statistical Analysis")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        sharpe = calculate_sharpe_ratio(returns)
        st.metric("Sharpe Ratio", f"{sharpe:.2f}")
    
    with col2:
        max_dd = calculate_max_drawdown(returns)
        st.metric("Max Drawdown", f"{max_dd*100:.2f}%")
    
    with col3:
        volatility = returns.std() * np.sqrt(252) * 100
        st.metric("Volatility (Annual)", f"{volatility:.2f}%")
    
    # Returns distribution
    st.subheader("Returns Distribution")
    
    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=returns * 100,
        nbinsx=50,
        name='Returns',
        marker_color='blue'
    ))
    fig.update_layout(
        xaxis_title="Return (%)",
        yaxis_title="Frequency",
        height=400
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Cumulative returns
    st.subheader("Cumulative Returns")
    
    cumulative_returns = (1 + returns).cumprod()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=cumulative_returns.index,
        y=cumulative_returns.values,
        name='Cumulative Returns',
        line=dict(color='green')
    ))
    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Cumulative Return",
        height=400
    )
    st.plotly_chart(fig, use_container_width=True)


def main():
    """Main application"""
    initialize_session_state()
    render_header()
    
    page = render_sidebar()
    
    # Route to appropriate page
    if page == "Dashboard":
        page_dashboard()
    elif page == "Risk Profile":
        page_risk_profile()
    elif page == "Strategy Recommendation":
        page_strategy_recommendation()
    elif page == "Live Trading":
        page_live_trading()
    elif page == "Backtesting":
        page_backtesting()
    elif page == "Analytics":
        page_analytics()
    
    # Footer
    st.markdown("---")
    st.markdown(
        '<p style="text-align: center; color: #666;">AlgoWealth © 2024 | Built with Streamlit & Python</p>',
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
