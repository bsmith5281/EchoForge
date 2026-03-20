"""Generate a basic cover image for EchoForge on itch.io"""
from PIL import Image, ImageDraw, ImageFont
import os

# itch.io recommended cover size: 315x250
WIDTH = 315
HEIGHT = 250

# Create image with dark blue background
img = Image.new('RGB', (WIDTH, HEIGHT), color=(25, 35, 65))
draw = ImageDraw.Draw(img)

# Add a gradient-like effect with rectangles
# Top accent bar
draw.rectangle([0, 0, WIDTH, 30], fill=(102, 204, 255))  # Cyan

# Main title
title_text = "EchoForge"
subtitle_text = "Legion Battle\nSimulator"

# Try to use default font, fall back if not available
try:
    title_font = ImageFont.truetype("arial.ttf", 32)
    subtitle_font = ImageFont.truetype("arial.ttf", 14)
except:
    title_font = ImageFont.load_default()
    subtitle_font = ImageFont.load_default()

# Draw title
title_bbox = draw.textbbox((0, 0), title_text, font=title_font)
title_width = title_bbox[2] - title_bbox[0]
title_x = (WIDTH - title_width) // 2
draw.text((title_x, 50), title_text, fill=(102, 204, 255), font=title_font)

# Draw subtitle
subtitle_bbox = draw.textbbox((0, 0), subtitle_text, font=subtitle_font)
subtitle_width = subtitle_bbox[2] - subtitle_bbox[0]
subtitle_x = (WIDTH - subtitle_width) // 2
draw.text((subtitle_x, 120), subtitle_text, fill=(200, 220, 255), font=subtitle_font)

# Add tagline
tagline = "Test Legions • Instant Battles"
tagline_bbox = draw.textbbox((0, 0), tagline, font=subtitle_font)
tagline_width = tagline_bbox[2] - tagline_bbox[0]
tagline_x = (WIDTH - tagline_width) // 2
draw.text((tagline_x, 190), tagline, fill=(153, 204, 255), font=subtitle_font)

# Save cover image
output_path = os.path.join(os.path.dirname(__file__), 'assets', 'cover.png')
os.makedirs(os.path.dirname(output_path), exist_ok=True)
img.save(output_path)

print(f"Cover image saved to: {output_path}")
print(f"Size: {WIDTH}x{HEIGHT} pixels")
print("Ready to upload to itch.io!")
