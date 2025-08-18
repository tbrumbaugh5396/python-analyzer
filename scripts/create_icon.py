#!/usr/bin/env python3
"""
Create macOS Application Icon for Python Complexity Analyzer
Generates a high-resolution icon with a complexity analysis design
"""

from PIL import Image, ImageDraw, ImageFont
import os


def create_icon():
    """Create a modern icon for Python Complexity Analyzer"""

    # Create high-resolution image for icon (1024x1024 for macOS)
    size = 1024
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Background with gradient from dark blue to dark purple
    margin = 80
    bg_rect = [margin, margin, size - margin, size - margin]
    corner_radius = 120
    
    # Main background - dark with subtle gradient effect
    draw.rounded_rectangle(bg_rect, corner_radius, fill=(30, 41, 59, 255))  # Dark slate
    
    # Add subtle border glow
    border_margin = margin - 8
    border_rect = [border_margin, border_margin, size - border_margin, size - border_margin]
    draw.rounded_rectangle(border_rect, corner_radius + 8, outline=(99, 102, 241, 120), width=6)

    # Central analysis display area
    display_w = 700
    display_h = 600
    display_x0 = (size - display_w) // 2
    display_y0 = (size - display_h) // 2
    display_x1 = display_x0 + display_w
    display_y1 = display_y0 + display_h

    # Display background (like a monitor/screen)
    draw.rounded_rectangle([display_x0, display_y0, display_x1, display_y1], 24, 
                          fill=(15, 23, 42, 255), outline=(71, 85, 105, 255), width=4)

    # Screen inner glow
    inner_margin = 20
    draw.rounded_rectangle([display_x0 + inner_margin, display_y0 + inner_margin, 
                           display_x1 - inner_margin, display_y1 - inner_margin], 
                          16, fill=(20, 30, 50, 255))

    # Draw complexity graph/chart
    chart_area_x = display_x0 + 60
    chart_area_y = display_y0 + 100
    chart_area_w = display_w - 120
    chart_area_h = display_h - 200

    # Draw grid lines
    grid_color = (71, 85, 105, 180)
    # Horizontal grid lines
    for i in range(5):
        y = chart_area_y + (chart_area_h * i // 4)
        draw.line([(chart_area_x, y), (chart_area_x + chart_area_w, y)], 
                 fill=grid_color, width=2)
    
    # Vertical grid lines
    for i in range(6):
        x = chart_area_x + (chart_area_w * i // 5)
        draw.line([(x, chart_area_y), (x, chart_area_y + chart_area_h)], 
                 fill=grid_color, width=2)

    # Draw complexity curves representing O(1), O(n), O(n²), O(2^n)
    import math
    
    # O(1) - constant time (flat line)
    o1_color = (34, 197, 94, 255)  # Green
    y_o1 = chart_area_y + chart_area_h - 50
    draw.line([(chart_area_x, y_o1), (chart_area_x + chart_area_w, y_o1)], 
             fill=o1_color, width=6)

    # O(n) - linear time
    on_color = (59, 130, 246, 255)  # Blue
    draw.line([(chart_area_x, chart_area_y + chart_area_h - 50), 
              (chart_area_x + chart_area_w, chart_area_y + 100)], 
             fill=on_color, width=6)

    # O(n²) - quadratic time (curved)
    on2_color = (251, 146, 60, 255)  # Orange
    points = []
    for i in range(50):
        x = chart_area_x + (chart_area_w * i // 49)
        # Quadratic curve
        t = i / 49.0
        y = chart_area_y + chart_area_h - 50 - (chart_area_h - 150) * (t * t)
        points.append((x, int(y)))
    
    for i in range(len(points) - 1):
        draw.line([points[i], points[i + 1]], fill=on2_color, width=6)

    # O(2^n) - exponential time (steep curve)
    o2n_color = (239, 68, 68, 255)  # Red
    points = []
    for i in range(30):  # Fewer points as it gets steep quickly
        x = chart_area_x + (chart_area_w * i // 29)
        t = i / 29.0
        # Exponential curve (clamped)
        exp_val = min(math.pow(2, t * 4), 20)  # Clamp to reasonable values
        y = chart_area_y + chart_area_h - 50 - (chart_area_h - 150) * (exp_val / 20)
        points.append((x, int(y)))
    
    for i in range(len(points) - 1):
        draw.line([points[i], points[i + 1]], fill=o2n_color, width=6)

    # Add complexity notation labels (simplified representation)
    try:
        # Try to load a font, fall back to default if not available
        font_size = 48
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
    except:
        font = ImageFont.load_default()

    # Python logo-inspired element (simplified)
    py_x = display_x0 + 40
    py_y = display_y0 + 40
    py_size = 80
    
    # Python colors - blue and yellow circles
    draw.ellipse([py_x, py_y, py_x + py_size//2, py_y + py_size//2], 
                fill=(53, 114, 165, 255))  # Python blue
    draw.ellipse([py_x + py_size//2 - 10, py_y + py_size//2 - 10, 
                 py_x + py_size, py_y + py_size], 
                fill=(255, 212, 59, 255))  # Python yellow

    # Add "O(n)" notation
    text_x = display_x1 - 120
    text_y = display_y0 + 40
    draw.text((text_x, text_y), "O(n)", fill=(255, 255, 255, 255), font=font)

    # Add small performance indicators
    indicator_size = 12
    indicator_y = display_y1 - 60
    
    # Green indicator (good performance)
    draw.ellipse([display_x0 + 60, indicator_y, 
                 display_x0 + 60 + indicator_size, indicator_y + indicator_size], 
                fill=(34, 197, 94, 255))
    
    # Yellow indicator (moderate performance)
    draw.ellipse([display_x0 + 90, indicator_y, 
                 display_x0 + 90 + indicator_size, indicator_y + indicator_size], 
                fill=(251, 146, 60, 255))
    
    # Red indicator (poor performance)
    draw.ellipse([display_x0 + 120, indicator_y, 
                 display_x0 + 120 + indicator_size, indicator_y + indicator_size], 
                fill=(239, 68, 68, 255))

    return img


def create_icon_set():
    """Create a complete icon set for macOS"""

    base_icon = create_icon()

    # Icon sizes for macOS
    sizes = [16, 32, 64, 128, 256, 512, 1024]

    # Create icons directory
    if not os.path.exists("icons"):
        os.makedirs("icons")

    for size in sizes:
        # Resize image with high quality
        resized = base_icon.resize((size, size), Image.Resampling.LANCZOS)

        # Save as PNG
        filename = f"icons/python_complexity_{size}x{size}.png"
        resized.save(filename, "PNG")
        print(f"Created {filename}")

    # Save the main icon
    base_icon.save("icons/python_complexity.png", "PNG")
    print("Created icons/python_complexity.png")

    # Create ICO file for cross-platform compatibility
    ico_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128),
                 (256, 256)]
    ico_images = []

    for size in ico_sizes:
        resized = base_icon.resize(size, Image.Resampling.LANCZOS)
        ico_images.append(resized)

    # Save as ICO
    ico_images[0].save("icons/python_complexity.ico", format="ICO", sizes=ico_sizes)
    print("Created icons/python_complexity.ico")

    print("\n🎨 Python Complexity Analyzer icon set created successfully!")
    print("📁 Icons saved in /icons/ directory:")
    print("   • PNG files for macOS app bundles")
    print("   • ICO file for cross-platform compatibility")
    print("   • Multiple sizes for different use cases")
    print("\n🎯 Icon features:")
    print("   • Complexity analysis theme with performance graphs")
    print("   • Python-inspired color scheme")
    print("   • O(n) notation representation")
    print("   • Performance indicators (green/yellow/red)")
    print("   • Professional dark theme suitable for developer tools")


if __name__ == "__main__":
    create_icon_set()
