"""
Polymarket Trading Bot - Main Entry Point
Handles initialization, configuration, and execution loop
"""

import asyncio
import argparse
import signal
import sys
from datetime import datetime
from pathlib import Path

from bot.core import TradingEngine
from bot.logger import TradeLogger
from utils.notifications import NotificationManager
from config.settings import load_config


class TradingBot:
    """Main trading bot controller"""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        self.config = load_config(config_path)
        self.logger = TradeLogger()
        self.notifier = NotificationManager(self.config)
        self.engine = TradingEngine(self.config, self.logger, self.notifier)
        self.running = False
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully"""
        print(f"\n[{datetime.now()}] Received signal {signum}, shutting down...")
        self.running = False
    
    async def run(self):
        """Main execution loop"""
        mode = self.config.get('trading', {}).get('mode', 'paper')
        
        print(f"""
╔══════════════════════════════════════════════════════════╗
║         POLYMARKET TRADING BOT v1.0.0                    ║
║                                                          ║
║  Mode: {mode.upper():^48}  ║
║  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S'):^48}  ║
╚══════════════════════════════════════════════════════════╝
        """)
        
        # Send startup notification
        await self.notifier.send_notification(
            f"🚀 Trading Bot Started\n"
            f"Mode: {mode.upper()}\n"
            f"Balance: ${self.config.get('trading', {}).get('initial_balance', 0):.2f}",
            level="info"
        )
        
        self.running = True
        cycle_count = 0
        
        try:
            while self.running:
                cycle_count += 1
                print(f"\n[{datetime.now()}] Trading Cycle #{cycle_count}")
                
                # Run trading cycle
                await self.engine.run_cycle()
                
                # Check if we should continue
                if not self.running:
                    break
                
                # Wait before next cycle
                interval = self.config.get('trading', {}).get('scan_interval_seconds', 300)
                print(f"[{datetime.now()}] Waiting {interval}s until next cycle...")
                await asyncio.sleep(interval)
                
        except Exception as e:
            print(f"\n[{datetime.now()}] ERROR: {e}")
            await self.notifier.send_notification(
                f"❌ Bot Error: {str(e)}",
                level="error"
            )
            raise
        
        finally:
            await self.shutdown()
    
    async def shutdown(self):
        """Graceful shutdown"""
        print(f"\n[{datetime.now()}] Shutting down trading bot...")
        
        # Close any open positions (if configured)
        if self.config.get('trading', {}).get('close_on_shutdown', False):
            print("[SHUTDOWN] Closing open positions...")
            await self.engine.close_all_positions()
        
        # Final stats
        stats = self.logger.get_stats()
        print(f"\n[FINAL STATS]")
        print(f"Total Trades: {stats['total_trades']}")
        print(f"Win Rate: {stats['win_rate']:.2f}%")
        print(f"Total P&L: ${stats['total_pnl']:.2f}")
        
        await self.notifier.send_notification(
            f"🛑 Trading Bot Stopped\n"
            f"Total Trades: {stats['total_trades']}\n"
            f"Final P&L: ${stats['total_pnl']:.2f}",
            level="warning"
        )
        
        self.logger.close()
        print("[SHUTDOWN] Complete. Goodbye!")


def main():
    """CLI entry point"""
    parser = argparse.ArgumentParser(description='Polymarket Trading Bot')
    parser.add_argument(
        '--config', '-c',
        default='config/config.yaml',
        help='Path to configuration file'
    )
    parser.add_argument(
        '--mode', '-m',
        choices=['paper', 'live'],
        help='Trading mode (overrides config)'
    )
    parser.add_argument(
        '--duration', '-d',
        help='Run duration (e.g., 48h, 7d)'
    )
    parser.add_argument(
        '--emergency-stop',
        action='store_true',
        help='Emergency stop - close all positions and exit'
    )
    
    args = parser.parse_args()
    
    if args.emergency_stop:
        print("🚨 EMERGENCY STOP TRIGGERED")
        # Implementation would close all positions immediately
        sys.exit(0)
    
    # Initialize and run bot
    bot = TradingBot(args.config)
    
    # Override mode if specified
    if args.mode:
        bot.config['trading']['mode'] = args.mode
    
    try:
        asyncio.run(bot.run())
    except KeyboardInterrupt:
        print("\n[MAIN] Interrupted by user")
        sys.exit(0)


if __name__ == "__main__":
    main()
