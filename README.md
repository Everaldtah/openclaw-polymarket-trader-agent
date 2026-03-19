# Polymarket Trading Bot Framework

A production-grade autonomous trading system for Polymarket prediction markets.

## 🎯 Overview

This bot scans Polymarket markets 24/7, identifies mathematical edges, and executes trades with comprehensive risk management.

**Current Mode:** PAPER TRADING (default)
**Live Trading:** Enable in config after paper trading validation

## 📁 Project Structure

```
polymarket-trading-bot/
├── bot/
│   ├── __init__.py
│   ├── core.py                 # Main trading engine
│   ├── market_scanner.py       # Market discovery & analysis
│   ├── risk_manager.py         # Position sizing & risk controls
│   ├── trade_executor.py       # Order execution (paper/live)
│   └── logger.py               # Trade logging & analytics
├── strategies/
│   ├── __init__.py
│   ├── arbitrage.py            # YES+NO < 1.00 arbitrage
│   ├── momentum.py             # Trend following
│   ├── market_maker.py         # Liquidity provision
│   └── event_driven.py         # News/sentiment based
├── utils/
│   ├── __init__.py
│   ├── polymarket_api.py       # API wrapper
│   ├── calculations.py         # Edge calculations
│   └── notifications.py        # Discord/Telegram alerts
├── config/
│   ├── config.yaml             # Main configuration
│   └── .env.example            # Environment variables template
├── tests/
│   └── test_strategies.py      # Unit tests
├── data/
│   └── trades.db               # SQLite trade database
├── main.py                     # Entry point
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/polymarket-trading-bot.git
cd polymarket-trading-bot

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp config/.env.example config/.env

# Edit config/.env with your credentials (for live trading)
nano config/.env
```

### 2. Configure

Edit `config/config.yaml`:
```yaml
trading:
  mode: "paper"  # "paper" or "live"
  initial_balance: 1000.00  # For paper trading
  
risk_management:
  max_position_size_pct: 2.0  # Max 2% per trade
  daily_loss_limit_pct: 5.0   # Stop trading after 5% daily loss
  max_open_positions: 10      # Max concurrent positions
  
strategies:
  arbitrage:
    enabled: true
    min_edge_pct: 2.0  # Min 2% edge to trade
  momentum:
    enabled: true
    timeframe: "1h"
```

### 3. Run Paper Trading (Default)

```bash
python main.py --mode paper
```

### 4. Run Live Trading (After Validation)

```bash
# Only after profitable paper trading
python main.py --mode live
```

### 5. Run 24/7 (Production)

```bash
# Using systemd
sudo cp systemd/polymarket-bot.service /etc/systemd/system/
sudo systemctl enable polymarket-bot
sudo systemctl start polymarket-bot

# Or using Docker
docker-compose up -d
```

## 📊 Trading Strategies

### 1. Arbitrage Strategy
Identifies markets where YES + NO < $1.00 (guaranteed profit)

**Logic:**
- Buy YES at price P
- Buy NO at price (1-P)
- If total cost < $1.00, risk-free profit

**Example:**
- YES trading at $0.48
- NO trading at $0.51
- Total: $0.99 → $0.01 profit per share (1% edge)

### 2. Momentum Strategy
Rides trending markets based on volume and price action

**Signals:**
- Volume spike > 200% of average
- Price moving > 5% in 1 hour
- Breakout from consolidation

### 3. Market Making
Provides liquidity to earn fees

**Mechanism:**
- Place bid slightly below midpoint
- Place ask slightly above midpoint
- Capture spread

### 4. Event-Driven
Trades on news and scheduled events

**Sources:**
- Economic calendar
- Earnings reports
- Political events
- Crypto milestones

## ⚠️ Risk Management

### Position Sizing
```python
position_size = min(
    portfolio_value * 0.02,           # Max 2% of portfolio
    market_liquidity * 0.05,          # Max 5% of market liquidity
    confidence_score * base_position   # Scale by confidence
)
```

### Stop Losses
- Hard stop: -10% on any position
- Trailing stop: Lock in profits at +20%
- Time stop: Exit if no movement in 48h

### Daily Limits
- Max daily loss: 5% of portfolio
- Max daily trades: 20
- Cooldown after 3 consecutive losses

## 📈 Performance Tracking

### Metrics Tracked
- Win rate (%)
- Average profit per trade
- Sharpe ratio
- Maximum drawdown
- Profit factor

### Dashboard
Access dashboard at `http://localhost:8080`

Features:
- Real-time P&L
- Open positions
- Trade history
- Strategy performance
- Risk metrics

## 🔧 Configuration

### Environment Variables (config/.env)
```bash
# Polymarket API (only for live trading)
POLYMARKET_API_KEY=your-api-key
POLYMARKET_SECRET=your-secret
POLYMARKET_PASSPHRASE=your-passphrase

# Notifications
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...
TELEGRAM_BOT_TOKEN=your-bot-token
TELEGRAM_CHAT_ID=your-chat-id

# Database
DATABASE_URL=sqlite:///data/trades.db

# Logging
LOG_LEVEL=INFO
```

### Strategy Parameters (config/config.yaml)
See `config/config.yaml` for full configuration options.

## 🧪 Testing

### Unit Tests
```bash
pytest tests/
```

### Paper Trading
```bash
# Run for 48 hours minimum before live trading
python main.py --mode paper --duration 48h
```

### Backtesting
```bash
python backtest.py --strategy arbitrage --start-date 2024-01-01
```

## 🚨 Safety Features

### Default: Paper Trading
- All trades are simulated by default
- No real money at risk during testing

### Live Trading Safeguards
- Must explicitly set `mode: live` in config
- Requires API credentials
- Maximum position limits enforced
- Daily loss circuit breakers
- Manual approval required for trades >$100

### Emergency Stop
```bash
# Kill switch - immediately stop all trading
python main.py --emergency-stop
```

## 📚 Documentation

- [API Reference](docs/api.md)
- [Strategy Guide](docs/strategies.md)
- [Risk Management](docs/risk.md)
- [Deployment Guide](docs/deployment.md)

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Add tests
4. Submit pull request

## 📄 License

MIT License - See LICENSE file

## ⚠️ Disclaimer

**Trading involves significant risk of loss. This software is for educational purposes only. Past performance does not guarantee future results. Never trade with money you cannot afford to lose.**

---

**Built for profitable, responsible automated trading on Polymarket**
