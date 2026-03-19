"""
Momentum Strategy
Identifies trending markets based on price action and volume
"""

import asyncio
from typing import List, Dict
from datetime import datetime, timedelta

from utils.polymarket_api import PolymarketAPI


class MomentumStrategy:
    """
    Momentum Strategy: Ride trending markets
    
    Signals:
    - Price moved > 5% in last hour
    - Volume spike > 200% of average
    - Breaking out of consolidation range
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.name = "Momentum"
        self.api = PolymarketAPI()
        
        # Strategy parameters
        self.price_change_threshold = config.get('price_change_threshold', 0.05)
        self.volume_spike_threshold = config.get('volume_spike_threshold', 2.0)
        self.timeframe_hours = config.get('timeframe', '1h')
        self.min_liquidity = config.get('min_liquidity', 5000)
    
    async def scan(self) -> List[Dict]:
        """Scan for momentum opportunities"""
        print(f"[{self.name}] Scanning for momentum setups...")
        
        opportunities = []
        
        try:
            # Fetch markets with price history
            markets = await self.api.get_active_markets(limit=100)
            
            for market in markets:
                # Skip low liquidity markets
                if market.get('liquidity', 0) < self.min_liquidity:
                    continue
                
                # Get price history
                price_history = await self.api.get_price_history(
                    market.get('conditionId'),
                    interval=self.timeframe_hours
                )
                
                if not price_history or len(price_history) < 2:
                    continue
                
                # Calculate price change
                old_price = price_history[0].get('price', 0)
                current_price = price_history[-1].get('price', 0)
                
                if old_price == 0:
                    continue
                
                price_change = (current_price - old_price) / old_price
                
                # Check for momentum signal
                if abs(price_change) >= self.price_change_threshold:
                    # Determine direction
                    direction = 'up' if price_change > 0 else 'down'
                    side = 'buy' if direction == 'up' else 'sell'
                    
                    # Calculate confidence based on magnitude
                    confidence = min(abs(price_change) * 100, 100)
                    
                    opportunity = {
                        'market_id': market.get('conditionId', 'unknown'),
                        'market_name': market.get('question', 'Unknown'),
                        'strategy': self.name,
                        'type': 'momentum',
                        'side': side,
                        'price': current_price,
                        'price_change': price_change,
                        'direction': direction,
                        'confidence': confidence,
                        'edge': confidence * 0.5,  # Simplified edge calc
                        'size': self._calculate_position_size(confidence),
                        'timestamp': datetime.now().isoformat()
                    }
                    
                    opportunities.append(opportunity)
                    
                    print(f"  📈 MOMENTUM: {market.get('question', 'Unknown')[:50]}...")
                    print(f"     Direction: {direction.upper()} | Change: {price_change*100:.2f}%")
        
        except Exception as e:
            print(f"[{self.name}] Error scanning: {e}")
        
        print(f"[{self.name}] Found {len(opportunities)} opportunities")
        return opportunities
    
    def _calculate_position_size(self, confidence: float) -> int:
        """Calculate position size based on confidence"""
        base_size = 5
        multiplier = confidence / 20  # Scale with confidence
        return int(base_size * max(multiplier, 0.5))
