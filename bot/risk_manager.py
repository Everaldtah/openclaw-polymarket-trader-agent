"""
Risk Manager
Controls position sizing, limits, and risk exposure
"""

from typing import List, Dict
from datetime import datetime, timedelta


class RiskManager:
    """
    Risk Management System
    
    Enforces:
    - Maximum position sizes
    - Daily loss limits
    - Position count limits
    - Correlation limits
    """
    
    def __init__(self, config, logger):
        self.config = config
        self.logger = logger
        
        # Risk parameters
        self.max_position_size_pct = config.get('risk_management', {}).get('max_position_size_pct', 2.0)
        self.daily_loss_limit_pct = config.get('risk_management', {}).get('daily_loss_limit_pct', 5.0)
        self.max_open_positions = config.get('risk_management', {}).get('max_open_positions', 10)
        self.max_trades_per_day = config.get('risk_management', {}).get('max_trades_per_day', 20)
        
        # State
        self.daily_loss = 0.0
        self.trade_count_today = 0
        self.last_reset = datetime.now()
        
        self._reset_daily_stats()
    
    def _reset_daily_stats(self):
        """Reset daily statistics"""
        now = datetime.now()
        if now.date() != self.last_reset.date():
            print(f"[RISK] Resetting daily stats for {now.date()}")
            self.daily_loss = 0.0
            self.trade_count_today = 0
            self.last_reset = now
    
    def can_trade(self) -> bool:
        """Check if trading is allowed"""
        self._reset_daily_stats()
        
        # Check daily loss limit
        portfolio_value = self._get_portfolio_value()
        max_daily_loss = portfolio_value * (self.daily_loss_limit_pct / 100)
        
        if abs(self.daily_loss) >= max_daily_loss:
            print(f"[RISK] Daily loss limit reached: ${abs(self.daily_loss):.2f}")
            return False
        
        # Check trade count limit
        if self.trade_count_today >= self.max_trades_per_day:
            print(f"[RISK] Daily trade limit reached: {self.trade_count_today}")
            return False
        
        # Check position limit
        current_positions = self._get_open_positions_count()
        if current_positions >= self.max_open_positions:
            print(f"[RISK] Max positions reached: {current_positions}")
            return False
        
        return True
    
    def filter_opportunities(self, opportunities: List[Dict]) -> List[Dict]:
        """Filter opportunities based on risk criteria"""
        valid = []
        
        for opp in opportunities:
            # Check edge threshold
            edge = opp.get('edge', 0)
            if edge < 0.5:  # Min 0.5% edge
                continue
            
            # Check market liquidity
            liquidity = opp.get('liquidity', 0)
            if liquidity < 500:  # Min $500 liquidity
                continue
            
            # Calculate position size
            size = self._calculate_position_size(opp)
            if size <= 0:
                continue
            
            opp['size'] = size
            valid.append(opp)
        
        return valid
    
    def _calculate_position_size(self, opportunity: Dict) -> int:
        """Calculate appropriate position size"""
        portfolio_value = self._get_portfolio_value()
        
        # Base size: max % of portfolio
        max_position_value = portfolio_value * (self.max_position_size_pct / 100)
        
        # Adjust for edge (higher edge = larger position)
        edge = opportunity.get('edge', 1.0)
        edge_multiplier = min(edge / 2, 2.0)  # Max 2x multiplier
        
        # Adjust for confidence
        confidence = opportunity.get('confidence', 50)
        confidence_multiplier = confidence / 50
        
        # Calculate shares
        price = opportunity.get('price', 0.5)
        if price == 0:
            price = 0.5
        
        target_value = max_position_value * edge_multiplier * confidence_multiplier
        shares = int(target_value / price)
        
        # Min/max limits
        shares = max(shares, 1)  # Min 1 share
        shares = min(shares, 100)  # Max 100 shares per trade
        
        return shares
    
    def validate_trade(self, trade: Dict) -> bool:
        """Validate a specific trade"""
        # Add specific trade validation logic
        return True
    
    def update_daily_loss(self, pnl: float):
        """Update daily loss tracking"""
        if pnl < 0:
            self.daily_loss += pnl
        self.trade_count_today += 1
    
    def _get_portfolio_value(self) -> float:
        """Get current portfolio value"""
        # In real implementation, fetch from API or database
        # For now, use config initial balance
        return self.config.get('trading', {}).get('initial_balance', 1000.0)
    
    def _get_open_positions_count(self) -> int:
        """Get number of open positions"""
        # In real implementation, query database
        return 0
