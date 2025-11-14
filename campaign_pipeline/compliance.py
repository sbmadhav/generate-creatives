"""
Brand and legal compliance checks.
"""

from typing import Optional

from PIL import Image

from campaign_pipeline.models import Brand, BrandCheckResult, LegalCheckResult


def check_brand_compliance(
    image: Image.Image,
    brand: Brand,
    logo_path: Optional[str] = None,
) -> BrandCheckResult:
    """
    Check if an image complies with brand guidelines.
    
    Args:
        image: Generated creative image
        brand: Brand information
        logo_path: Expected logo path (if logo should be present)
        
    Returns:
        BrandCheckResult with compliance status
    """
    # Check if logo is present (simplified: check if logo_path was provided)
    # In production, you might do image analysis to detect logo presence
    logo_present = logo_path is not None
    
    # Check if primary color is used
    # Simplified: we assume it's used if brand.primary_color is set
    # In production, you might analyze the image pixels
    primary_color_used = brand.primary_color is not None
    
    return BrandCheckResult(
        logo_present=logo_present,
        primary_color_used=primary_color_used,
    )


def check_legal_compliance(
    message: str,
    banned_terms: Optional[list[str]] = None,
) -> LegalCheckResult:
    """
    Check if campaign message complies with legal requirements.
    
    Args:
        message: Campaign message text
        banned_terms: List of banned terms/phrases
        
    Returns:
        LegalCheckResult with violations if any
    """
    if not banned_terms:
        return LegalCheckResult(violations=[])
    
    violations = []
    message_lower = message.lower()
    
    for term in banned_terms:
        if term.lower() in message_lower:
            violations.append(term)
    
    return LegalCheckResult(violations=violations)

