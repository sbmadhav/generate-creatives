"""
End-to-end campaign pipeline orchestration.
"""

import json
from pathlib import Path
from typing import Optional

from PIL import Image

from campaign_pipeline.assets import load_or_generate_hero_image
from campaign_pipeline.compliance import check_brand_compliance, check_legal_compliance
from campaign_pipeline.models import (
    CampaignBrief,
    CampaignRunSummary,
    GeneratedAsset,
)
from campaign_pipeline.renderer import render_creative
from campaign_pipeline.reporting import write_report


def load_brief(brief_path: Path) -> CampaignBrief:
    """Load and parse a campaign brief JSON file."""
    with open(brief_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return CampaignBrief(**data)


def load_logo(logo_path: Optional[str], assets_root: Path) -> Optional[Image.Image]:
    """Load brand logo if path is provided."""
    if not logo_path:
        return None
    
    # Remove "assets/" prefix if present (logo_path should be relative to assets_root)
    logo_path_clean = logo_path
    if logo_path.startswith("assets/"):
        logo_path_clean = logo_path[7:]  # Remove "assets/" prefix
    
    logo_file = assets_root / logo_path_clean
    if logo_file.exists():
        try:
            logo = Image.open(logo_file)
            # Ensure logo is in RGBA mode for transparency support
            if logo.mode != "RGBA":
                logo = logo.convert("RGBA")
            # Remove white background from logo to enable blending
            from campaign_pipeline.renderer import remove_white_background
            logo = remove_white_background(logo, threshold=240)
            return logo
        except Exception as e:
            print(f"Warning: Failed to load logo from {logo_file}: {e}", file=__import__('sys').stderr)
            return None
    else:
        print(f"Warning: Logo file not found at {logo_file.absolute()}", file=__import__('sys').stderr)
        print(f"  Expected path: {logo_file.absolute()}", file=__import__('sys').stderr)
        print(f"  Assets root: {assets_root.absolute()}", file=__import__('sys').stderr)
        print(f"  Logo path from brief: {logo_path}", file=__import__('sys').stderr)
    return None


def run_campaign_pipeline(
    brief_path: Path,
    assets_root: Path,
    output_root: Path,
) -> CampaignRunSummary:
    """
    Run the complete campaign pipeline.
    
    Args:
        brief_path: Path to campaign brief JSON
        assets_root: Root directory for input assets
        output_root: Root directory for output creatives
        
    Returns:
        CampaignRunSummary with results
    """
    # Load brief
    brief = load_brief(brief_path)
    
    # Create output directory
    campaign_output_dir = output_root / brief.campaign_id
    campaign_output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load logo if available
    logo = load_logo(brief.brand.logo_path, assets_root)
    
    # Initialize counters
    assets_generated = 0
    assets_reused = 0
    provider_usage: dict[str, int] = {}
    brand_checks_passed = 0
    legal_checks_passed = 0
    generated_assets: list[GeneratedAsset] = []
    
    # Get settings (already initialized in CampaignBrief if None)
    settings = brief.settings
    aspect_ratios = settings.aspect_ratios
    
    # Process each product
    for product in brief.products:
        product_output_dir = campaign_output_dir / product.id
        product_output_dir.mkdir(parents=True, exist_ok=True)
        
        # Load or generate hero image
        hero_image, was_reused, provider_used = load_or_generate_hero_image(
            product, brief, assets_root
        )
        
        if was_reused:
            assets_reused += 1
        else:
            assets_generated += 1
            if provider_used:
                provider_usage[provider_used] = provider_usage.get(provider_used, 0) + 1
        
        # Generate creatives for each aspect ratio
        for aspect_ratio in aspect_ratios:
            # Render creative
            creative = render_creative(
                hero_image,
                logo,
                brief.campaign_message,
                brief.brand,
                aspect_ratio,
            )
            
            # Run compliance checks
            brand_check = check_brand_compliance(
                creative,
                brief.brand,
                brief.brand.logo_path,
            )
            legal_check = check_legal_compliance(
                brief.campaign_message,
                settings.legal_banned_terms,
            )
            
            if brand_check.is_compliant:
                brand_checks_passed += 1
            if legal_check.is_compliant:
                legal_checks_passed += 1
            
            # Save creative
            aspect_dir = product_output_dir / aspect_ratio.replace(":", "x")
            aspect_dir.mkdir(exist_ok=True)
            
            filename = f"{brief.campaign_id}_{product.id}_{aspect_ratio.replace(':', 'x')}.png"
            file_path = aspect_dir / filename
            creative.save(file_path)
            
            # Record asset
            asset = GeneratedAsset(
                product_id=product.id,
                aspect_ratio=aspect_ratio,
                file_path=file_path,
                provider_used=provider_used,
                was_reused=was_reused,
                brand_check=brand_check,
                legal_check=legal_check,
            )
            generated_assets.append(asset)
    
    # Create summary
    summary = CampaignRunSummary(
        campaign_id=brief.campaign_id,
        total_products=len(brief.products),
        assets_generated=assets_generated,
        assets_reused=assets_reused,
        provider_usage=provider_usage,
        brand_checks_passed=brand_checks_passed,
        legal_checks_passed=legal_checks_passed,
        output_directory=campaign_output_dir,
        generated_assets=generated_assets,
    )
    
    # Write report
    write_report(summary, campaign_output_dir)
    
    return summary

