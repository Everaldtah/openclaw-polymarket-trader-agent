"""
Trade Logger
Logs all trading activity to database
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List


class TradeLogger:
    """SQLite-based trade logging"""
    
    def __init__(self, db_path: str = "data/trades.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = None
        self._init_database()
    
    def _init_database(self):
        """Initialize database tables"""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        cursor = self.conn.cursor()
        
        # Trades table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                trade_id TEXT UNIQUE,
                timestamp TEXT,
                market_id TEXT,
                market_name TEXT,
                strategy TEXT,
                side TEXT,
                size REAL,
                price REAL,
                cost REAL,
                mode TEXT,
                status TEXT,
                pnl REAL,
                metadata TEXT
            )
        ''')
        
        # Performance stats table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS daily_stats (
                date TEXT PRIMARY KEY,
                total_trades INTEGER,
                winning_trades INTEGER,
                losing_trades INTEGER,
                total_pnl REAL,
                sharpe_ratio REAL
            )
        ''')
        
        self.conn.commit()
    
    def log_trade(self, trade: Dict):
        """Log a trade to database"""
        cursor = self.conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO trades 
            (trade_id, timestamp, market_id, market_name, strategy, side, size, price, cost, mode, status, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            trade.get('trade_id'),
            trade.get('timestamp', datetime.now().isoformat()),
            trade.get('market_id'),
            trade.get('market_name'),
            trade.get('strategy'),
            trade.get('side'),
            trade.get('size'),
            trade.get('price'),
            trade.get('cost'),
            trade.get('mode'),
            trade.get('status'),
            json.dumps(trade)
        ))
        
        self.conn.commit()
    
    def update_trade_pnl(self, trade_id: str, pnl: float):
        """Update trade P&L"""
        cursor = self.conn.cursor()
        cursor.execute(
            'UPDATE trades SET pnl = ? WHERE trade_id = ?',
            (pnl, trade_id)
        )
        self.conn.commit()
    
    def get_trades(self, limit: int = 100) -> List[Dict]:
        """Get recent trades"""
        cursor = self.conn.cursor()
        cursor.execute(
            'SELECT * FROM trades ORDER BY timestamp DESC LIMIT ?',
            (limit,)
        )
        
        columns = [description[0] for description in cursor.description]
        trades = []
        
        for row in cursor.fetchall():
            trade = dict(zip(columns, row))
            if trade.get('metadata'):
                trade['metadata'] = json.loads(trade['metadata'])
            trades.append(trade)
        
        return trades
    
    def get_stats(self) -> Dict:
        """Get trading statistics"""
        cursor = self.conn.cursor()
        
        # Total trades
        cursor.execute('SELECT COUNT(*) FROM trades')
        total_trades = cursor.fetchone()[0]
        
        # Winning trades
        cursor.execute('SELECT COUNT(*) FROM trades WHERE pnl > 0')
        winning_trades = cursor.fetchone()[0]
        
        # Losing trades
        cursor.execute('SELECT COUNT(*) FROM trades WHERE pnl < 0')
        losing_trades = cursor.fetchone()[0]
        
        # Total P&L
        cursor.execute('SELECT SUM(pnl) FROM trades')
        total_pnl = cursor.fetchone()[0] or 0
        
        # Win rate
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        
        return {
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': win_rate,
            'total_pnl': total_pnl
        }
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
