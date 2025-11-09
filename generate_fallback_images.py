"""
Generate fallback ASL images for numbers and phrases
"""
from PIL import Image, ImageDraw, ImageFont
import os

def create_sign_image(text, description, filename):
    """Create a clean, informative ASL sign image"""
    img = Image.new('RGB', (400, 400), color='#1e1e1e')
    draw = ImageDraw.Draw(img)
    
    # Draw border
    draw.rounded_rectangle([15, 15, 385, 385], radius=15, outline='#4a9eff', width=3)
    
    # Load fonts
    try:
        font_large = ImageFont.truetype("arial.ttf", 100)
        font_med = ImageFont.truetype("arial.ttf", 36)
        font_small = ImageFont.truetype("arial.ttf", 18)
    except:
        font_large = ImageFont.load_default()
        font_med = ImageFont.load_default()
        font_small = ImageFont.load_default()
    
    # Draw main text (sign)
    draw.text((200, 120), text, fill='white', anchor="mm", font=font_large)
    
    # Draw "ASL SIGN" label
    draw.text((200, 210), "ASL SIGN", fill='#4a9eff', anchor="mm", font=font_small)
    
    # Draw description
    # Wrap description if too long
    words = description.split()
    lines = []
    current_line = []
    for word in words:
        current_line.append(word)
        test_line = ' '.join(current_line)
        bbox = draw.textbbox((0, 0), test_line, font=font_med)
        if bbox[2] - bbox[0] > 360:
            current_line.pop()
            if current_line:
                lines.append(' '.join(current_line))
            current_line = [word]
    if current_line:
        lines.append(' '.join(current_line))
    
    # Draw description lines
    y_pos = 260
    for line in lines[:2]:  # Max 2 lines
        draw.text((200, y_pos), line, fill='#cccccc', anchor="mm", font=font_med)
        y_pos += 45
    
    # Save image
    img.save(filename, "PNG")
    print(f"Created: {filename}")

# Generate numbers
numbers_data = {
    "0": "Zero",
    "1": "One",
    "2": "Two", 
    "3": "Three",
    "4": "Four",
    "5": "Five",
    "6": "Six",
    "7": "Seven",
    "8": "Eight",
    "9": "Nine",
    "10": "Ten"
}

os.makedirs("assets/asl_numbers", exist_ok=True)
for num, desc in numbers_data.items():
    create_sign_image(num, desc, f"assets/asl_numbers/{num}.png")

# Generate common phrases
phrases_data = {
    "Hello": "Greeting",
    "Thank you": "Gratitude",
    "Please": "Polite Request",
    "Sorry": "Apology",
    "Yes": "Affirmative",
    "No": "Negative",
    "Love": "Affection",
    "Help": "Assistance"
}

os.makedirs("assets/asl_common_phrases", exist_ok=True)
for phrase, desc in phrases_data.items():
    create_sign_image(phrase, desc, f"assets/asl_common_phrases/{phrase}.png")

print("\n✓ Generated all fallback images!")
