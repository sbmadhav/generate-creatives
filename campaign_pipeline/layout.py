"""
Layout calculations for different aspect ratios.
"""

from campaign_pipeline.models import AspectRatio


def get_canvas_size(aspect_ratio: str) -> tuple[int, int]:
    """
    Get canvas dimensions for an aspect ratio.
    
    Args:
        aspect_ratio: Aspect ratio string ("1:1", "9:16", "16:9")
        
    Returns:
        Tuple of (width, height)
    """
    return AspectRatio.get_dimensions(aspect_ratio)


def calculate_hero_image_bounds(
    canvas_width: int,
    canvas_height: int,
    padding: int = 40,
) -> tuple[int, int, int, int]:
    """
    Calculate bounds for hero image placement.
    
    Args:
        canvas_width: Canvas width
        canvas_height: Canvas height
        padding: Padding from edges
        
    Returns:
        Tuple of (x, y, width, height)
    """
    # Hero image takes up most of the canvas, leaving space for logo and message
    logo_height = 120  # Reserve space for logo at top
    message_height = 150  # Reserve space for message at bottom
    
    x = padding
    y = logo_height + padding
    width = canvas_width - (2 * padding)
    height = canvas_height - logo_height - message_height - (2 * padding)
    
    return x, y, width, height


def calculate_logo_position(
    canvas_width: int,
    logo_size: tuple[int, int],
    position: str = "top-left",
    padding: int = 20,
) -> tuple[int, int]:
    """
    Calculate logo position on canvas.
    
    Args:
        canvas_width: Canvas width
        logo_size: Tuple of (logo_width, logo_height)
        position: "top-left" or "top-right"
        padding: Padding from edge
        
    Returns:
        Tuple of (x, y)
    """
    logo_width, _logo_height = logo_size
    
    if position == "top-left":
        return padding, padding
    elif position == "top-right":
        return canvas_width - logo_width - padding, padding
    else:
        raise ValueError(f"Unknown position: {position}")


def calculate_message_box_bounds(
    canvas_width: int,
    canvas_height: int,
    padding: int = 20,
) -> tuple[int, int, int, int]:
    """
    Calculate bounds for campaign message box.
    
    Args:
        canvas_width: Canvas width
        canvas_height: Canvas height
        padding: Padding from edges
        
    Returns:
        Tuple of (x, y, width, height)
    """
    height = 120
    x = padding
    y = canvas_height - height - padding
    width = canvas_width - (2 * padding)
    
    return x, y, width, height

