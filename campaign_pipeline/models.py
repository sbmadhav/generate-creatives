"""
Pydantic models for campaign briefs and pipeline data structures.
"""

from enum import Enum
from pathlib import Path
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator, computed_field


class ImageProvider(str, Enum):
    """Supported image generation providers."""
    GEMINI = "gemini"
    AUTO = "auto"


class Brand(BaseModel):
    """Brand identity information."""
    name: str
    primary_color: str = Field(..., pattern=r"^#[0-9A-Fa-f]{6}$")
    secondary_color: Optional[str] = Field(None, pattern=r"^#[0-9A-Fa-f]{6}$")
    logo_path: Optional[str] = None


class Product(BaseModel):
    """Product information for creative generation."""
    id: str
    name: str
    description: str
    image_provider: Optional[ImageProvider] = ImageProvider.AUTO


class CampaignSettings(BaseModel):
    """Campaign-level settings."""
    aspect_ratios: List[str] = Field(default=["1:1", "9:16", "16:9"])
    language: str = "en"
    legal_banned_terms: Optional[List[str]] = None

    @field_validator("aspect_ratios")
    @classmethod
    def validate_aspect_ratios(cls, v):
        valid = {"1:1", "9:16", "16:9"}
        if not all(ratio in valid for ratio in v):
            raise ValueError(f"Aspect ratios must be one of {valid}")
        return v


class CampaignBrief(BaseModel):
    """Complete campaign brief schema."""
    campaign_id: str
    brand: Brand
    target_region: str
    target_audience: str
    campaign_message: str
    products: List[Product]
    settings: Optional[CampaignSettings] = None

    def __init__(self, **data):
        super().__init__(**data)
        if self.settings is None:
            self.settings = CampaignSettings()


class AspectRatio:
    """Helper for aspect ratio calculations."""
    
    RATIOS = {
        "1:1": (1080, 1080),
        "9:16": (1080, 1920),
        "16:9": (1920, 1080),
    }
    
    @classmethod
    def get_dimensions(cls, ratio: str) -> tuple[int, int]:
        """Get width, height tuple for an aspect ratio string."""
        if ratio not in cls.RATIOS:
            raise ValueError(f"Unsupported aspect ratio: {ratio}")
        return cls.RATIOS[ratio]


class BrandCheckResult(BaseModel):
    """Results of brand compliance checks."""
    logo_present: bool
    primary_color_used: bool

    @computed_field
    @property
    def is_compliant(self) -> bool:
        """Computed field: checks if both logo and primary color are present."""
        return self.logo_present and self.primary_color_used


class LegalCheckResult(BaseModel):
    """Results of legal compliance checks."""
    violations: List[str] = []

    @computed_field
    @property
    def is_compliant(self) -> bool:
        """Computed field: checks if there are no violations."""
        return len(self.violations) == 0


class GeneratedAsset(BaseModel):
    """Metadata for a generated creative asset."""
    product_id: str
    aspect_ratio: str
    file_path: Path
    provider_used: Optional[str] = None
    was_reused: bool = False
    brand_check: Optional[BrandCheckResult] = None
    legal_check: Optional[LegalCheckResult] = None


class CampaignRunSummary(BaseModel):
    """Summary of a completed campaign run."""
    campaign_id: str
    total_products: int
    assets_generated: int
    assets_reused: int
    provider_usage: dict[str, int]
    brand_checks_passed: int
    legal_checks_passed: int
    output_directory: Path
    generated_assets: List[GeneratedAsset] = []

