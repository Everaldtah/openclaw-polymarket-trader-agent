"""
Configuration Settings Loader
"""

import yaml
import os
from pathlib import Path
from dotenv import load_dotenv


def load_config(config_path: str = "config/config.yaml") -> dict:
    """Load configuration from YAML file"""
    
    # Load environment variables
    env_path = Path("config/.env")
    if env_path.exists():
        load_dotenv(env_path)
    
    # Load YAML config
    config_file = Path(config_path)
    if not config_file.exists():
        print(f"[CONFIG] Config file not found: {config_path}")
        print("[CONFIG] Using default configuration")
        return get_default_config()
    
    with open(config_file, 'r') as f:
        config = yaml.safe_load(f)
    
    # Override with environment variables
    config = override_with_env(config)
    
    return config


def get_default_config() -> dict:
    """Get default configuration"""
    return {
        'trading': {
            'mode': 'paper',
            'initial_balance': 1000.00,
            'scan_interval_seconds': 300,
            'max_trades_per_cycle': 3,
            'close_on_shutdown': False,
            'manual_confirmation': True
        },
        'risk_management': {
            'max_position_size_pct': 2.0,
            'daily_loss_limit_pct': 5.0,
            'max_open_positions': 10,
            'max_trades_per_day': 20
        },
        'strategies': {
            'arbitrage': {
                'enabled': True,
                'min_edge_pct': 1.0,
                'min_liquidity': 1000,
                'max_positions': 5
            },
            'momentum': {
                'enabled': False,
                'price_change_threshold': 0.05,
                'volume_spike_threshold': 2.0,
                'timeframe': '1h',
                'min_liquidity': 5000
            },
            'market_maker': {
                'enabled': False,
                'spread_pct': 0.01,
                'min_spread': 0.005,
                'max_positions': 10,
                'position_size': 5
            }
        },
        'notifications': {
            'discord': {
                'enabled': False,
                'webhook_url': ''
            },
            'telegram': {
                'enabled': False,
                'bot_token': '',
                'chat_id': ''
            }
        },
        'database': {
            'url': 'sqlite:///data/trades.db'
        }
    }


def override_with_env(config: dict) -> dict:
    """Override config with environment variables"""
    
    # Trading mode
    if os.getenv('TRADING_MODE'):
        config['trading']['mode'] = os.getenv('TRADING_MODE')
    
    # Polymarket credentials (for live trading)
    if os.getenv('POLYMARKET_API_KEY'):
        config['polymarket'] = {
            'api_key': os.getenv('POLYMARKET_API_KEY'),
            'secret': os.getenv('POLYMARKET_SECRET'),
            'passphrase': os.getenv('POLYMARKET_PASSPHRASE')
        }
    
    # Notifications
    if os.getenv('DISCORD_WEBHOOK_URL'):
        config['notifications']['discord']['enabled'] = True
        config['notifications']['discord']['webhook_url'] = os.getenv('DISCORD_WEBHOOK_URL')
    
    if os.getenv('TELEGRAM_BOT_TOKEN'):
        config['notifications']['telegram']['enabled'] = True
        config['notifications']['telegram']['bot_token'] = os.getenv('TELEGRAM_BOT_TOKEN')
        config['notifications']['telegram']['chat_id'] = os.getenv('TELEGRAM_CHAT_ID', '')
    
    return config
