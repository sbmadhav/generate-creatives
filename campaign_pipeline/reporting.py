"""
Generate JSON reports for campaign runs.
"""

import json
from datetime import datetime
from pathlib import Path

from campaign_pipeline.models import CampaignRunSummary


def write_report(summary: CampaignRunSummary, output_dir: Path) -> Path:
    """
    Write a JSON report for the campaign run.
    
    Args:
        summary: Campaign run summary
        output_dir: Output directory for the campaign
        
    Returns:
        Path to the report file
    """
    report_data = {
        "campaign_id": summary.campaign_id,
        "timestamp": datetime.now().isoformat(),
        "summary": {
            "total_products": summary.total_products,
            "assets_generated": summary.assets_generated,
            "assets_reused": summary.assets_reused,
            "provider_usage": summary.provider_usage,
            "brand_checks_passed": summary.brand_checks_passed,
            "legal_checks_passed": summary.legal_checks_passed,
            "total_assets": len(summary.generated_assets),
        },
        "assets": [
            {
                "product_id": asset.product_id,
                "aspect_ratio": asset.aspect_ratio,
                "file_path": str(asset.file_path.relative_to(output_dir)),
                "provider_used": asset.provider_used,
                "was_reused": asset.was_reused,
                "brand_check": {
                    "logo_present": asset.brand_check.logo_present if asset.brand_check else None,
                    "primary_color_used": asset.brand_check.primary_color_used if asset.brand_check else None,
                    "is_compliant": asset.brand_check.is_compliant if asset.brand_check else None,
                } if asset.brand_check else None,
                "legal_check": {
                    "violations": asset.legal_check.violations if asset.legal_check else [],
                    "is_compliant": asset.legal_check.is_compliant if asset.legal_check else None,
                } if asset.legal_check else None,
            }
            for asset in summary.generated_assets
        ],
    }
    
    report_path = output_dir / "report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=2)
    
    return report_path

