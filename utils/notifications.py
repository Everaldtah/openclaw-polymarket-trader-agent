"""
Notification Manager
Sends alerts via Discord, Telegram, etc.
"""

import asyncio
from typing import Dict
import aiohttp


class NotificationManager:
    """Handles all notifications"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.discord_enabled = False
        self.telegram_enabled = False
        
        # Discord setup
        discord_config = config.get('notifications', {}).get('discord', {})
        if discord_config.get('enabled', False):
            self.discord_webhook = discord_config.get('webhook_url')
            self.discord_enabled = bool(self.discord_webhook)
        
        # Telegram setup
        telegram_config = config.get('notifications', {}).get('telegram', {})
        if telegram_config.get('enabled', False):
            self.telegram_token = telegram_config.get('bot_token')
            self.telegram_chat_id = telegram_config.get('chat_id')
            self.telegram_enabled = bool(self.telegram_token and self.telegram_chat_id)
    
    async def send_notification(self, message: str, level: str = "info"):
        """Send notification to all enabled channels"""
        
        # Add emoji based on level
        emoji_map = {
            "info": "ℹ️",
            "success": "✅",
            "warning": "⚠️",
            "error": "❌"
        }
        emoji = emoji_map.get(level, "ℹ️")
        formatted_message = f"{emoji} {message}"
        
        # Send to Discord
        if self.discord_enabled:
            await self._send_discord(formatted_message)
        
        # Send to Telegram
        if self.telegram_enabled:
            await self._send_telegram(formatted_message)
        
        # Always print to console
        print(f"[NOTIFY] {formatted_message}")
    
    async def _send_discord(self, message: str):
        """Send message to Discord webhook"""
        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    'content': message,
                    'username': 'Polymarket Bot'
                }
                
                async with session.post(
                    self.discord_webhook,
                    json=payload
                ) as response:
                    if response.status != 204:
                        print(f"[DISCORD] Failed to send: {response.status}")
        
        except Exception as e:
            print(f"[DISCORD] Error: {e}")
    
    async def _send_telegram(self, message: str):
        """Send message to Telegram"""
        try:
            async with aiohttp.ClientSession() as session:
                url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
                payload = {
                    'chat_id': self.telegram_chat_id,
                    'text': message,
                    'parse_mode': 'HTML'
                }
                
                async with session.post(url, json=payload) as response:
                    if response.status != 200:
                        print(f"[TELEGRAM] Failed to send: {response.status}")
        
        except Exception as e:
            print(f"[TELEGRAM] Error: {e}")
