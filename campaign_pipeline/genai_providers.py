"""
GenAI provider wrapper for Google Nano Banana image generation.
"""

import os
import base64
import time
from io import BytesIO
from typing import Optional

import requests
from dotenv import load_dotenv
from PIL import Image

# Load environment variables
load_dotenv()


class GeminiClient:
    """Client for Google Nano Banana image generation."""
    
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        
        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY must be set in environment"
            )
        
        self.api_key = api_key
    
    def generate_image(
        self,
        prompt: str,
        aspect_ratio: Optional[str] = None,
        style: Optional[str] = None,
        seed: Optional[int] = None,
    ) -> Image.Image:
        """
        Generate an image from a text prompt using Google Nano Banana.
        
        Args:
            prompt: Text description of the image
            aspect_ratio: Optional aspect ratio (e.g., "1:1", "16:9", "9:16")
            style: Optional style preset (added to prompt)
            seed: Optional seed for reproducibility
            
        Returns:
            PIL Image object
        """
        # Build enhanced prompt
        enhanced_prompt = prompt
        if style:
            enhanced_prompt = f"{prompt}, style: {style}"
        
        # Add aspect ratio to prompt if provided
        if aspect_ratio:
            aspect_map = {
                "1:1": "square (1:1 aspect ratio)",
                "16:9": "landscape (16:9 aspect ratio)",
                "9:16": "portrait (9:16 aspect ratio)",
            }
            if aspect_ratio in aspect_map:
                enhanced_prompt = f"{enhanced_prompt}, {aspect_map[aspect_ratio]}"
        
        # Use Gemini API via AI Studio for Nano Banana image generation
        # Use the image generation endpoint with the correct model
        url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent"
        
        headers = {
            "Content-Type": "application/json",
        }
        
        params = {
            "key": self.api_key,
        }
        
        # Build payload for image generation
        payload = {
            "contents": [{
                "parts": [{
                    "text": enhanced_prompt
                }]
            }],
            "generationConfig": {
                "temperature": 0.9,
            }
        }
        
        # Add aspect ratio if provided
        if aspect_ratio:
            payload["generationConfig"]["aspectRatio"] = aspect_ratio
        
        # Add seed if provided
        if seed is not None:
            payload["generationConfig"]["seed"] = seed
        
        # Try each model name until one works
        model_names = [
            "gemini-2.5-flash-image",
            "imagen-3.0-generate-001",
            "imagen-3",
            "imagen-002",
            "imagen-3.0",
        ]
        last_error = None
        response = None
        
        for model_name in model_names:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
            
            # Make API request with retry logic for rate limiting
            max_retries = 3
            retry_count = 0
            
            while retry_count <= max_retries:
                try:
                    response = requests.post(url, headers=headers, params=params, json=payload, timeout=60)
                except requests.exceptions.RequestException as e:
                    last_error = f"Request exception: {str(e)}"
                    break
                
                # Handle rate limiting (429) with retry
                if response.status_code == 429:
                    try:
                        error_data = response.json()
                        retry_delay = 20  # Default 20 seconds
                        
                        # Try to extract retry delay from error response
                        if "error" in error_data and "details" in error_data["error"]:
                            for detail in error_data["error"]["details"]:
                                if detail.get("@type") == "type.googleapis.com/google.rpc.RetryInfo":
                                    retry_delay_str = detail.get("retryDelay", "20s")
                                    try:
                                        retry_delay = float(retry_delay_str.rstrip("s"))
                                    except (ValueError, AttributeError):
                                        retry_delay = 20
                        
                        if retry_count < max_retries:
                            print(f"Rate limit exceeded. Retrying in {retry_delay:.1f} seconds... (attempt {retry_count + 1}/{max_retries})")
                            time.sleep(retry_delay)
                            retry_count += 1
                            continue
                        else:
                            error_msg = f"API rate limit exceeded after {max_retries} retries."
                            error_msg += f"\nError details: {error_data.get('error', {}).get('message', 'Unknown error')}"
                            raise ValueError(error_msg)
                    except (requests.exceptions.RequestException, KeyError, AttributeError, ValueError) as exc:
                        if retry_count < max_retries:
                            print(f"Rate limit exceeded. Retrying in 20 seconds... (attempt {retry_count + 1}/{max_retries})")
                            time.sleep(20)
                            retry_count += 1
                            continue
                        else:
                            raise ValueError("API rate limit exceeded after maximum retries.") from exc
                
                # If successful, break out of retry loop
                if response.status_code == 200:
                    break
                elif response.status_code == 404:
                    # Model not found, try next model name
                    try:
                        error_data = response.json()
                        last_error = error_data.get('error', {}).get('message', f"Model {model_name} not found")
                    except (ValueError, KeyError):
                        last_error = f"Model {model_name} not found (404)"
                    break  # Break retry loop, try next model
                else:
                    # Other error, try next model or raise if last model
                    try:
                        error_data = response.json()
                        last_error = error_data.get('error', {}).get('message', f"Status {response.status_code}")
                    except (ValueError, KeyError):
                        last_error = f"Status {response.status_code}: {response.text[:200]}"
                    break  # Break retry loop, try next model
            
            # If we got a successful response, break out of model name loop
            if response and response.status_code == 200:
                break
        
        # If no model worked, raise error with details
        if not response or response.status_code != 200:
            error_msg = "Failed to generate image with any available model.\n"
            error_msg += f"Last error: {last_error}\n"
            error_msg += f"Tried models: {', '.join(model_names)}\n"
            error_msg += "Please check:\n"
            error_msg += "1. Your API key has access to image generation\n"
            error_msg += "2. The model names are correct for your API version\n"
            error_msg += "3. Your API key is valid and not expired"
            raise ValueError(error_msg)
        
        # Process successful response
        if response.status_code == 200:
            result = response.json()
            
            # Debug: Print response structure for troubleshooting
            debug_info = []
            if "candidates" in result and len(result["candidates"]) > 0:
                candidate = result["candidates"][0]
                debug_info.append(f"Candidate keys: {list(candidate.keys())}")
                if "content" in candidate:
                    debug_info.append(f"Content keys: {list(candidate['content'].keys())}")
                    if "parts" in candidate["content"]:
                        debug_info.append(f"Parts count: {len(candidate['content']['parts'])}")
                        for i, part in enumerate(candidate["content"]["parts"]):
                            debug_info.append(f"Part {i} keys: {list(part.keys())}")
                            if "text" in part:
                                text_preview = part["text"][:100] if len(part["text"]) > 100 else part["text"]
                                debug_info.append(f"Part {i} text preview: {text_preview}")
            
            # Extract image from response
            # Check for inlineData in candidates (Nano Banana returns images this way)
            if "candidates" in result and len(result["candidates"]) > 0:
                candidate = result["candidates"][0]
                if "content" in candidate and "parts" in candidate["content"]:
                    for part in candidate["content"]["parts"]:
                        # Check for inlineData with image (camelCase)
                        if "inlineData" in part:
                            inline_data = part["inlineData"]
                            mime_type = inline_data.get("mimeType", "")
                            if mime_type.startswith("image/"):
                                image_data = inline_data.get("data", "")
                                if image_data:
                                    try:
                                        image_bytes = base64.b64decode(image_data)
                                        image = Image.open(BytesIO(image_bytes))
                                        return image
                                    except Exception as e:
                                        raise ValueError(f"Failed to decode image data: {str(e)}") from e
                        
                        # Also check for inline_data (snake_case) - some APIs use this format
                        if "inline_data" in part:
                            inline_data = part["inline_data"]
                            mime_type = inline_data.get("mime_type", "")
                            if mime_type.startswith("image/"):
                                image_data = inline_data.get("data", "")
                                if image_data:
                                    try:
                                        image_bytes = base64.b64decode(image_data)
                                        image = Image.open(BytesIO(image_bytes))
                                        return image
                                    except Exception as e:
                                        raise ValueError(f"Failed to decode image data: {str(e)}") from e
            
            # If no image found, the model returned text instead of an image
            # This means we need to use a different approach for image generation
            error_msg = (
                "The API returned text instead of an image. "
                "The standard Gemini API models are text-only and don't generate images directly.\n\n"
                "For image generation with Nano Banana, you may need to:\n"
                "1. Use a different endpoint or model specifically for image generation\n"
                "2. Check if image generation requires a different API format\n"
                "3. Verify that your API key has access to image generation features\n\n"
                "Response details:\n" + "\n".join(debug_info) + "\n\n"
                "See: https://ai.google.dev/gemini-api/docs/image-generation"
            )
            raise ValueError(error_msg)


def generate_hero_image(
    product_name: str,
    product_description: str,
    campaign_message: str,
    provider: str = "gemini",
    aspect_ratio: Optional[str] = None,
    brand_colors: Optional[tuple[str, Optional[str]]] = None,
) -> tuple[Image.Image, str]:
    """
    Generate a hero image for a product using Google Nano Banana.
    
    Args:
        product_name: Name of the product
        product_description: Description of the product
        campaign_message: Campaign message for context
        provider: Image provider (currently only "gemini" supported)
        aspect_ratio: Optional aspect ratio hint for generation
        brand_colors: Optional tuple of (primary_color, secondary_color) hex codes
        
    Returns:
        Tuple of (PIL Image, provider_used)
    """
    if provider not in ("gemini", "auto"):
        raise ValueError(f"Provider '{provider}' not supported. Use 'gemini' or 'auto'.")
    
    # Build professional product photography prompt
    # Focus on the product itself without any text overlays
    prompt_parts = [
        f"Professional product photography of {product_name}.",
        f"{product_description}.",
        "High quality studio lighting, clean aesthetic.",
        "IMPORTANT: No text, no typography, no words, no letters anywhere in the image.",
        "Focus only on the product itself with hyper-realistic detail.",
    ]
    
    # Add campaign message as context for style/mood (but don't render text)
    if campaign_message:
        prompt_parts.append(f"Campaign context: {campaign_message} (this is for style reference only, do not include any text in the image).")
    
    # Add color guidance with better harmonization and no bleeding
    if brand_colors:
        primary_color, secondary_color = brand_colors
        prompt_parts.extend([
            f"Color palette: use {primary_color}"
            + (f" and {secondary_color}" if secondary_color else "")
            + " as accent colors that complement the product.",
            "Clean color separation with well-defined edges.",
            "No color bleeding or muddy color transitions.",
            "Colors should be vibrant and distinct with clear boundaries.",
            "Professional color grading with proper color isolation.",
        ])
    
    # Add background requirements
    prompt_parts.extend([
        "Clean, solid-colored or subtle gradient background.",
        "No white backgrounds, no gray backgrounds.",
        "Background should not overpower the product.",
        "Professional e-commerce product image style.",
        "Sharp focus on product details with crisp edges.",
        "No artifacts, no noise, high clarity.",
    ])
    
    # Detect if product has glass/transparent elements
    product_text = f"{product_name} {product_description}".lower()
    has_glass = any(term in product_text for term in ["glass", "can", "bottle", "container", "transparent", "sparkling"])
    
    # Add realistic material rendering and banner-friendly guidance
    prompt_parts.extend([
        "Realistic material rendering with natural lighting.",
        "Bright, even studio lighting with soft shadows.",
        "Professional product photography with high-key lighting to avoid dark areas.",
    ])
    
    # Add specific glass/transparent element guidance if detected
    if has_glass:
        prompt_parts.extend([
            "CRITICAL: Glass and transparent surfaces must be bright and light, never dark or black.",
            "Glass should appear clear, bright, and translucent with natural light passing through.",
            "Use bright highlights and reflections on glass surfaces - avoid any dark or black areas on glass.",
            "Glass containers should show bright, vibrant liquid colors inside, never dark or black liquid.",
            "If glass appears in the image, it must be illuminated from multiple angles to prevent dark shadows.",
            "Glass surfaces should have bright white highlights and light reflections, never dark patches.",
            "Transparent elements must be bright and airy, with light blue or light tinted appearance, never dark gray or black.",
            "Avoid any dark shadows, black patches, or dark areas on glass or transparent surfaces.",
            "Glass should look like it's in bright daylight with even illumination - no dark sides or black shadows.",
        ])
    else:
        prompt_parts.extend([
            "If product contains glass or transparent elements: use realistic transparent or translucent glass with natural light refraction.",
            "AVOID unnatural dark or black shades on glass - glass should be clear, translucent, or naturally tinted.",
            "Glass should have realistic highlights, reflections, and transparency.",
            "Liquid inside containers should be vibrant with natural coloring.",
            "No muddy, dark, or unnatural shadows on transparent surfaces.",
        ])
    
    # Add banner-friendly guidance
    prompt_parts.extend([
        "Reserve a breathable negative space near the top 20% of the frame with gentle gradients so copy banners can blend seamlessly.",
        "Ensure the top area transitions smoothly from background to subject for accessible text overlays.",
        "Avoid placing critical product details in the topmost region to keep campaign messaging readable.",
        "Maintain balanced contrast so accessibility-compliant text colors remain legible.",
    ])
    
    prompt = " ".join(prompt_parts)
    
    client = GeminiClient()
    image = client.generate_image(prompt, aspect_ratio=aspect_ratio)
    
    return image, "gemini"
