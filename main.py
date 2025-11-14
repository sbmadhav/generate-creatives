#!/usr/bin/env python3
"""
CLI entry point for the creative automation pipeline.
Run campaigns from the command line without ADK.
"""

import argparse
import sys
from pathlib import Path

from campaign_pipeline.pipeline import run_campaign_pipeline


def main():
    parser = argparse.ArgumentParser(
        description="Generate brand-consistent creatives from campaign briefs"
    )
    parser.add_argument(
        "--brief",
        type=str,
        default="examples/brief_example.json",
        help="Path to campaign brief JSON file",
    )
    parser.add_argument(
        "--assets",
        type=str,
        default="assets",
        help="Root directory for input assets",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="output",
        help="Root directory for output creatives",
    )
    
    args = parser.parse_args()
    
    brief_path = Path(args.brief)
    assets_root = Path(args.assets)
    output_root = Path(args.output)
    
    if not brief_path.exists():
        print(f"Error: Brief file not found: {brief_path}", file=sys.stderr)
        sys.exit(1)
    
    try:
        summary = run_campaign_pipeline(brief_path, assets_root, output_root)
        
        print("\n" + "=" * 60)
        print("✅ Campaign Pipeline Complete")
        print("=" * 60)
        print(f"Campaign ID: {summary.campaign_id}")
        print(f"Products processed: {summary.total_products}")
        print(f"Assets generated: {summary.assets_generated}")
        print(f"Assets reused: {summary.assets_reused}")
        print("Provider breakdown:")
        for provider, count in summary.provider_usage.items():
            print(f"  - {provider}: {count}")
        print(f"Brand checks passed: {summary.brand_checks_passed}")
        print(f"Legal checks passed: {summary.legal_checks_passed}")
        print("\n" + "-" * 60)
        print("📁 OUTPUT LOCATION")
        print("-" * 60)
        print(f"Output directory: {summary.output_directory.absolute()}")
        print("\nGenerated images are located at:")
        for asset in summary.generated_assets:
            print(f"  • {asset.file_path.relative_to(summary.output_directory)}")
        report_path = summary.output_directory.absolute() / 'report.json'
        print(f"\n📊 Full report: {report_path}")
        output_path = summary.output_directory.absolute()
        print("\n💡 To view images:")
        print(f"  • Open Finder/Explorer: {output_path}")
        print(f"  • Or use: open {output_path}")
        print("=" * 60)
        
    except (ValueError, FileNotFoundError, KeyError, RuntimeError) as e:
        print(f"Error running pipeline: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
    except (OSError, IOError, ImportError) as e:  # Catch-all for unexpected errors
        print(f"Unexpected error running pipeline: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

