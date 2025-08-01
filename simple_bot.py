import os
import json
import asyncio
import logging
import requests
from flask import Blueprint, request, jsonify
from data_fetcher import get_ayah_data
from image_generator import generate_quran_image

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Create blueprint for webhook
simple_bot_bp = Blueprint('simple_bot', __name__)

# Bot configuration
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

# User states for conversation
user_states = {}

# Conversation states
STATE_START = 'start'
STATE_WAITING_AYAH = 'waiting_ayah' 
STATE_WAITING_BG = 'waiting_bg'
STATE_WAITING_RATIO = 'waiting_ratio'

def send_message(chat_id, text, reply_markup=None):
    """Send message to Telegram user"""
    try:
        url = f"{TELEGRAM_API_URL}/sendMessage"
        data = {
            'chat_id': chat_id,
            'text': text,
            'parse_mode': 'HTML'
        }
        if reply_markup:
            data['reply_markup'] = json.dumps(reply_markup)
            
        response = requests.post(url, data=data)
        return response.json()
    except Exception as e:
        logger.error(f"Error sending message: {e}")
        return None

def send_photo(chat_id, photo_path, caption=""):
    """Send photo to Telegram user"""
    try:
        url = f"{TELEGRAM_API_URL}/sendPhoto"
        with open(photo_path, 'rb') as photo:
            files = {'photo': photo}
            data = {
                'chat_id': chat_id,
                'caption': caption
            }
            response = requests.post(url, files=files, data=data)
        return response.json()
    except Exception as e:
        logger.error(f"Error sending photo: {e}")
        return None

def create_keyboard(buttons):
    """Create inline keyboard markup"""
    return {
        'keyboard': buttons,
        'resize_keyboard': True,
        'one_time_keyboard': True
    }

def remove_keyboard():
    """Remove keyboard markup"""
    return {
        'remove_keyboard': True
    }

async def handle_start_command(chat_id, user_data):
    """Handle /start command"""
    user_states[chat_id] = STATE_WAITING_AYAH
    
    message = (
        "🕌 Assalamu Alaikum! Main aapke liye Quran ki Ayah ka beautiful post bana sakta hoon.\n\n"
        "📖 Kripya Surah aur Ayah number dalein (jaise: 1,1)\n"
        "❌ Cancel karne ke liye 'cancel' type karein."
    )
    
    send_message(chat_id, message)

async def handle_ayah_input(chat_id, text):
    """Handle ayah input from user"""
    if text.lower() == 'cancel':
        user_states.pop(chat_id, None)
        send_message(chat_id, 'Operation cancelled. /start karke dobara shuru kar sakte hain.')
        return
    
    # Parse input like "1,1" or "2:5" or "3-10"
    import re
    match = re.match(r'^(\d+)[,:;\-\s]+(\d+)$', text.strip())
    
    if match:
        surah, ayah = map(int, match.groups())
        
        # Validate surah and ayah numbers
        if surah < 1 or surah > 114:
            send_message(chat_id, "❌ Surah number 1 se 114 ke beech hona chahiye. Dobara try karein.")
            return
            
        if ayah < 1:
            send_message(chat_id, "❌ Ayah number 1 se zyada hona chahiye. Dobara try karein.")
            return
        
        # Store user data
        if chat_id not in user_states:
            user_states[chat_id] = {}
        user_states[chat_id] = {
            'state': STATE_WAITING_BG,
            'surah': surah,
            'ayah': ayah
        }
        
        keyboard = create_keyboard([['🤍 White BG', '🖤 Black BG']])
        send_message(
            chat_id, 
            f"✅ Surah {surah}, Ayah {ayah} selected!\n\n🎨 Kripya background choose karein:",
            keyboard
        )
    else:
        send_message(
            chat_id,
            "❌ Format galat hai!\n\n"
            "✅ Sahi format: 'surah,ayah' (jaise: 1,1 ya 2:5 ya 3-10)\n"
            "🔄 Dobara try karein:"
        )

async def handle_background_choice(chat_id, text):
    """Handle background color choice"""
    user_data = user_states.get(chat_id, {})
    
    if 'white' in text.lower():
        user_data['background'] = 'white'
    elif 'black' in text.lower():
        user_data['background'] = 'black'
    else:
        send_message(chat_id, "❌ Invalid choice! Kripya button use karein ya 'White BG' / 'Black BG' type karein.")
        return
    
    user_data['state'] = STATE_WAITING_RATIO
    user_states[chat_id] = user_data
    
    keyboard = create_keyboard([['📱 1:1 (Instagram Post)', '📲 4:5 (Instagram Story)']])
    send_message(
        chat_id,
        f"✅ {user_data.get('background', 'white').title()} background selected!\n\n"
        "📐 Kripya image ka aspect ratio choose karein:",
        keyboard
    )

async def handle_ratio_choice(chat_id, text):
    """Handle aspect ratio choice and generate image"""
    user_data = user_states.get(chat_id, {})
    
    if '1:1' in text:
        user_data['ratio'] = '1:1'
    elif '4:5' in text:
        user_data['ratio'] = '4:5'
    else:
        send_message(chat_id, "❌ Invalid choice! Kripya button use karein ya '1:1' / '4:5' type karein.")
        return
    
    # Generate image
    surah = user_data.get('surah', 1)
    ayah = user_data.get('ayah', 1)
    background = user_data.get('background', 'white')
    ratio = user_data.get('ratio', '1:1')
    
    send_message(
        chat_id,
        "🎨 Post taiyar ho raha hai...\n⏳ Kripya thoda intezar karein...",
        remove_keyboard()
    )
    
    # Fetch ayah data
    ayah_data = await get_ayah_data(surah, ayah)
    
    if ayah_data:
        # Generate image
        image_path = generate_quran_image(ayah_data, background, ratio)
        
        if image_path and os.path.exists(image_path):
            caption = (
                f"🕌 Surah {surah}, Ayah {ayah}\n"
                f"🎨 {background.title()} background, {ratio} ratio\n\n"
                f"✨ /start karke naya post banayiye!"
            )
            
            send_photo(chat_id, image_path, caption)
            
            # Clean up file after sending
            try:
                os.remove(image_path)
            except:
                pass
        else:
            send_message(
                chat_id,
                "❌ Image generate nahi ho payi. Kripya dobara try karein.\n\n"
                "🔄 /start karke naya attempt karein."
            )
    else:
        send_message(
            chat_id,
            "❌ Ayah data fetch nahi ho paya.\n"
            "🔍 Kripya Surah aur Ayah number check karein.\n\n"
            "🔄 /start karke dobara try karein."
        )
    
    # Reset user state
    user_states.pop(chat_id, None)

async def process_telegram_update(update):
    """Process incoming Telegram update"""
    try:
        if 'message' in update:
            message = update['message']
            chat_id = message['chat']['id']
            text = message.get('text', '')
            
            logger.info(f"Received message from {chat_id}: {text}")
            
            if text.startswith('/start'):
                await handle_start_command(chat_id, message)
            else:
                # Handle based on user state
                user_state = user_states.get(chat_id, {})
                current_state = user_state.get('state', STATE_START)
                
                if current_state == STATE_WAITING_AYAH:
                    await handle_ayah_input(chat_id, text)
                elif current_state == STATE_WAITING_BG:
                    await handle_background_choice(chat_id, text)
                elif current_state == STATE_WAITING_RATIO:
                    await handle_ratio_choice(chat_id, text)
                else:
                    # Default to start
                    await handle_start_command(chat_id, message)
                    
    except Exception as e:
        logger.error(f"Error processing update: {e}")

@simple_bot_bp.route(f'/{BOT_TOKEN}', methods=['POST'])
def webhook():
    """Receive webhook from Telegram"""
    try:
        update = request.get_json()
        if update:
            # Process update in async context
            asyncio.run(process_telegram_update(update))
            return jsonify({'status': 'ok'})
        return jsonify({'status': 'no data'}), 400
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@simple_bot_bp.route('/set_webhook')
def set_webhook():
    """Set webhook URL"""
    try:
        webhook_url = f"https://{os.getenv('REPLIT_DOMAINS', 'localhost:5000')}/{BOT_TOKEN}"
        
        url = f"{TELEGRAM_API_URL}/setWebhook"
        data = {'url': webhook_url}
        
        response = requests.post(url, data=data)
        result = response.json()
        
        if result.get('ok'):
            logger.info(f"Webhook set successfully to {webhook_url}")
            return f"Webhook set successfully to {webhook_url}"
        else:
            logger.error(f"Failed to set webhook: {result}")
            return f"Failed to set webhook: {result}", 500
            
    except Exception as e:
        logger.error(f"Error setting webhook: {e}")
        return f"Error: {e}", 500