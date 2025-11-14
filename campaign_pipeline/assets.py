"""
Asset resolution: find existing assets or generate new ones.
"""

from pathlib import Path
from typing import Optional

from PIL import Image

from campaign_pipeline.genai_providers import generate_hero_image
from campaign_pipeline.models import CampaignBrief, Product
from campaign_pipeline.renderer import autocrop_image, remove_white_background


def find_existing_asset(product_id: str, assets_root: Path) -> Optional[Path]:
    """
    Look for an existing asset for a product.
    
    Checks for: assets/{product_id}/base.{png,jpg,jpeg,webp}
    
    Args:
        product_id: Product identifier
        assets_root: Root directory for assets
        
    Returns:
        Path to asset if found, None otherwise
    """
    product_dir = assets_root / product_id
    if not product_dir.exists():
        return None
    
    extensions = [".png", ".jpg", ".jpeg", ".webp"]
    for ext in extensions:
        asset_path = product_dir / f"base{ext}"
        if asset_path.exists():
            return asset_path
    
    return None


def load_or_generate_hero_image(
    product: Product,
    brief: CampaignBrief,
    assets_root: Path,
) -> tuple[Image.Image, bool, Optional[str]]:
    """
    Load existing asset or generate a new hero image.
    
    Args:
        product: Product information
        brief: Campaign brief
        assets_root: Root directory for assets
        
    Returns:
        Tuple of (PIL Image, was_reused, provider_used)
        - was_reused: True if existing asset was used
        - provider_used: Provider name if generated, None if reused
    """
    # Try to find existing asset
    asset_path = find_existing_asset(product.id, assets_root)
    
    if asset_path:
        image = Image.open(asset_path)
        return image, True, None
    
    # Generate new image with brand colors
    provider = product.image_provider.value if product.image_provider else "auto"
    brand_colors = (brief.brand.primary_color, brief.brand.secondary_color)
    image, provider_used = generate_hero_image(
        product.name,
        product.description,
        brief.campaign_message,
        provider=provider,
        brand_colors=brand_colors,
    )
    
    # Post-process: remove white background and crop
    image = remove_white_background(image, threshold=240)
    image = autocrop_image(image)
    
    return image, False, provider_used

