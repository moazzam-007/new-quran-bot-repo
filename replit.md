# Overview

This is a Telegram bot that generates beautiful Quranic verse images. The bot allows users to request specific Quran verses by providing Surah and Ayah numbers, then creates aesthetically pleasing images with both Arabic text and English translations. Users can customize the background color and aspect ratio for different social media formats.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Flask Web Application
The application uses Flask as the web framework with a simple structure:
- **Main app (`app.py`)**: Handles HTTP routes, health checks, and webhook initialization
- **Webhook handler**: Processes incoming Telegram updates via HTTP webhooks
- **Threading model**: Uses background threads to handle bot operations alongside the Flask web server

## Telegram Bot Integration
- **Webhook-based**: Receives updates from Telegram via HTTP webhooks rather than polling
- **Conversation flow**: Implements a multi-step conversation using ConversationHandler for collecting user inputs (verse selection, background color, aspect ratio)
- **Async processing**: Uses asyncio for handling Telegram API calls and external data fetching

## Image Generation System
- **PIL-based rendering**: Uses Python Imaging Library for creating custom images with Arabic and English text
- **Font management**: Handles custom font loading with fallback mechanisms for Arabic typography
- **Text wrapping**: Implements proper text wrapping algorithms for both Arabic (RTL) and English (LTR) text
- **Multiple formats**: Supports different aspect ratios (1:1 for posts, 4:5 for stories) and background colors

## Data Fetching Architecture
- **External API integration**: Fetches Quranic text from Al-Quran Cloud API
- **Dual language support**: Retrieves both Arabic text and English translations in parallel
- **Error handling**: Graceful degradation when translation services are unavailable

## Deployment Architecture
- **Replit-optimized**: Configured for Replit deployment with environment variable management
- **Proxy handling**: Uses Werkzeug ProxyFix for proper header handling behind reverse proxies
- **Health monitoring**: Includes health check endpoints for service monitoring

# External Dependencies

## APIs and Services
- **Al-Quran Cloud API**: Primary source for Quranic verses and translations
  - Arabic text endpoint: `api.alquran.cloud/v1/ayah/{surah}:{ayah}/ar.alafasy`
  - English translation endpoint: `api.alquran.cloud/v1/ayah/{surah}:{ayah}/en.asad`
- **Telegram Bot API**: For receiving and sending messages via webhooks

## Python Libraries
- **Flask**: Web framework for handling HTTP requests and webhook endpoints
- **python-telegram-bot**: Telegram Bot API wrapper for conversation handling
- **Pillow (PIL)**: Image generation and manipulation
- **aiohttp**: Async HTTP client for external API calls
- **Werkzeug**: WSGI utilities and proxy handling

## Environment Configuration
- **TELEGRAM_BOT_TOKEN**: Required for Telegram API authentication
- **WEBHOOK_URL**: Webhook endpoint URL (auto-configured for Replit)
- **SESSION_SECRET**: Flask session security key
- **PORT**: Application port (defaults to 5000)

## Font Resources
- Custom font files for Arabic text rendering (stored in `fonts/` directory)
- Fallback font system for when custom fonts are unavailable