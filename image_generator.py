import os
import logging
from PIL import Image, ImageDraw, ImageFont
import textwrap
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_font_path(font_name, fallback_font=None):
    """Get font path with fallback options"""
    font_paths = [
        f"fonts/{font_name}",
        f"/app/fonts/{font_name}",
        f"./{font_name}",
        f"./fonts/{font_name}"
    ]
    
    for path in font_paths:
        if os.path.exists(path):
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

        # Create image with light background matching reference
        bg_color = '#F5F5F5'  # Very light gray background like in reference
        text_color = '#2C3E50'  # Dark text
        circle_color = '#2C3E50'  # Dark circle

        image = Image.new('RGB', (width, height), bg_color)
        draw = ImageDraw.Draw(image)

        # Load fonts
        try:
            # Arabic font - ScheherazadeNew-SemiBold
            arabic_font_path = get_font_path('ScheherazadeNew-SemiBold.ttf')
            if arabic_font_path:
                arabic_font = ImageFont.truetype(arabic_font_path, 72)  # Larger Arabic font
            else:
                arabic_font = ImageFont.load_default()

            # English font - George-SemiBold
            english_font_path = get_font_path('George-SemiBold.ttf')
            if english_font_path:
                english_font = ImageFont.truetype(english_font_path, 36)  # English font
            else:
                english_font = ImageFont.load_default()

        except Exception as e:
            logger.warning(f"Font loading error: {e}")
            arabic_font = english_font = ImageFont.load_default()

        # Center everything on the canvas
        center_x = width // 2
        center_y = height // 2

        # Draw decorative circle with verse number (top left of content)
        circle_radius = 40
        circle_x = center_x - 200  # Position to left of center
        circle_y = center_y - 100   # Position above center
        
        # Draw circle outline
        draw.ellipse([
            circle_x - circle_radius, 
            circle_y - circle_radius,
            circle_x + circle_radius, 
            circle_y + circle_radius
        ], outline=circle_color, width=3, fill=None)

        # Draw decorative pattern inside circle (matching reference)
        # Small inner decorative elements
        inner_radius = 25
        for angle in [0, 45, 90, 135, 180, 225, 270, 315]:
            import math
            angle_rad = math.radians(angle)
            x = circle_x + int(inner_radius * 0.7 * math.cos(angle_rad))
            y = circle_y + int(inner_radius * 0.7 * math.sin(angle_rad))
            draw.ellipse([x-2, y-2, x+2, y+2], fill=circle_color)

        # Draw verse number in circle
        verse_number = str(ayah_data['ayah'])
        number_bbox = draw.textbbox((0, 0), verse_number, font=english_font)
        number_width = number_bbox[2] - number_bbox[0]
        number_height = number_bbox[3] - number_bbox[1]
        
        draw.text((
            circle_x - number_width//2,
            circle_y - number_height//2
        ), verse_number, fill=circle_color, font=english_font)

        # Arabic text (centered, right-to-left)
        arabic_text = ayah_data['arabic_text']
        
        # Simple approach - center the Arabic text
        arabic_bbox = draw.textbbox((0, 0), arabic_text, font=arabic_font)
        arabic_width = arabic_bbox[2] - arabic_bbox[0]
        arabic_height = arabic_bbox[3] - arabic_bbox[1]
        
        arabic_x = center_x - arabic_width // 2
        arabic_y = center_y - 20  # Slightly above center
        
        draw.text((arabic_x, arabic_y), arabic_text, fill=text_color, font=arabic_font)

        # English translation (centered below Arabic)
        english_text = ayah_data['english_text']
        
        # Wrap English text if too long
        if len(english_text) > 60:
            words = english_text.split()
            lines = []
            current_line = []
            for word in words:
                test_line = ' '.join(current_line + [word])
                test_bbox = draw.textbbox((0, 0), test_line, font=english_font)
                if test_bbox[2] - test_bbox[0] > width - 200:  # Leave margins
                    if current_line:
                        lines.append(' '.join(current_line))
                        current_line = [word]
                    else:
                        lines.append(word)
                else:
                    current_line.append(word)
            if current_line:
                lines.append(' '.join(current_line))
            
            # Draw each line centered
            total_height = len(lines) * 45
            start_y = center_y + 60  # Below Arabic text
            
            for i, line in enumerate(lines):
                line_bbox = draw.textbbox((0, 0), line, font=english_font)
                line_width = line_bbox[2] - line_bbox[0]
                line_x = center_x - line_width // 2
                line_y = start_y + i * 45
                draw.text((line_x, line_y), line, fill=text_color, font=english_font)
        else:
            # Single line English text
            english_bbox = draw.textbbox((0, 0), english_text, font=english_font)
            english_width = english_bbox[2] - english_bbox[0]
            
            english_x = center_x - english_width // 2
            english_y = center_y + 60  # Below Arabic text
            
            draw.text((english_x, english_y), english_text, fill=text_color, font=english_font)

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
