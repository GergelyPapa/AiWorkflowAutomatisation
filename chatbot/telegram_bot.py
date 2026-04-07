"""
Telegram Bot Integration for AI Chatbot
Allows chatbot deployment via Telegram
"""

import os
import asyncio
import logging
from dotenv import load_dotenv
import requests
import json

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHATBOT_API_URL = os.getenv("CHATBOT_API_URL", "http://localhost:8000")
COMPANY_ID = os.getenv("COMPANY_ID", "default")

class TelegramChatbot:
    def __init__(self, token: str):
        self.token = token
        self.api_url = f"https://api.telegram.org/bot{token}"
        self.chatbot_url = CHATBOT_API_URL
    
    async def send_message(self, chat_id: int, text: str):
        """Send message to Telegram user"""
        url = f"{self.api_url}/sendMessage"
        payload = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML"
        }
        
        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Telegram send error: {str(e)}")
            return None
    
    async def handle_message(self, update: dict):
        """Handle incoming Telegram message"""
        try:
            message = update.get("message", {})
            chat_id = message.get("chat", {}).get("id")
            user_id = str(message.get("from", {}).get("id"))
            text = message.get("text", "")
            
            if not all([chat_id, user_id, text]):
                return
            
            # Skip commands
            if text.startswith("/"):
                await self.handle_command(chat_id, text)
                return
            
            # Send typing indicator
            await self.send_typing(chat_id)
            
            # Call chatbot API
            response = requests.post(
                f"{self.chatbot_url}/chat",
                json={
                    "user_id": f"telegram_{user_id}",
                    "platform": "telegram",
                    "message": text,
                    "company_id": COMPANY_ID
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                bot_response = data.get("response", "")
                is_escalated = data.get("is_human_needed", False)
                
                # Add escalation note if needed
                if is_escalated:
                    bot_response += "\n\n⚠️ <i>Ezt az ügyet egy munkatársnak továbbítjuk az egyéb segítséghez.</i>"
                
                await self.send_message(chat_id, bot_response)
            else:
                await self.send_message(chat_id, "❌ Hiba történt. Kérjük, próbáljon később!")
        
        except Exception as e:
            logger.error(f"Message handling error: {str(e)}")
            await self.send_message(chat_id, f"❌ Valami hiba történt: {str(e)}")
    
    async def send_typing(self, chat_id: int):
        """Send typing indicator"""
        url = f"{self.api_url}/sendChatAction"
        payload = {"chat_id": chat_id, "action": "typing"}
        
        try:
            requests.post(url, json=payload, timeout=5)
        except:
            pass
    
    async def handle_command(self, chat_id: int, command: str):
        """Handle bot commands"""
        if command == "/start":
            await self.send_message(
                chat_id,
                "👋 <b>Üdvözlöm!</b>\n\n"
                "Én az AI ügyfélszolgálati robotod vagyok. "
                "Bármilyen kérdésed van? Szívesen segítek!\n\n"
                "/help - Parancsok\n"
                "/contact - Kapcsolat az ügyfélszolgálattal"
            )
        elif command == "/help":
            await self.send_message(
                chat_id,
                "<b>Elérhető parancsok:</b>\n"
                "/start - Kezdés\n"
                "/help - Ez az üzenet\n"
                "/contact - Emberhez csatlakozás\n"
                "/status - Rendelés státusza"
            )
        elif command == "/contact":
            await self.send_message(
                chat_id,
                "📞 <b>Ügyfélszolgálat</b>\n\n"
                "Email: support@company.hu\n"
                "Telefon: +36 1 234 5678\n"
                "Munkaidő: H-P 9:00-18:00\n\n"
                "Vagy írj egy üzenetet, majd egy munkatárs felveszi Önnel a kapcsolatot!"
            )
        else:
            await self.send_message(chat_id, "❓ Ismeretlen parancs. Írj /help-et a parancsokért.")

async def webhook_handler(request):
    """Handle Telegram webhook"""
    try:
        update = await request.json()
        bot = TelegramChatbot(TELEGRAM_TOKEN)
        
        if "message" in update:
            await bot.handle_message(update)
        
        return {"status": "ok"}
    
    except Exception as e:
        logger.error(f"Webhook error: {str(e)}")
        return {"status": "error", "message": str(e)}

# For local testing with polling
async def run_polling():
    """Run bot with polling (for local testing)"""
    bot = TelegramChatbot(TELEGRAM_TOKEN)
    offset = 0
    
    logger.info("🤖 Telegram bot started (polling mode)")
    
    while True:
        try:
            url = f"{bot.api_url}/getUpdates"
            response = requests.post(
                url,
                json={"offset": offset, "timeout": 30}
            )
            
            if response.status_code == 200:
                updates = response.json().get("result", [])
                
                for update in updates:
                    offset = update.get("update_id", offset) + 1
                    await bot.handle_message(update)
            
            await asyncio.sleep(0.1)
        
        except Exception as e:
            logger.error(f"Polling error: {str(e)}")
            await asyncio.sleep(5)

if __name__ == "__main__":
    asyncio.run(run_polling())
