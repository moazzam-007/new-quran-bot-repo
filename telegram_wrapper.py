import os
import logging
from telegram import Update
from telegram.ext import Application, ContextTypes
from quran_bot import setup_bot_handlers

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Global application instance
application = None

def init_bot(token):
    """Initialize the Telegram bot application"""
    global application
    try:
        application = Application.builder().token(token).build()
        setup_bot_handlers(application)
        logger.info("Bot handlers set up successfully")
        return application.bot
    except Exception as e:
        logger.error(f"Error initializing bot: {e}")
        raise

async def process_update(update_data):
    """Process incoming update from Telegram"""
    global application
    try:
        if application:
            update = Update.de_json(update_data, application.bot)
            await application.process_update(update)
        else:
            logger.error("Application not initialized")
    except Exception as e:
        logger.error(f"Error processing update: {e}")
