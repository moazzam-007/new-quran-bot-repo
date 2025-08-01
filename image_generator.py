import os
import logging
from PIL import Image, ImageDraw, ImageFont
import textwrap
from datetime import datetime
import arabic_reshaper
from bidi.algorithm import get_display

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_font_path(font_name, fallback_font=None):
    """Get font path with fallback options"""
    font_paths = [
        f"attached_assets/{font_name}",
        f"attached_assets/ScheherazadeNew-SemiBold_1754042678362.ttf" if "ScheherazadeNew" in font_name else f"attached_assets/George-SemiBold_1754042575526.ttf",
        f"fonts/{font_name}",
        f"/app/fonts/{font_name}",
        f"./{font_name}",
        f"./fonts/{font_name}"
    ]
    
    for path in font_paths:
        if os.path.exists(path):
            logger.info(f"Found font at: {path}")
            return path
    
    # Try fallback font
    if fallback_font:
        for path in font_paths:
            fallback_path = path.replace(font_name, fallback_font)
            if os.path.exists(fallback_path):
                return fallback_path
    
    logger.warning(f"Font {font_name} not found, using default")
    return None

def wrap_arabic_text(text, font, max_width):
    """Wrap Arabic text properly"""
    words = text.split()
    lines = []
    current_line = []
    
    for word in words:
        test_line = ' '.join(current_line + [word])
        bbox = font.getbbox(test_line)
        width = bbox[2] - bbox[0]
        
        if width <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(' '.join(current_line))
                current_line = [word]
            else:
                # Word is too long, force it
                lines.append(word)
    
    if current_line:
        lines.append(' '.join(current_line))
    
    return lines

def wrap_english_text(text, width):
    """Wrap English text"""
    return textwrap.wrap(text, width=width)

def shape_arabic_text(text):
    """Properly shape Arabic text for display"""
    try:
        # Reshape Arabic text to properly connect letters
        reshaped_text = arabic_reshaper.reshape(text)
        # Apply bidirectional algorithm for proper RTL display
        display_text = get_display(reshaped_text)
        return display_text
    except Exception as e:
        logger.warning(f"Arabic shaping failed: {e}, using original text")
        return text

def generate_quran_image(ayah_data, background='white', ratio='1:1'):
    """
    Generate a beautiful Quranic verse image matching the reference design
    """
    try:
        # Set dimensions based on ratio
        if ratio == '4:5':
            width, height = 1080, 1350  # Instagram Story
        else:
            width, height = 1080, 1080  # Instagram Post (1:1)

        # Set background and text colors based on user choice
        if background == 'black':
            bg_color = '#1a1a1a'  # Dark background
            text_color = '#ffffff'  # White text
            circle_color = '#ffffff'  # White circle
        else:
            bg_color = '#f8f9fa'  # Light background
            text_color = '#2c3e50'  # Dark text
            circle_color = '#2c3e50'  # Dark circle

        image = Image.new('RGB', (width, height), bg_color)
        draw = ImageDraw.Draw(image)

        # Load fonts with proper sizing
        try:
            # Arabic font - ScheherazadeNew-SemiBold
            arabic_font_path = get_font_path('ScheherazadeNew-SemiBold.ttf')
            if arabic_font_path:
                arabic_font = ImageFont.truetype(arabic_font_path, 60)  # Arabic font
                arabic_font_small = ImageFont.truetype(arabic_font_path, 48)  # Smaller for wrapping
            else:
                arabic_font = arabic_font_small = ImageFont.load_default()

            # English font - George-SemiBold
            english_font_path = get_font_path('George-SemiBold.ttf')
            if english_font_path:
                english_font = ImageFont.truetype(english_font_path, 32)  # English font
                verse_number_font = ImageFont.truetype(english_font_path, 28)  # For verse number
            else:
                english_font = verse_number_font = ImageFont.load_default()

        except Exception as e:
            logger.warning(f"Font loading error: {e}")
            arabic_font = arabic_font_small = english_font = verse_number_font = ImageFont.load_default()

        # Layout positioning
        center_x = width // 2
        center_y = height // 2
        margin = 80

        # Step 1: Draw verse number circle at the top center
        circle_radius = 35
        circle_x = center_x
        circle_y = center_y - 180  # Top of the content area
        
        # Draw circle outline
        draw.ellipse([
            circle_x - circle_radius, 
            circle_y - circle_radius,
            circle_x + circle_radius, 
            circle_y + circle_radius
        ], outline=circle_color, width=2, fill=None)

        # Draw decorative dots inside circle (like reference)
        import math
        dot_positions = [
            (0, -18), (0, 18),  # Top and bottom dots
            (-15, -10), (15, -10),  # Upper left and right
            (-15, 10), (15, 10),  # Lower left and right
            (0, 0)  # Center dot
        ]
        
        for dx, dy in dot_positions:
            dot_x = circle_x + dx
            dot_y = circle_y + dy
            draw.ellipse([dot_x-2, dot_y-2, dot_x+2, dot_y+2], fill=circle_color)

        # Draw verse number at center of circle
        verse_number = str(ayah_data['ayah'])
        number_bbox = draw.textbbox((0, 0), verse_number, font=verse_number_font)
        number_width = number_bbox[2] - number_bbox[0]
        number_height = number_bbox[3] - number_bbox[1]
        
        draw.text((
            circle_x - number_width//2,
            circle_y - number_height//2 - 2  # Slight adjustment for better centering
        ), verse_number, fill=circle_color, font=verse_number_font)

        # Step 2: Handle Arabic text with proper formatting and shaping
        arabic_text = ayah_data['arabic_text']
        
        # Add verse ending symbol (۝) to Arabic text if not present
        verse_ending_symbol = '۝'  # Unicode U+06DD (Arabic End of Ayah)
        if not arabic_text.endswith(verse_ending_symbol):
            arabic_text += ' ' + verse_ending_symbol
        
        # Properly shape Arabic text for connected letters and RTL display
        shaped_arabic = shape_arabic_text(arabic_text)
        
        # Check if Arabic text needs wrapping
        arabic_bbox = draw.textbbox((0, 0), shaped_arabic, font=arabic_font)
        arabic_width = arabic_bbox[2] - arabic_bbox[0]
        max_width = width - (margin * 2)
        
        if arabic_width > max_width:
            # Need to wrap Arabic text
            words = arabic_text.split()  # Use original text for splitting
            lines = []
            current_line = []
            
            for word in words:
                test_line = ' '.join(current_line + [word])
                shaped_test = shape_arabic_text(test_line)
                test_bbox = draw.textbbox((0, 0), shaped_test, font=arabic_font_small)
                test_width = test_bbox[2] - test_bbox[0]
                
                if test_width <= max_width:
                    current_line.append(word)
                else:
                    if current_line:
                        lines.append(' '.join(current_line))
                        current_line = [word]
                    else:
                        lines.append(word)
            
            if current_line:
                lines.append(' '.join(current_line))
            
            # Draw wrapped Arabic lines
            line_height = 65
            total_arabic_height = len(lines) * line_height
            start_y = center_y - 60 - (total_arabic_height // 2)
            
            for i, line in enumerate(lines):
                shaped_line = shape_arabic_text(line)
                line_bbox = draw.textbbox((0, 0), shaped_line, font=arabic_font_small)
                line_width = line_bbox[2] - line_bbox[0]
                line_x = center_x - line_width // 2  # Center each line
                line_y = start_y + i * line_height
                draw.text((line_x, line_y), shaped_line, fill=text_color, font=arabic_font_small)
        else:
            # Single line Arabic text
            arabic_x = center_x - arabic_width // 2
            arabic_y = center_y - 60  # Above center
            draw.text((arabic_x, arabic_y), shaped_arabic, fill=text_color, font=arabic_font)

        # Step 3: Handle English translation
        english_text = ayah_data['english_text']
        
        # Wrap English text to fit nicely
        words = english_text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            test_bbox = draw.textbbox((0, 0), test_line, font=english_font)
            test_width = test_bbox[2] - test_bbox[0]
            
            if test_width <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                    current_line = [word]
                else:
                    lines.append(word)
        
        if current_line:
            lines.append(' '.join(current_line))
        
        # Draw English lines
        line_height = 45
        total_english_height = len(lines) * line_height
        start_y = center_y + 40  # Below Arabic text
        
        for i, line in enumerate(lines):
            line_bbox = draw.textbbox((0, 0), line, font=english_font)
            line_width = line_bbox[2] - line_bbox[0]
            line_x = center_x - line_width // 2  # Center each line
            line_y = start_y + i * line_height
            draw.text((line_x, line_y), line, fill=text_color, font=english_font)

        # Save image
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"quran_verse_{timestamp}.png"
        
        # Create output directory if it doesn't exist
        os.makedirs("generated_images", exist_ok=True)
        filepath = os.path.join("generated_images", filename)
        
        image.save(filepath, "PNG", quality=95)
        logger.info(f"Image saved: {filepath}")
        
        return filepath
        
    except Exception as e:
        logger.error(f"Error generating image: {e}")
        return None

def test_image_generation():
    """Test function for image generation"""
    test_data = {
        'arabic_text': 'إِنَّهُ عَلِيمٌ بِذَاتِ الصُّدُورِ',
        'english_text': 'Indeed, He knows what\'s in every heart.',
        'surah': 67,
        'ayah': 13,
        'surah_name_arabic': 'الملك',
        'surah_name_english': 'Al-Mulk',
        'reference': 'Surah Al-Mulk (67:13)'
    }
    
    return generate_quran_image(test_data, 'white', '1:1')

if __name__ == "__main__":
    # Test the image generation
    test_path = test_image_generation()
    if test_path:
        print(f"Test image generated: {test_path}")
    else:
        print("Failed to generate test image")
