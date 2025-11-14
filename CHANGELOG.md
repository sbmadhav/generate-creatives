# Changelog

All notable changes to the Creative Automation Pipeline.

## [Unreleased]

### Fixed

#### 1. Campaign Message No Longer Overlaps Product Image (2025-11-14)

**Issue**: Campaign message text was positioned in the center of the image, overlapping the product.

**Solution**: Repositioned campaign message to a solid banner at the top of the image:
- Full-width banner with brand color background (high opacity ~94%)
- Positioned at top with proper padding
- Text is clearly separated from product image
- No visual interference with product
- Clean, professional layout

**Files Modified**:
- `campaign_pipeline/renderer.py` - Updated text positioning logic

**Visual Result**:
- Campaign message: Top banner with solid background
- Product image: Center, unobstructed
- Brand name: Bottom banner

---

#### 2. Improved Glass Material Rendering (2025-11-14)

**Issue**: AI-generated images sometimes showed unnatural dark or black shades on glass bottles and containers.

**Solution**: Enhanced image generation prompts with specific glass rendering guidance:
- Added realistic glass material requirements
- Emphasized transparent/translucent glass with natural light refraction
- Explicitly instructed to avoid unnatural dark shades on glass
- Added guidance for realistic highlights, reflections, and transparency
- Specified that liquids should have vibrant, natural coloring
- Prevented muddy or unnatural shadows on transparent surfaces

**Files Modified**:
- `campaign_pipeline/genai_providers.py` - Enhanced prompt generation with material rendering guidance

**Prompt Additions**:
```
- Realistic material rendering with natural lighting
- If product contains glass: use realistic transparent/translucent glass
- AVOID unnatural dark or black shades on glass
- Glass should have realistic highlights, reflections, and transparency
- Liquid inside containers should be vibrant with natural coloring
- No muddy, dark, or unnatural shadows on transparent surfaces
```

**Expected Result**: Future image generations will produce more photorealistic glass with:
- Clear, natural transparency
- Realistic light refraction
- Proper highlights and reflections
- Vibrant liquid colors
- No unnatural dark shading

---

## [Previous Changes]

### Added - Campaign Message Display (2025-11-14)

- Added campaign message text overlay to all generated creatives
- Text automatically wraps to fit canvas width
- Semi-transparent backgrounds for text readability
- Contrasting text color based on brand color

### Changed - Aspect Ratio Filling (2025-11-14)

- Changed image fitting mode from "contain" to "cover"
- Images now fill entire canvas without empty space
- Proper center-cropping when aspect ratios don't match
- All creatives (1:1, 9:16, 16:9) fully utilize their dimensions

### Initial Release

- Campaign brief processing (JSON format)
- Multiple product support
- GenAI image generation with Google Gemini
- Three aspect ratios: 1:1, 9:16, 16:9
- Asset reuse when available
- Brand compliance checks
- Legal compliance checks
- Comprehensive JSON reporting
- CLI interface
- Google ADK integration

---

## Notes

### Testing Recommendations

After these changes, regenerate campaigns to see improvements:

```bash
python main.py --brief examples/brief_example.json
```

### Future Considerations

1. **Text Positioning**: Consider making text position configurable (top/center/bottom)
2. **Glass Rendering**: Monitor AI output quality and refine prompts as needed
3. **Layout Templates**: Add multiple layout options for different campaign styles
4. **Material Detection**: Detect product type and optimize prompts accordingly
