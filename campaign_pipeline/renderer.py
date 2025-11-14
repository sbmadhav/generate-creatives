"""
Image composition and rendering using Pillow.
"""

from typing import Optional

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from campaign_pipeline.layout import get_canvas_size
from campaign_pipeline.models import Brand


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    """Convert hex color to RGB tuple."""
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))


def average_color(
    image: Image.Image,
    region: str = "top",
    ratio: float = 0.2,
) -> tuple[int, int, int]:
    """Compute the average RGB color for a region of the image."""
    ratio = max(0.01, min(1.0, ratio))
    img_rgb = image.convert("RGB")
    width, height = img_rgb.size
    region_height = max(1, int(height * ratio))

    if region == "bottom":
        box = (0, height - region_height, width, height)
    else:
        box = (0, 0, width, region_height)

    region_img = img_rgb.crop(box)
    data = np.array(region_img)
    mean = data.reshape(-1, 3).mean(axis=0)
    return tuple(int(c) for c in mean)


def blend_colors(
    base: tuple[int, int, int],
    accent: tuple[int, int, int],
    weight: float = 0.5,
) -> tuple[int, int, int]:
    """Blend two RGB colors together."""
    weight = max(0.0, min(1.0, weight))
    return tuple(
        int(round(base[i] * (1 - weight) + accent[i] * weight)) for i in range(3)
    )


def create_gradient_background(
    width: int,
    height: int,
    primary_color: str,
    secondary_color: Optional[str] = None,
) -> Image.Image:
    """
    Create a gradient background using brand colors.

    Args:
        width: Canvas width
        height: Canvas height
        primary_color: Primary brand color (hex)
        secondary_color: Secondary brand color (hex, optional)

    Returns:
        PIL Image with gradient background
    """
    if secondary_color:
        # Create gradient from primary to secondary
        img = Image.new("RGB", (width, height))
        draw = ImageDraw.Draw(img)

        primary_rgb = hex_to_rgb(primary_color)
        secondary_rgb = hex_to_rgb(secondary_color)

        for y in range(height):
            ratio = y / height
            r = int(primary_rgb[0] * (1 - ratio) + secondary_rgb[0] * ratio)
            g = int(primary_rgb[1] * (1 - ratio) + secondary_rgb[1] * ratio)
            b = int(primary_rgb[2] * (1 - ratio) + secondary_rgb[2] * ratio)
            draw.line([(0, y), (width, y)], fill=(r, g, b))
    else:
        # Solid primary color
        img = Image.new("RGB", (width, height), hex_to_rgb(primary_color))

    return img


def remove_white_background(image: Image.Image, threshold: int = 240) -> Image.Image:
    """
    Remove white or near-white background from an image.

    Args:
        image: Source image
        threshold: RGB value threshold for white (default 240, values above are considered white)

    Returns:
        Image with white background removed (converted to RGBA with transparent background)
    """
    # Convert to RGBA if not already
    if image.mode != "RGBA":
        image = image.convert("RGBA")

    # Get pixel data
    data = np.array(image)

    # Find white/near-white pixels (all RGB channels above threshold)
    # Only check RGB channels, not alpha
    white_mask = np.all(data[:, :, :3] >= threshold, axis=2)

    # Set alpha channel to 0 for white pixels
    data[white_mask, 3] = 0

    # Create new image from modified data
    result = Image.fromarray(data, mode="RGBA")

    return result


def autocrop_image(image: Image.Image) -> Image.Image:
    """
    Automatically crop an image to remove transparent or uniform borders.

    Args:
        image: Source image (preferably RGBA with transparency)

    Returns:
        Cropped image
    """
    # Convert to RGBA to handle transparency
    if image.mode != "RGBA":
        image = image.convert("RGBA")

    # Get bounding box of non-transparent pixels
    bbox = image.getbbox()

    if bbox:
        # Crop to bounding box
        return image.crop(bbox)

    # If no non-transparent pixels, return original
    return image


def fit_image_to_bounds(
    image: Image.Image,
    target_width: int,
    target_height: int,
    mode: str = "contain",
) -> Image.Image:
    """
    Fit an image to target bounds, preserving transparency.

    Args:
        image: Source image (will not be mutated)
        target_width: Target width
        target_height: Target height
        mode: "cover" (crop to fill) or "contain" (fit within, default)

    Returns:
        Resized image (RGBA if input has transparency)
    """
    # Copy the image to avoid mutating the original
    image = image.copy()

    # Preserve transparency
    if mode == "cover":
        # Scale to fill bounds, then crop
        img_ratio = image.width / image.height
        target_ratio = target_width / target_height

        if img_ratio > target_ratio:
            # Image is wider, scale by height
            new_height = target_height
            new_width = int(target_height * img_ratio)
        else:
            # Image is taller, scale by width
            new_width = target_width
            new_height = int(target_width / img_ratio)

        image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # Center crop
        left = (new_width - target_width) // 2
        top = (new_height - target_height) // 2
        return image.crop((left, top, left + target_width, top + target_height))
    else:  # contain
        # Scale to fit within bounds, preserve aspect ratio
        # thumbnail() mutates in place, but we already copied above
        image.thumbnail((target_width, target_height), Image.Resampling.LANCZOS)
        return image


def get_contrasting_color(background_color) -> tuple[int, int, int]:
    """
    Get a contrasting text color (black or white) for a given background color.

    Args:
        background_color: Hex color code or RGB tuple

    Returns:
        RGB tuple for text color (black or white)
    """
    if isinstance(background_color, tuple):
        rgb = background_color
    else:
        rgb = hex_to_rgb(background_color)
    # Calculate relative luminance using WCAG formula
    luminance = (0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]) / 255
    # Return white for dark backgrounds, black for light backgrounds
    return (255, 255, 255) if luminance < 0.5 else (0, 0, 0)


def render_creative(
    hero_image: Image.Image,
    logo: Optional[Image.Image],
    campaign_message: str,
    brand: Brand,
    aspect_ratio: str,
) -> Image.Image:
    """
    Render a creative with hero image, campaign message, and brand logo/name.

    The final image contains:
    - Hero product image (fills entire canvas)
    - Campaign message text overlay (top banner with blended background)
    - Brand logo image (bottom, with semi-transparent background) if available,
      otherwise brand name text

    Args:
        hero_image: Hero product image (already processed with transparent background)
        logo: Brand logo image (optional, if provided will be used instead of text)
        campaign_message: Campaign message text to display
        brand: Brand information (name, colors, logo_path)
        aspect_ratio: Aspect ratio string ("1:1", "9:16", "16:9")

    Returns:
        PNG Image with hero image, campaign message, and brand logo/name
    """
    # Get target canvas size for the aspect ratio
    width, height = get_canvas_size(aspect_ratio)
    primary_rgb = hex_to_rgb(brand.primary_color)

    # Fit hero image to target size while preserving transparency
    # Use "cover" mode to fill the entire canvas
    hero_fitted = fit_image_to_bounds(hero_image, width, height, mode="cover")

    # Create canvas with gradient background using brand colors
    # This prevents black artifacts from transparent areas in the hero image
    canvas_bg = create_gradient_background(width, height, brand.primary_color, brand.secondary_color)
    canvas = canvas_bg.convert("RGBA")

    # In "cover" mode, the hero image already fills the target dimensions
    # Place it at (0, 0) to fill the entire canvas
    x, y = 0, 0

    # Paste hero image with transparency support
    if hero_fitted.mode == "RGBA":
        canvas.paste(hero_fitted, (x, y), hero_fitted)
    else:
        # Convert to RGBA if needed
        hero_fitted_rgba = hero_fitted.convert("RGBA")
        canvas.paste(hero_fitted_rgba, (x, y), hero_fitted_rgba)

    # Extract ambient colors for smoother banner blending
    top_avg_color = average_color(canvas, region="top", ratio=0.2)
    bottom_avg_color = average_color(canvas, region="bottom", ratio=0.15)
    banner_base_color = blend_colors(top_avg_color, primary_rgb, weight=0.45)
    brand_bar_color = blend_colors(bottom_avg_color, primary_rgb, weight=0.4)

    # Add text overlays: campaign message (top banner) and brand name (bottom)
    draw = ImageDraw.Draw(canvas)

    # Load fonts for message and brand name
    message_font_size = max(30, int(height * 0.04))  # 4% of height for message
    brand_font_size = max(35, int(height * 0.045))  # 4.5% of height for brand name

    # Try to use nice fonts, fallback to default if not available
    try:
        font_options = [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",  # macOS
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",  # Linux
            "C:\\Windows\\Fonts\\arialbd.ttf",  # Windows
            "/System/Library/Fonts/Helvetica.ttc",  # macOS alternative
        ]
        message_font = None
        brand_font = None
        for font_path in font_options:
            try:
                if message_font is None:
                    message_font = ImageFont.truetype(font_path, message_font_size)
                if brand_font is None:
                    brand_font = ImageFont.truetype(font_path, brand_font_size)
                if message_font and brand_font:
                    break
            except (OSError, IOError):
                continue

        if message_font is None:
            message_font = ImageFont.load_default()
        if brand_font is None:
            brand_font = ImageFont.load_default()
    except OSError:
        message_font = ImageFont.load_default()
        brand_font = ImageFont.load_default()

    # --- 1. Draw Campaign Message (top banner) ---
    # Position message at top with a blended, feathered banner
    text_color = get_contrasting_color(banner_base_color)

    # Wrap text to fit canvas width
    max_message_width = int(width * 0.85)  # 85% of canvas width
    wrapped_message = wrap_text(campaign_message, message_font, max_message_width, draw)

    # Calculate total height of wrapped message
    message_lines = wrapped_message.split("\n")
    message_line_heights = []
    for line in message_lines:
        bbox = draw.textbbox((0, 0), line, font=message_font)
        message_line_heights.append(bbox[3] - bbox[1])

    line_spacing = max(6, int(height * 0.012))
    total_message_height = (
        sum(message_line_heights) + (len(message_lines) - 1) * line_spacing
    )

    top_padding = int(height * 0.06)  # Reserve space from top edge
    vertical_text_padding = max(12, int(height * 0.018))
    banner_height = total_message_height + (vertical_text_padding * 2)
    banner_top = max(0, top_padding - vertical_text_padding)
    banner_bottom = min(height, banner_top + banner_height)
    banner_rect = [0, banner_top, width, banner_bottom]

    # Create a feathered banner overlay for smooth blending
    banner_overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    overlay_draw = ImageDraw.Draw(banner_overlay)
    overlay_draw.rectangle(banner_rect, fill=banner_base_color + (235,))

    banner_mask = Image.new("L", (width, height), 0)
    mask_draw = ImageDraw.Draw(banner_mask)
    mask_draw.rectangle(banner_rect, fill=255)
    feather_radius = max(8, int(height * 0.018))
    banner_mask = banner_mask.filter(ImageFilter.GaussianBlur(radius=feather_radius))
    banner_overlay.putalpha(banner_mask)
    canvas = Image.alpha_composite(canvas, banner_overlay)
    draw = ImageDraw.Draw(canvas)

    message_y_start = banner_top + vertical_text_padding

    # Draw each line of message on top of banner
    current_y = message_y_start
    for line in message_lines:
        line = line.strip()
        if not line:
            continue

        # Calculate line dimensions
        bbox = draw.textbbox((0, 0), line, font=message_font)
        line_width = bbox[2] - bbox[0]
        line_height = bbox[3] - bbox[1]

        # Center line horizontally
        line_x = (width - line_width) // 2

        # Draw text
        draw.text((line_x, current_y), line, fill=text_color, font=message_font)

        # Move to next line
        current_y += line_height + line_spacing  # Controlled line spacing

    # --- 2. Draw Brand Logo or Name (bottom) ---
    bottom_padding = int(height * 0.03)  # 3% padding from bottom
    
    if logo:
        # Use logo image if available
        # Resize logo to fit nicely at bottom (max 22% of canvas height for clear visibility)
        max_logo_height = int(height * 0.22)
        logo_aspect = logo.width / logo.height
        
        # Calculate new logo dimensions maintaining aspect ratio
        if logo.height > max_logo_height:
            new_logo_height = max_logo_height
            new_logo_width = int(new_logo_height * logo_aspect)
        else:
            new_logo_height = logo.height
            new_logo_width = logo.width
        
        # Ensure logo doesn't exceed canvas width (max 55% of width)
        max_logo_width = int(width * 0.55)
        if new_logo_width > max_logo_width:
            new_logo_width = max_logo_width
            new_logo_height = int(new_logo_width / logo_aspect)
        
        # Resize logo with high-quality resampling
        logo_resized = logo.resize((new_logo_width, new_logo_height), Image.Resampling.LANCZOS)
        
        # Ensure logo has alpha channel for transparency
        if logo_resized.mode != "RGBA":
            logo_resized = logo_resized.convert("RGBA")
        
        # Position logo at bottom center
        logo_x = (width - new_logo_width) // 2
        logo_y = height - new_logo_height - bottom_padding
        
        # Blend logo directly with the image (no background rectangle)
        # Use alpha compositing to blend the logo with the underlying image
        canvas.paste(logo_resized, (logo_x, logo_y), logo_resized)
    else:
        # Fallback to brand name text if no logo available
        brand_name = brand.name.upper()
        
        # Calculate brand name dimensions
        bbox = draw.textbbox((0, 0), brand_name, font=brand_font)
        brand_width = bbox[2] - bbox[0]
        brand_height = bbox[3] - bbox[1]
        
        # Position at bottom center with padding
        brand_x = (width - brand_width) // 2
        brand_y = height - brand_height - bottom_padding
        
        # Draw background for brand name
        brand_bg_color = brand_bar_color + (215,)  # Slightly less opacity
        bg_padding = int(brand_height * 0.3)
        bg_rect = [
            brand_x - bg_padding,
            brand_y - bg_padding,
            brand_x + brand_width + bg_padding,
            brand_y + brand_height + bg_padding,
        ]
        draw.rectangle(bg_rect, fill=brand_bg_color)
        
        # Draw brand name text
        brand_text_color = get_contrasting_color(brand_bar_color)
        draw.text((brand_x, brand_y), brand_name, fill=brand_text_color, font=brand_font)

    return canvas


def wrap_text(
    text: str, font: ImageFont.ImageFont, max_width: int, draw: ImageDraw.ImageDraw
) -> str:
    """
    Wrap text to fit within a maximum width.

    Args:
        text: Text to wrap
        font: Font to use
        max_width: Maximum width in pixels
        draw: ImageDraw object for text measurement

    Returns:
        Wrapped text with newlines
    """
    words = text.split()
    lines = []
    current_line = []

    for word in words:
        test_line = " ".join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        test_width = bbox[2] - bbox[0]

        if test_width <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]

    if current_line:
        lines.append(" ".join(current_line))

    return "\n".join(lines)
