"""
ADK root agent definition for creative automation.
"""

from google.adk import Agent
from google.adk.tools import FunctionTool

from agent.tools import regenerate_image, run_campaign


# Define the tools using FunctionTool (correct ADK API)
# FunctionTool extracts name and description from the function's docstring and signature
run_campaign_tool = FunctionTool(func=run_campaign)
regenerate_image_tool = FunctionTool(func=regenerate_image)

# Define the root agent
root_agent = Agent(
    name="creative_automation_agent",  # Must be a valid identifier (no hyphens)
    description=(
        "An agent that generates brand-consistent creatives from campaign briefs. "
        "Uses Google Nano Banana for AI image generation and "
        "includes brand and legal compliance checks.\n\n"
        "You have two main capabilities:\n"
        "1. run_campaign: Generate all creatives for a campaign brief\n"
        "2. regenerate_image: Regenerate a specific image for iteration and refinement\n\n"
        "IMPORTANT: When the run_campaign tool returns results, you MUST display the "
        "'formatted_response' field directly to the user, as it contains properly formatted "
        "markdown. When using regenerate_image, display the file path and compliance status."
    ),
    model="nano-banana",
    tools=[run_campaign_tool, regenerate_image_tool],
)

