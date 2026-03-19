"""
Market Maker Strategy
Provides liquidity by placing bids and asks around midpoint
"""

import asyncio
from typing import List, Dict
from datetime import datetime

from utils.polymarket_api import PolymarketAPI


class MarketMakerStrategy:
    """
    Market Maker Strategy: Earn fees by providing liquidity
    
    Places:
    - Bid slightly below midpoint
    - Ask slightly above midpoint
    - Captures the spread
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.name = "MarketMaker"
        self.api = PolymarketAPI()
        
        # Strategy parameters
        self.spread_pct = config.get('spread_pct', 0.01)  # 1% spread
        self.min_spread = config.get('min_spread', 0.005)  # 0.5% min
        self.max_positions = config.get('max_positions', 10)
        self.position_size = config.get('position_size', 5)
    
    async def scan(self) -> List[Dict]:
        """Scan for market making opportunities"""
        print(f"[{self.name}] Scanning for MM opportunities...")
        
        opportunities = []
        
        try:
            # Get markets with tight spreads
            markets = await self.api.get_active_markets(limit=50)
            
            for market in markets:
                # Get order book
                book = await self.api.get_order_book(market.get('conditionId'))
                
                if not book:
                    continue
                
                # Calculate spread
                best_bid = book.get('bids', [{}])[0].get('price', 0)
                best_ask = book.get('asks', [{}])[0].get('price', 0)
                
                if best_bid == 0 or best_ask == 0:
                    continue
                
                spread = best_ask - best_bid
                spread_pct = spread / best_bid if best_bid > 0 else 0
                
                # Only trade if spread is attractive
                if spread_pct >= self.min_spread:
                    midpoint = (best_bid + best_ask) / 2
                    
                    opportunity = {
                        'market_id': market.get('conditionId', 'unknown'),
                        'market_name': market.get('question', 'Unknown'),
                        'strategy': self.name,
                        'type': 'market_maker',
                        'side': 'both',  # Place bid and ask
                        'midpoint': midpoint,
                        'bid_price': midpoint - (spread / 4),
                        'ask_price': midpoint + (spread / 4),
                        'spread': spread,
                        'spread_pct': spread_pct * 100,
                        'edge': spread_pct * 100,
                        'size': self.position_size,
                        'timestamp': datetime.now().isoformat()
                    }
                    
                    opportunities.append(opportunity)
                    
                    print(f"  💵 MM: {market.get('question', 'Unknown')[:40]}...")
                    print(f"     Spread: {spread_pct*100:.2f}% | Mid: ${midpoint:.4f}")
        
        except Exception as e:
            print(f"[{self.name}] Error scanning: {e}")
        
        print(f"[{self.name}] Found {len(opportunities)} opportunities")
        return opportunities
