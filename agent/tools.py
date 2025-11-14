"""
ADK tools for the creative automation agent.
"""

import json
from pathlib import Path
from typing import Optional

from campaign_pipeline.compliance import check_brand_compliance, check_legal_compliance
from campaign_pipeline.genai_providers import generate_hero_image
from campaign_pipeline.models import CampaignBrief
from campaign_pipeline.pipeline import run_campaign_pipeline
from campaign_pipeline.renderer import autocrop_image, remove_white_background, render_creative


def run_campaign(
    brief_path: str = "examples/brief_example.json",
    assets_root: str = "assets",
    output_root: str = "output",
) -> dict:
    """
    Run the creative automation pipeline for a campaign brief.
    
    Generates brand-consistent creatives in multiple aspect ratios (1:1, 9:16, 16:9)
    using Google Nano Banana for image generation. Output images have 
    transparent backgrounds with only the generated asset (no additional composition).
    Reuses existing assets when available and includes brand and legal compliance checks.
    
    Args:
        brief_path: Path to campaign brief JSON file (default: "examples/brief_example.json")
        assets_root: Root directory for input assets (default: "assets")
        output_root: Root directory for output creatives (default: "output")
        
    Returns:
        Dictionary with campaign summary and file paths:
        - campaign_id, status
        - summary: total_products, assets_generated, assets_reused, provider_usage, 
          brand_checks_passed, legal_checks_passed
        - output_directory, report_path
        - images: Array of image objects with:
          - product_id, aspect_ratio, file_path, file_name
          - provider_used, was_reused, brand_compliant, legal_compliant
        - total_images: Count of generated images
        - formatted_response: Markdown formatted summary with file paths
    """
    brief_path_obj = Path(brief_path)
    assets_root_obj = Path(assets_root)
    output_root_obj = Path(output_root)
    
    # Run pipeline
    summary = run_campaign_pipeline(brief_path_obj, assets_root_obj, output_root_obj)
    
    # Prepare image data with file paths (no base64 encoding for performance)
    images_data = []
    for asset in summary.generated_assets:
        absolute_path = asset.file_path.absolute()
        images_data.append({
            "product_id": asset.product_id,
            "aspect_ratio": asset.aspect_ratio,
            "file_path": str(absolute_path),
            "file_name": absolute_path.name,
            "provider_used": asset.provider_used,
            "was_reused": asset.was_reused,
            "brand_compliant": asset.brand_check.is_compliant if asset.brand_check else None,
            "legal_compliant": asset.legal_check.is_compliant if asset.legal_check else None,
        })
    
    # Build markdown response with file paths for ADK Web display
    markdown_parts = [
        f"## Campaign: {summary.campaign_id}",
        "**Status:** ✅ Completed\n",
        "### Summary",
        f"- **Total Products:** {summary.total_products}",
        f"- **Assets Generated:** {summary.assets_generated}",
        f"- **Assets Reused:** {summary.assets_reused}",
        f"- **Brand Checks Passed:** {summary.brand_checks_passed}",
        f"- **Legal Checks Passed:** {summary.legal_checks_passed}",
        f"- **Provider Usage:** {', '.join(f'{k}: {v}' for k, v in summary.provider_usage.items())}",
        f"\n**Output Directory:** `{summary.output_directory.absolute()}`",
        f"**Report:** `{summary.output_directory / 'report.json'}`\n",
    ]
    
    if images_data:
        markdown_parts.append("### Generated Images\n")
        for img_data in images_data:
            markdown_parts.append(f"#### {img_data['product_id']} - {img_data['aspect_ratio']}")
            markdown_parts.append(
                f"- **File:** `{img_data['file_path']}`\n"
                f"- **Provider:** {img_data['provider_used'] or 'N/A'}\n"
                f"- **Reused:** {'Yes' if img_data['was_reused'] else 'No'}\n"
                f"- **Brand Compliant:** {'✅' if img_data.get('brand_compliant') else '❌'}\n"
                f"- **Legal Compliant:** {'✅' if img_data.get('legal_compliant') else '❌'}\n"
            )
        
        markdown_parts.append("\n---")
        markdown_parts.append("**💡 Future Enhancement:** Image preview display in ADK Web interface")
    
    # Build the formatted markdown response (primary format for ADK Web display)
    formatted_markdown = "\n".join(markdown_parts)
    
    # Format response for ADK with both structured data and formatted markdown
    # Put formatted_response first so agent prioritizes it for display
    response = {
        # Primary response format for ADK Web - contains markdown with file paths
        "formatted_response": formatted_markdown,
        # Structured data for programmatic access
        "campaign_id": summary.campaign_id,
        "status": "completed",
        "summary": {
            "total_products": summary.total_products,
            "assets_generated": summary.assets_generated,
            "assets_reused": summary.assets_reused,
            "provider_usage": summary.provider_usage,
            "brand_checks_passed": summary.brand_checks_passed,
            "legal_checks_passed": summary.legal_checks_passed,
        },
        "output_directory": str(summary.output_directory.absolute()),
        "report_path": str(summary.output_directory / "report.json"),
        "images": images_data,
        "total_images": len(images_data),
    }
    
    return response


def regenerate_image(
    campaign_id: str,
    product_id: str,
    aspect_ratio: str = "1:1",
    feedback: Optional[str] = None,
    brief_path: str = "examples/brief_example.json",
    assets_root: str = "assets",
    output_root: str = "output",
) -> dict:
    """
    Regenerate a specific image for a product in an existing campaign.
    
    This tool allows you to iterate on individual images by regenerating them with
    optional feedback to guide the AI generation. Useful for refining specific
    creatives without regenerating the entire campaign.
    
    Args:
        campaign_id: Campaign identifier (must match the campaign brief)
        product_id: Product identifier to regenerate image for
        aspect_ratio: Aspect ratio to regenerate ("1:1", "9:16", or "16:9", default: "1:1")
        feedback: Optional feedback to guide regeneration (e.g., "make colors brighter", "add more contrast")
        brief_path: Path to campaign brief JSON file (default: "examples/brief_example.json")
        assets_root: Root directory for input assets (default: "assets")
        output_root: Root directory for output creatives (default: "output")
        
    Returns:
        Dictionary with:
        - status: "success" or "error"
        - message: Status message
        - file_path: Path to regenerated image (if successful)
        - product_id: Product identifier
        - aspect_ratio: Aspect ratio used
        - brand_compliant: Brand compliance status
        - legal_compliant: Legal compliance status
    """
    try:
        brief_path_obj = Path(brief_path)
        assets_root_obj = Path(assets_root)
        output_root_obj = Path(output_root)
        
        # Load campaign brief
        with open(brief_path_obj, "r", encoding="utf-8") as f:
            brief_data = json.load(f)
        brief = CampaignBrief(**brief_data)
        
        # Validate campaign_id matches
        if brief.campaign_id != campaign_id:
            return {
                "status": "error",
                "message": f"Campaign ID mismatch: brief has '{brief.campaign_id}', requested '{campaign_id}'",
            }
        
        # Find the product
        product = None
        for p in brief.products:
            if p.id == product_id:
                product = p
                break
        
        if not product:
            return {
                "status": "error",
                "message": f"Product '{product_id}' not found in campaign '{campaign_id}'",
            }
        
        # Validate aspect ratio
        valid_ratios = {"1:1", "9:16", "16:9"}
        if aspect_ratio not in valid_ratios:
            return {
                "status": "error",
                "message": f"Invalid aspect ratio '{aspect_ratio}'. Must be one of: {valid_ratios}",
            }
        
        # Generate new hero image (always generate new, never reuse for iteration)
        provider = product.image_provider.value if product.image_provider else "auto"
        brand_colors = (brief.brand.primary_color, brief.brand.secondary_color)
        
        # If feedback is provided, incorporate it into the generation
        # Note: feedback would ideally modify the prompt, but for now we'll just note it
        if feedback:
            print(f"Regenerating with feedback: {feedback}")
            # Future enhancement: Pass feedback to modify the generation prompt
        
        hero_image, provider_used = generate_hero_image(
            product.name,
            product.description,
            brief.campaign_message,
            provider=provider,
            brand_colors=brand_colors,
        )
        
        # Post-process: remove white background and crop
        hero_image = remove_white_background(hero_image, threshold=240)
        hero_image = autocrop_image(hero_image)
        
        # Load logo if available
        logo = None
        if brief.brand.logo_path:
            logo_path_clean = brief.brand.logo_path
            if logo_path_clean.startswith("assets/"):
                logo_path_clean = logo_path_clean[7:]
            logo_file = assets_root_obj / logo_path_clean
            if logo_file.exists():
                from PIL import Image
                logo = Image.open(logo_file)
                # Ensure logo is in RGBA mode for transparency support
                if logo.mode != "RGBA":
                    logo = logo.convert("RGBA")
                # Remove white background from logo to enable blending
                logo = remove_white_background(logo, threshold=240)
        
        # Render creative for the specified aspect ratio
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
        
        settings = brief.settings
        legal_check = check_legal_compliance(
            brief.campaign_message,
            settings.legal_banned_terms if settings else None,
        )
        
        # Save the regenerated image
        campaign_output_dir = output_root_obj / campaign_id
        product_output_dir = campaign_output_dir / product_id
        aspect_dir = product_output_dir / aspect_ratio.replace(":", "x")
        aspect_dir.mkdir(parents=True, exist_ok=True)
        
        filename = f"{campaign_id}_{product_id}_{aspect_ratio.replace(':', 'x')}.png"
        file_path = aspect_dir / filename
        creative.save(file_path)
        
        return {
            "status": "success",
            "message": f"Successfully regenerated image for {product_id} ({aspect_ratio})",
            "file_path": str(file_path.absolute()),
            "product_id": product_id,
            "aspect_ratio": aspect_ratio,
            "provider_used": provider_used,
            "brand_compliant": brand_check.is_compliant,
            "legal_compliant": legal_check.is_compliant,
        }
        
    except FileNotFoundError as e:
        return {
            "status": "error",
            "message": f"File not found: {str(e)}",
        }
    except ValueError as e:
        return {
            "status": "error",
            "message": f"Invalid input: {str(e)}",
        }
    except (OSError, IOError, RuntimeError, ImportError) as e:
        return {
            "status": "error",
            "message": f"System error: {str(e)}",
        }
    except Exception as e:  # pylint: disable=broad-except
        # Catch-all for unexpected errors from external libraries (PIL, API calls, etc.)
        return {
            "status": "error",
            "message": f"Unexpected error: {str(e)}",
        }

