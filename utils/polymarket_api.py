"""
Polymarket API Wrapper
Handles all API interactions
"""

import asyncio
from typing import Dict, List, Optional
import aiohttp


class PolymarketAPI:
    """Wrapper for Polymarket CLOB API"""
    
    def __init__(self):
        self.base_url = "https://clob.polymarket.com"
        self.gamma_url = "https://gamma-api.polymarket.com"
        self.session = None
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create HTTP session"""
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession()
        return self.session
    
    async def get_active_markets(self, limit: int = 50) -> List[Dict]:
        """Fetch active markets from Gamma API"""
        try:
            session = await self._get_session()
            
            url = f"{self.gamma_url}/markets"
            params = {
                'active': 'true',
                'closed': 'false',
                'limit': limit,
                'sort': 'volumeNum',
                'order': 'desc'
            }
            
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('markets', [])
                else:
                    print(f"[API] Error fetching markets: {response.status}")
                    return []
        
        except Exception as e:
            print(f"[API] Exception fetching markets: {e}")
            return []
    
    async def get_market(self, market_id: str) -> Optional[Dict]:
        """Get specific market details"""
        try:
            session = await self._get_session()
            url = f"{self.gamma_url}/markets/{market_id}"
            
            async with session.get(url) as response:
                if response.status == 200:
                    return await response.json()
                return None
        
        except Exception as e:
            print(f"[API] Exception fetching market: {e}")
            return None
    
    async def get_order_book(self, market_id: str) -> Optional[Dict]:
        """Get order book for a market"""
        try:
            # This would use the CLOB API
            # For now, return mock data
            return {
                'bids': [{'price': 0.48, 'size': 100}],
                'asks': [{'price': 0.52, 'size': 100}]
            }
        except Exception as e:
            print(f"[API] Exception fetching order book: {e}")
            return None
    
    async def get_price_history(
        self,
        market_id: str,
        interval: str = '1h'
    ) -> List[Dict]:
        """Get price history for a market"""
        try:
            session = await self._get_session()
            url = f"{self.base_url}/prices-history"
            params = {
                'market': market_id,
                'interval': interval
            }
            
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('history', [])
                return []
        
        except Exception as e:
            print(f"[API] Exception fetching price history: {e}")
            return []
    
    async def get_token_id(self, market_id: str, side: str) -> Optional[str]:
        """Get token ID for a market side"""
        market = await self.get_market(market_id)
        if not market:
            return None
        
        tokens = market.get('tokens', [])
        for token in tokens:
            outcome = token.get('outcome', '').lower()
            if side.lower() == 'buy' and outcome == 'yes':
                return token.get('token_id')
            elif side.lower() == 'sell' and outcome == 'no':
                return token.get('token_id')
        
        return None
    
    async def place_order(
        self,
        token_id: str,
        side: str,
        size: int,
        price: float
    ) -> Optional[Dict]:
        """Place an order (requires authentication)"""
        # This would integrate with py-clob-client
        # For now, return mock success
        print(f"[API] Place order: {side} {size} @ ${price}")
        return {
            'orderId': 'mock-order-id',
            'status': 'pending'
        }
    
    async def close(self):
        """Close HTTP session"""
        if self.session and not self.session.closed:
            await self.session.close()
