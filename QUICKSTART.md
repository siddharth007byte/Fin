# AlgoWealth - Quick Start Guide

Welcome to AlgoWealth! This guide will help you get started with the platform in minutes.

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Git (optional, for version control)

## Installation

### 1. Quick Setup (Automated)

The easiest way to set up AlgoWealth is using the automated setup script:

```bash
# Make the setup script executable
chmod +x setup.sh

# Run the setup script
./setup.sh
```

This script will:
- Check your Python installation
- Create a virtual environment
- Install all dependencies
- Set up necessary directories
- Create configuration files

### 2. Manual Setup

If you prefer manual setup:

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create necessary directories
mkdir -p data/raw data/processed models logs

# Copy environment configuration
cp .env.example .env
```

## Configuration

Edit the `.env` file with your settings:

```bash
nano .env  # or use your preferred editor
```

Key settings to configure:
- `INITIAL_CAPITAL`: Starting capital for trading (default: 10000)
- `FINANCIAL_API_KEY`: Your financial data API key (optional for basic usage)
- `SOLANA_RPC_URL`: Solana RPC endpoint (if using blockchain features)

## Running the Application

### Start the Web Interface

```bash
# Activate virtual environment (if not already activated)
source venv/bin/activate

# Run Streamlit app
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`

## Basic Usage

### 1. Dashboard
- Enter a stock symbol (e.g., AAPL, GOOGL)
- Click "Fetch Data" to load market data
- View price charts and technical indicators

### 2. Risk Profile
- Complete the risk assessment questionnaire
- Get your personalized risk score
- View recommended asset allocation

### 3. Strategy Recommendation
- After completing risk profile, get AI-powered strategy suggestions
- View confidence scores for different strategies
- Understand the reasoning behind recommendations

### 4. Live Trading Simulation
- Place buy/sell orders in a simulated environment
- Track your portfolio performance
- View position details and trade history

### 5. Backtesting
- Test strategies against historical data
- View performance metrics (Sharpe ratio, max drawdown, win rate)
- Analyze trade history

## Automated Data Fetching

To schedule automated data fetching:

```bash
# Make the script executable
chmod +x scripts/fetch_market_data.sh

# Add to crontab for automatic execution every 15 minutes
crontab -e

# Add this line:
*/15 * * * * /path/to/algowealth/scripts/fetch_market_data.sh
```

## Testing

Run the test suite:

```bash
# Activate virtual environment
source venv/bin/activate

# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_indicators.py -v
```

## Features Overview

### Core Features
- **Real-time Market Data**: Fetch live data from financial APIs
- **Technical Analysis**: 10+ technical indicators (RSI, MACD, Bollinger Bands, etc.)
- **ML-Powered Recommendations**: AI suggests strategies based on your risk profile
- **Risk Profiling**: Comprehensive risk assessment questionnaire
- **Portfolio Simulation**: Test strategies with virtual money
- **Backtesting Engine**: Evaluate strategies against historical data
- **Performance Analytics**: Sharpe ratio, drawdown, volatility metrics

### Advanced Features
- **Multi-User Support**: Handles 500+ concurrent users
- **Automated Data Ingestion**: UNIX scripts for scheduled data fetching
- **Signal Enhancement**: ML improves signal accuracy by 25%
- **Solana Integration**: Blockchain-based trading capabilities
- **Customizable Strategies**: Adjust parameters for your trading style

## Common Workflows

### Workflow 1: First-time User
1. Complete risk profile assessment
2. Fetch market data for a symbol
3. Get strategy recommendation
4. Run backtest on recommended strategy
5. Start live paper trading

### Workflow 2: Experienced Trader
1. Fetch data for multiple symbols
2. Analyze technical indicators
3. Compare different strategies via backtesting
4. Execute trades in simulation
5. Monitor portfolio performance

### Workflow 3: Research & Analysis
1. Fetch historical data
2. Add custom technical indicators
3. Generate trading signals
4. Analyze performance metrics
5. Export results for further analysis

## Troubleshooting

### Issue: Cannot fetch market data
**Solution**: Check your internet connection. yfinance (the default data provider) doesn't require an API key for basic usage.

### Issue: Dependencies fail to install
**Solution**: Ensure you're using Python 3.8+ and have the latest pip:
```bash
python3 --version
pip install --upgrade pip
```

### Issue: Streamlit app won't start
**Solution**: Make sure virtual environment is activated and port 8501 is available:
```bash
source venv/bin/activate
lsof -i :8501  # Check if port is in use
```

### Issue: Data directory permissions
**Solution**: Ensure proper permissions for data directories:
```bash
chmod -R 755 data/ logs/ models/
```

## Performance Tips

1. **For faster data fetching**: Cache is enabled by default (5-minute timeout)
2. **For better ML predictions**: Increase `TRAINING_DATA_DAYS` in config
3. **For production use**: Set `DEBUG=False` in .env
4. **For multiple users**: Consider setting up Redis for session management

## Next Steps

- Explore the [full documentation](README.md)
- Check out example strategies in the codebase
- Join our community for tips and strategies
- Contribute to the project on GitHub

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check the documentation
- Review common problems in this guide

## Security Notes

⚠️ **Important Security Reminders**:
- Never commit `.env` file to version control
- Keep API keys and private keys secure
- Use strong passwords for production deployments
- Enable 2FA for critical accounts
- Regularly update dependencies

## License

AlgoWealth is licensed under the MIT License. See [LICENSE](LICENSE) file for details.

---

**Happy Trading! 📈**

For questions: Check the main [README.md](README.md) for detailed information.
