"""
Trading Engine - Core Logic
Orchestrates market scanning, strategy evaluation, and trade execution
"""

import asyncio
from datetime import datetime
from typing import List, Dict, Optional
import random

from strategies.arbitrage import ArbitrageStrategy
from strategies.momentum import MomentumStrategy
from strategies.market_maker import MarketMakerStrategy
from bot.risk_manager import RiskManager
from bot.trade_executor import TradeExecutor


class TradingEngine:
    """Main trading engine that coordinates all components"""
    
    def __init__(self, config, logger, notifier):
        self.config = config
        self.logger = logger
        self.notifier = notifier
        
        # Initialize components
        self.risk_manager = RiskManager(config, logger)
        self.executor = TradeExecutor(config, logger, notifier)
        
        # Initialize strategies
        self.strategies = []
        self._init_strategies()
        
        # State
        self.positions = []
        self.daily_stats = {
            'trades': 0,
            'pnl': 0.0,
            'wins': 0,
            'losses': 0
        }
    
    def _init_strategies(self):
        """Initialize enabled strategies"""
        strategy_config = self.config.get('strategies', {})
        
        if strategy_config.get('arbitrage', {}).get('enabled', True):
            self.strategies.append(ArbitrageStrategy(
                strategy_config.get('arbitrage', {})
            ))
        
        if strategy_config.get('momentum', {}).get('enabled', False):
            self.strategies.append(MomentumStrategy(
                strategy_config.get('momentum', {})
            ))
        
        if strategy_config.get('market_maker', {}).get('enabled', False):
            self.strategies.append(MarketMakerStrategy(
                strategy_config.get('market_maker', {})
            ))
        
        print(f"[ENGINE] Initialized {len(self.strategies)} strategies:")
        for s in self.strategies:
            print(f"  - {s.name}")
    
    async def run_cycle(self):
        """Execute one complete trading cycle"""
        print(f"\n{'='*60}")
        print(f"TRADING CYCLE - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}")
        
        # 1. Check risk limits
        if not self.risk_manager.can_trade():
            print("[CYCLE] Risk limits reached - skipping cycle")
            return
        
        # 2. Scan markets for opportunities
        opportunities = await self._scan_for_opportunities()
        
        if not opportunities:
            print("[CYCLE] No opportunities found")
            return
        
        print(f"[CYCLE] Found {len(opportunities)} opportunities")
        
        # 3. Filter by risk criteria
        valid_opportunities = self.risk_manager.filter_opportunities(opportunities)
        
        if not valid_opportunities:
            print("[CYCLE] No opportunities passed risk filter")
            return
        
        print(f"[CYCLE] {len(valid_opportunities)} passed risk filter")
        
        # 4. Rank by edge/expected return
        ranked = sorted(
            valid_opportunities,
            key=lambda x: x.get('edge', 0),
            reverse=True
        )
        
        # 5. Execute top opportunities
        max_trades = self.config.get('trading', {}).get('max_trades_per_cycle', 3)
        
        for opp in ranked[:max_trades]:
            await self._execute_opportunity(opp)
        
        # 6. Update and log stats
        self._update_stats()
    
    async def _scan_for_opportunities(self) -> List[Dict]:
        """Scan all markets for trading opportunities"""
        all_opportunities = []
        
        for strategy in self.strategies:
            try:
                opportunities = await strategy.scan()
                for opp in opportunities:
                    opp['strategy'] = strategy.name
                all_opportunities.extend(opportunities)
            except Exception as e:
                print(f"[SCAN] Strategy {strategy.name} error: {e}")
        
        return all_opportunities
    
    async def _execute_opportunity(self, opportunity: Dict):
        """Execute a single trading opportunity"""
        market_id = opportunity.get('market_id', 'unknown')
        side = opportunity.get('side', 'buy')
        size = opportunity.get('size', 0)
        price = opportunity.get('price', 0)
        edge = opportunity.get('edge', 0)
        strategy = opportunity.get('strategy', 'unknown')
        
        print(f"\n[EXECUTE] {strategy} opportunity:")
        print(f"  Market: {market_id}")
        print(f"  Side: {side.upper()}")
        print(f"  Size: {size:.2f} shares")
        print(f"  Price: ${price:.4f}")
        print(f"  Edge: {edge:.2f}%")
        
        # Confirm with user for large trades (live mode only)
        mode = self.config.get('trading', {}).get('mode', 'paper')
        if mode == 'live' and size * price > 100:
            print(f"[CONFIRM] Large trade detected (${size * price:.2f})")
            # In live mode with manual confirmation, we'd pause here
            # For now, skip large trades in live mode without confirmation
            if self.config.get('trading', {}).get('manual_confirmation', True):
                print("[EXECUTE] Skipping - manual confirmation required for large trades")
                return
        
        # Execute trade
        trade_result = await self.executor.execute(
            market_id=market_id,
            side=side,
            size=size,
            price=price,
            opportunity=opportunity
        )
        
        if trade_result:
            print(f"[EXECUTE] Trade executed successfully")
            print(f"  Trade ID: {trade_result.get('trade_id')}")
            print(f"  P&L: ${trade_result.get('pnl', 0):.2f}")
            
            # Update daily stats
            self.daily_stats['trades'] += 1
            self.daily_stats['pnl'] += trade_result.get('pnl', 0)
            
            if trade_result.get('pnl', 0) > 0:
                self.daily_stats['wins'] += 1
            else:
                self.daily_stats['losses'] += 1
        else:
            print(f"[EXECUTE] Trade failed or was rejected")
    
    def _update_stats(self):
        """Update and display trading statistics"""
        total_trades = self.daily_stats['trades']
        if total_trades > 0:
            win_rate = (self.daily_stats['wins'] / total_trades) * 100
        else:
            win_rate = 0
        
        print(f"\n[STATS] Session Performance:")
        print(f"  Total Trades: {total_trades}")
        print(f"  Win Rate: {win_rate:.1f}%")
        print(f"  Total P&L: ${self.daily_stats['pnl']:.2f}")
        print(f"  Avg per Trade: ${self.daily_stats['pnl'] / max(total_trades, 1):.2f}")
    
    async def close_all_positions(self):
        """Close all open positions (emergency exit)"""
        print("[ENGINE] Closing all positions...")
        await self.executor.close_all_positions()
    
    def get_positions(self) -> List[Dict]:
        """Get current positions"""
        return self.executor.get_positions()
