"""
Arbitrage Strategy
Identifies risk-free opportunities where YES + NO < $1.00
"""

import asyncio
from typing import List, Dict
from datetime import datetime

from utils.polymarket_api import PolymarketAPI


class ArbitrageStrategy:
    """
    Arbitrage Strategy: Exploit pricing inefficiencies
    
    Core logic: If YES token at price P and NO token at price (1-P),
    and P + (1-P) < $1.00, then buying both guarantees profit.
    
    Example:
    - YES trading at $0.48
    - NO trading at $0.51
    - Buy both: $0.48 + $0.51 = $0.99
    - Profit: $1.00 - $0.99 = $0.01 per share (1%)
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.name = "Arbitrage"
        self.api = PolymarketAPI()
        
        # Strategy parameters
        self.min_edge_pct = config.get('min_edge_pct', 1.0)  # Min 1% edge
        self.min_liquidity = config.get('min_liquidity', 1000)  # $1000 min
        self.max_positions = config.get('max_positions', 5)
    
    async def scan(self) -> List[Dict]:
        """Scan for arbitrage opportunities"""
        print(f"[{self.name}] Scanning for arbitrage opportunities...")
        
        opportunities = []
        
        try:
            # Fetch active markets
            markets = await self.api.get_active_markets(limit=50)
            
            for market in markets:
                # Check if this market has valid YES/NO tokens
                if not self._is_binary_market(market):
                    continue
                
                # Get token prices
                yes_price = market.get('yes_price', 0)
                no_price = market.get('no_price', 0)
                liquidity = market.get('liquidity', 0)
                
                # Skip if insufficient liquidity
                if liquidity < self.min_liquidity:
                    continue
                
                # Calculate arbitrage
                combined_price = yes_price + no_price
                edge = 1.0 - combined_price  # Profit per dollar invested
                edge_pct = edge * 100
                
                # Check if profitable
                if edge_pct >= self.min_edge_pct:
                    opportunity = self._create_opportunity(
                        market, yes_price, no_price, edge, edge_pct
                    )
                    opportunities.append(opportunity)
                    
                    print(f"  💰 ARBITRAGE FOUND: {market.get('question', 'Unknown')}")
                    print(f"     YES: ${yes_price:.4f} | NO: ${no_price:.4f}")
                    print(f"     Combined: ${combined_price:.4f} | Edge: {edge_pct:.2f}%")
        
        except Exception as e:
            print(f"[{self.name}] Error scanning: {e}")
        
        print(f"[{self.name}] Found {len(opportunities)} opportunities")
        return opportunities
    
    def _is_binary_market(self, market: Dict) -> bool:
        """Check if market is binary (YES/NO only)"""
        outcomes = market.get('outcomes', [])
        return len(outcomes) == 2 and 'Yes' in outcomes and 'No' in outcomes
    
    def _create_opportunity(
        self,
        market: Dict,
        yes_price: float,
        no_price: float,
        edge: float,
        edge_pct: float
    ) -> Dict:
        """Create opportunity dict"""
        market_id = market.get('conditionId', market.get('id', 'unknown'))
        
        # Calculate optimal position size
        # Start with minimum viable size, scale with edge
        base_size = 10  # Base 10 shares
        size_multiplier = min(edge_pct / 2, 5)  # Scale with edge, max 5x
        position_size = int(base_size * size_multiplier)
        
        return {
            'market_id': market_id,
            'market_name': market.get('question', 'Unknown'),
            'strategy': self.name,
            'type': 'arbitrage',
            'side': 'both',  # Buy YES and NO
            'yes_price': yes_price,
            'no_price': no_price,
            'combined_price': yes_price + no_price,
            'edge': edge_pct,
            'size': position_size,
            'expected_profit': position_size * edge,
            'liquidity': market.get('liquidity', 0),
            'volume': market.get('volume', 0),
            'timestamp': datetime.now().isoformat()
        }
