"""
Trade Executor
Handles order execution in paper or live mode
"""

import uuid
from typing import Dict, Optional, List
from datetime import datetime

from utils.polymarket_api import PolymarketAPI


class TradeExecutor:
    """
    Trade Execution Engine
    
    Supports:
    - Paper trading (simulated)
    - Live trading (real orders via API)
    """
    
    def __init__(self, config, logger, notifier):
        self.config = config
        self.logger = logger
        self.notifier = notifier
        self.api = PolymarketAPI()
        
        self.mode = config.get('trading', {}).get('mode', 'paper')
        self.positions = []
        self.paper_balance = config.get('trading', {}).get('initial_balance', 1000.0)
    
    async def execute(
        self,
        market_id: str,
        side: str,
        size: int,
        price: float,
        opportunity: Dict
    ) -> Optional[Dict]:
        """Execute a trade"""
        
        if self.mode == 'paper':
            return await self._execute_paper(market_id, side, size, price, opportunity)
        else:
            return await self._execute_live(market_id, side, size, price, opportunity)
    
    async def _execute_paper(
        self,
        market_id: str,
        side: str,
        size: int,
        price: float,
        opportunity: Dict
    ) -> Dict:
        """Execute paper trade (simulation)"""
        
        trade_cost = size * price
        
        # Check if we have enough balance
        if trade_cost > self.paper_balance:
            print(f"[PAPER] Insufficient balance: ${self.paper_balance:.2f} needed ${trade_cost:.2f}")
            return None
        
        # Generate paper trade
        trade_id = str(uuid.uuid4())[:8]
        
        trade = {
            'trade_id': trade_id,
            'market_id': market_id,
            'market_name': opportunity.get('market_name', 'Unknown'),
            'side': side,
            'size': size,
            'price': price,
            'cost': trade_cost,
            'mode': 'paper',
            'status': 'filled',
            'timestamp': datetime.now().isoformat(),
            'strategy': opportunity.get('strategy', 'unknown'),
            'expected_edge': opportunity.get('edge', 0)
        }
        
        # Update paper balance
        self.paper_balance -= trade_cost
        
        # Log trade
        self.logger.log_trade(trade)
        
        # Notify
        await self.notifier.send_notification(
            f"📊 Paper Trade Executed\n"
            f"Market: {trade['market_name'][:30]}...\n"
            f"Side: {side.upper()} | Size: {size}\n"
            f"Price: ${price:.4f} | Cost: ${trade_cost:.2f}\n"
            f"Balance: ${self.paper_balance:.2f}",
            level="info"
        )
        
        return trade
    
    async def _execute_live(
        self,
        market_id: str,
        side: str,
        size: int,
        price: float,
        opportunity: Dict
    ) -> Optional[Dict]:
        """Execute live trade via API"""
        
        print(f"[LIVE] Executing live trade...")
        
        try:
            # Get token ID for this market
            token_id = await self.api.get_token_id(market_id, side)
            
            if not token_id:
                print(f"[LIVE] Could not get token ID for {market_id}")
                return None
            
            # Create order via API
            order_result = await self.api.place_order(
                token_id=token_id,
                side=side,
                size=size,
                price=price
            )
            
            if order_result:
                trade = {
                    'trade_id': order_result.get('orderId', str(uuid.uuid4())[:8]),
                    'market_id': market_id,
                    'market_name': opportunity.get('market_name', 'Unknown'),
                    'side': side,
                    'size': size,
                    'price': price,
                    'cost': size * price,
                    'mode': 'live',
                    'status': 'pending',
                    'timestamp': datetime.now().isoformat(),
                    'api_response': order_result
                }
                
                self.logger.log_trade(trade)
                
                await self.notifier.send_notification(
                    f"🔴 LIVE TRADE EXECUTED\n"
                    f"Market: {trade['market_name'][:30]}...\n"
                    f"Side: {side.upper()} | Size: {size}\n"
                    f"Price: ${price:.4f}",
                    level="warning"
                )
                
                return trade
            
        except Exception as e:
            print(f"[LIVE] Trade execution failed: {e}")
            await self.notifier.send_notification(
                f"❌ Live Trade Failed: {str(e)}",
                level="error"
            )
        
        return None
    
    async def close_all_positions(self):
        """Close all open positions"""
        print("[EXECUTOR] Closing all positions...")
        
        for position in self.positions:
            print(f"  Closing: {position.get('market_id')}")
            # Implementation would close position
        
        self.positions = []
    
    def get_positions(self) -> List[Dict]:
        """Get current positions"""
        return self.positions
    
    def get_paper_balance(self) -> float:
        """Get paper trading balance"""
        return self.paper_balance
