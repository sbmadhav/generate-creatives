# Creative Automation Pipeline

A production-ready creative automation pipeline that transforms campaign briefs into brand-consistent social media creatives. Built with Python, Google ADK (Agent Development Kit), and Google Nano Banana.

## Overview

This pipeline demonstrates a realistic "creative factory" workflow:

- **Input**: Campaign brief JSON with brand guidelines, products, and messaging
- **Processing**: Reuses existing assets when available, generates new images with GenAI when needed
- **Output**: Brand-consistent creatives in multiple aspect ratios (1:1, 9:16, 16:9) with compliance checks
- **Interface**: ADK Web for interactive development (recommended)

## Key Features

- 🎨 **AI Image Generation**: Google Nano Banana for high-quality creative assets
- 📐 **Multi-Aspect Ratio Support**: 1:1, 9:16, 16:9
- 🏷️ **Brand Consistency**: Automatic logo overlay, brand color application
- ✅ **Compliance Checks**: Brand validation + legal term scanning
- 📊 **Detailed Reporting**: JSON reports with generation metadata and compliance status
- 🤖 **ADK Web Interface**: Interactive browser-based agent interface (recommended)

## Quick Start

### Prerequisites

- Python 3.10+
- Google Gemini API key

### Installation

```bash
# Clone the repository
git clone <repo-url>
cd creative-automation-adk

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys
```

### Environment Variables

Create a `.env` file with:

```bash
GEMINI_API_KEY=your_gemini_api_key_here
```

**Getting Google Gemini API Key:**

For detailed step-by-step instructions on obtaining your Gemini API key, see [GEMINI_SETUP.md](GEMINI_SETUP.md).

Quick steps:

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key" to generate a new key
4. Copy the API key and add it to your `.env` file

### Usage

#### ADK Web (Recommended)

ADK Web provides an interactive browser-based interface to work with the agent. This is the recommended way to use the creative automation pipeline.

**Prerequisites for ADK Web:**

1. Make sure you have the ADK installed and activated:

   ```bash
   # Activate your virtual environment
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   
   # Verify ADK is installed
   adk --version
   ```

2. Ensure you're in the project root directory (where `adk.yaml` is located)

**Starting ADK Web:**

```bash
# Make sure you're in the project directory
cd generate-creatives

# Activate virtual environment (if not already active)
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Start the ADK web server with explicit agent path (recommended)
adk web ./agent

# Alternative: Start from root (may require agent selection each time)
# adk web
```

**Note:** Using `adk web ./agent` explicitly specifies the agent directory and prevents the need to select an agent each time you start ADK Web.

This will:

1. Start a local web server (usually on `http://localhost:8000` or similar)
2. Display the server URL in the terminal
3. You can open the URL in your browser manually (or it may open automatically)

**Using ADK Web:**

Once the interface loads in your browser, you can:

1. **Chat with the agent** - Type natural language commands in the chat interface:
   - "Run the campaign pipeline for examples/brief_example.json"
   - "Generate creatives for the summer splash campaign"
   - "Process the campaign brief in examples/brief_example.json"

2. **View tool results** - The agent will show you:
   - Progress of the campaign generation
   - Summary statistics
   - Output directory location
   - **Image previews** - Thumbnail previews of all generated images embedded in the response
   - Any errors or warnings

3. **Access generated images** - The tool response includes:
   - **Image previews**: Base64-encoded thumbnails displayed directly in ADK Web
   - **File paths**: Full paths to all generated image files
   - **File URLs**: Clickable `file://` URLs to open full-size images
   - All images are also saved in the `output/` directory for easy access

**Stopping ADK Web:**

Press `Ctrl+C` in the terminal where `adk web` is running.

**Troubleshooting ADK Web:**

- **"adk: command not found"**:
  - Make sure your virtual environment is activated: `source venv/bin/activate`
  - Verify ADK is installed: `pip install google-adk`
  - Check installation: `adk --version`

- **Browser doesn't open**:
  - Check the terminal for the URL (usually `http://localhost:8000`) and open it manually
  - The URL will be displayed when you run `adk web`

- **Connection errors**:
  - Make sure no other service is using the same port
  - Try a different port: `adk web --port 8001`
  - On Windows, try: `adk web --no-reload`

- **Agent not found**:
  - Ensure you're in the project root directory where `adk.yaml` exists
  - Verify the `agent/` directory contains `agent.py` with `root_agent` defined
  - Check that `agent/__init__.py` exports `root_agent`

- **Multiple agents detected / Every folder treated as agent**:
  - The `.adkignore` file should prevent this by excluding non-agent directories
  - Make sure `.adkignore` is in the project root and includes directories like `venv/`, `output/`, `campaign_pipeline/`, etc.
  - Try running from the project root: `adk web ./agent/` to explicitly specify the agent directory
  - Verify only the `agent/` directory contains agent code (other directories should be in `.adkignore`)

- **Module import errors**:
  - Make sure all dependencies are installed: `pip install -r requirements.txt`
  - Verify your virtual environment is activated
  - Check that `GEMINI_API_KEY` is set in your `.env` file

- **Blank page in browser**:
  - Check browser console for errors (F12 → Console tab)
  - Try a different browser or incognito mode
  - Check the terminal for error messages

#### CLI Mode (Alternative)

For command-line usage, you can also run the pipeline directly:

```bash
# Run with default example brief
python main.py

# Run with custom brief
python main.py --brief examples/my_campaign.json

# Specify custom paths
python main.py --brief examples/brief_example.json --assets assets --output output
```

**Viewing the Output:**

After running, the CLI will show you:

- Summary statistics (products processed, assets generated, etc.)
- **Exact output directory path** where your images are saved
- List of all generated image files

Generated images are saved in:

```markdown
output/{campaign_id}/{product_id}/{aspect_ratio}/{filename}.png
```

**To open the output folder:**

- **macOS**: `open output/{campaign_id}`
- **Linux**: `xdg-open output/{campaign_id}`
- **Windows**: `explorer output\{campaign_id}`

Or simply navigate to the `output/` directory in your file explorer.

## Project Structure

```markdown
creative-automation-adk/
├── README.md
├── requirements.txt
├── .env.example
├── adk.yaml                    # ADK agent configuration
├── main.py                     # CLI entry point
│
├── campaign_pipeline/          # Core pipeline logic
│   ├── __init__.py
│   ├── models.py              # Pydantic models (CampaignBrief, Brand, Product)
│   ├── genai_providers.py     # Google Nano Banana wrapper
│   ├── assets.py              # Asset resolution (existing vs generated)
│   ├── layout.py              # Aspect ratio calculations
│   ├── renderer.py            # Image composition (Pillow)
│   ├── compliance.py          # Brand + legal checks
│   ├── pipeline.py            # End-to-end orchestration
│   └── reporting.py           # JSON report generation
│
├── agent/                      # ADK agent integration
│   ├── __init__.py
│   ├── agent.py               # Root agent definition
│   └── tools.py               # ADK tools (run_campaign)
│
├── assets/                     # Input assets
│   ├── brand/
│   │   └── aquafizz_logo.png
│   ├── lemon_spark/
│   │   └── base.png           # Optional product asset
│   └── berry_burst/
│       └── base.png
│
├── examples/
│   ├── brief_example.json          # Example campaign brief (beverage brand)
│   ├── brief_fashion_brand.json    # Fashion brand example
│   ├── brief_tech_product.json     # Tech product launch example
│   ├── brief_food_brand.json       # Food/health brand example
│   └── brief_minimal.json          # Minimal example (no logo)
│
└── output/                     # Generated creatives
    └── {campaign_id}/
        ├── report.json
        └── {product_id}/
            ├── 1x1/
            ├── 9x16/
            └── 16x9/
```

## Campaign Brief Schema

See the `examples/` directory for multiple campaign brief examples:

- **`brief_example.json`** - Beverage brand (AquaFizz) with multiple products
- **`brief_fashion_brand.json`** - Fashion brand (UrbanStyle) with clothing items
- **`brief_tech_product.json`** - Tech product launch (TechFlow) with electronics
- **`brief_food_brand.json`** - Food/health brand (FreshBites) with organic products
- **`brief_minimal.json`** - Minimal example without logo (SimpleBrand)

Key fields:

- `campaign_id`: Unique identifier
- `brand`: Name, colors, logo path
- `target_region` / `target_audience`: Campaign targeting
- `campaign_message`: Main message to overlay
- `products`: Array of products with optional `image_provider` ("gemini", "auto")
- `settings`: Aspect ratios, language, legal banned terms

## Output Structure

Each campaign run produces:

```markdown
output/{campaign_id}/
├── report.json                 # Summary with compliance status
└── {product_id}/
    ├── 1x1/
    │   └── {campaign_id}_{product_id}_1x1.png
    ├── 9x16/
    │   └── {campaign_id}_{product_id}_9x16.png
    └── 16x9/
        └── {campaign_id}_{product_id}_16x9.png
```

**Example Output:**

After running with the example brief, you'll find:

```markdown
output/summer_splash_2025/
├── report.json
├── lemon_spark/
│   ├── 1x1/summer_splash_2025_lemon_spark_1x1.png
│   ├── 9x16/summer_splash_2025_lemon_spark_9x16.png
│   └── 16x9/summer_splash_2025_lemon_spark_16x9.png
└── berry_burst/
    ├── 1x1/summer_splash_2025_berry_burst_1x1.png
    ├── 9x16/summer_splash_2025_berry_burst_9x16.png
    └── 16x9/summer_splash_2025_berry_burst_16x9.png
```

**Viewing Generated Images:**

1. **From Terminal (macOS/Linux):**

   ```bash
   # Open the output folder
   open output/summer_splash_2025
   
   # Or view a specific image
   open output/summer_splash_2025/lemon_spark/1x1/summer_splash_2025_lemon_spark_1x1.png
   ```

2. **From File Explorer:**
   - Navigate to the `output/` folder in your project directory
   - Open the campaign folder (e.g., `summer_splash_2025`)
   - Browse through product folders to see all generated images

3. **View Report:**

   ```bash
   # View the JSON report
   cat output/summer_splash_2025/report.json
   
   # Or open in a JSON viewer
   open output/summer_splash_2025/report.json
   ```

## Report JSON

The `report.json` includes:

- Brief summary
- Asset source breakdown (existing vs generated)
- Provider usage (Gemini)
- Brand check results
- Legal check flags
- Timestamps and counts

## Development

### Adding New Providers

Extend `campaign_pipeline/genai_providers.py` with new client classes and update the dispatcher.

### Customizing Layouts

Modify `campaign_pipeline/layout.py` and `renderer.py` to adjust canvas sizes, positioning, and styling.

### Extending Compliance

Add new checks in `campaign_pipeline/compliance.py` for additional brand or legal validations.

## Assumptions & Limitations

This POC was designed to be completable in 2-3 hours while demonstrating key concepts. The following assumptions and simplifications were made:

### Image Generation

- **Single Provider**: Currently only Google Gemini is integrated. The architecture supports multi-provider (designed for DALL-E, Adobe Firefly, etc.) but only Gemini is implemented.
- **1:1 Aspect Ratio Generation**: Generated images are square (1:1) and then resized/cropped for other aspect ratios. Production systems would generate natively in each aspect ratio.
- **English-Only Prompts**: Image generation prompts are English-only. Multilingual prompt generation is not implemented.
- **No Prompt Optimization**: Prompts are template-based. No A/B testing or learning from successful generations.

### Creative Composition

- **Simplified Rendering**: Current renderer produces transparent-background product images without text overlays or logo composition for aesthetic reasons (clean product focus).
- **No Template System**: Layouts are hardcoded. Production would use template libraries with multiple layout options.
- **Limited Typography**: Font handling is basic (system fonts only). Production needs custom brand fonts and advanced text layout.
- **No Animation Support**: Static images only. Video/GIF generation not supported.

### Brand Compliance

- **Simplified Checks**: Brand compliance checks verify logo presence and primary color usage through metadata, not deep image analysis.
- **No Visual AI Analysis**: No ML-based checks for logo visibility, color accuracy, or composition quality.
- **Basic Legal Scanning**: Keyword-based legal checks only. No NLP for context or intent analysis.
- **Manual Review Assumed**: System flags issues but assumes human review workflow exists downstream.

### Asset Management

- **Local File System**: Assets stored locally in `assets/` directory. No DAM (Digital Asset Management) integration.
- **No Version Control**: Asset versioning, approval tracking, and change history not implemented.
- **No Caching**: Generated images are not cached; each run regenerates. Production would cache by prompt hash.
- **Single Campaign at a Time**: No batch processing or parallel campaign execution.

### Workflow & Integration

- **No Approval Workflow**: Generated creatives go directly to output. No review/approval/feedback loop.
- **No User Management**: No authentication, authorization, or multi-user support.
- **No Adobe Integration**: Not integrated with Adobe Experience Cloud, Creative Cloud, Workfront, or AEM.
- **Local Execution Only**: Runs on developer machine. Not containerized or cloud-deployed.

### Performance & Scale

- **Synchronous Processing**: All operations are sequential. No async/parallel execution for multiple products.
- **No Rate Limiting Management**: Basic retry logic exists, but no sophisticated queue management for API limits.
- **Memory-Intensive**: Full images loaded into memory. Large campaigns could cause issues.
- **No Monitoring**: No metrics, logging to external systems, or alerting.

### Data & Analytics

- **Minimal Reporting**: Basic JSON reports only. No analytics dashboard or performance tracking.
- **No A/B Testing**: Cannot track which creatives perform best or iterate on successful patterns.
- **No Campaign Performance Link**: Generated assets not linked to downstream performance data (CTR, conversions).

---

## Future Enhancements & Production Roadmap

For detailed information about planned enhancements and the production roadmap, see [ROADMAP.md](ROADMAP.md).

---

## Key Design Decisions

Understanding the architectural choices made in this POC:

### Why Local-First Development?

- **Faster Iteration**: No deployment pipeline during POC development
- **Cost Control**: No cloud infrastructure costs during testing
- **Easier Debugging**: Direct file access, no network latency
- **Reproducibility**: Works offline, no external dependencies (except APIs)
- **Architecture Preserved**: Cloud-ready via containerization

### Why Pillow for Rendering?

- **Deterministic Output**: Pixel-perfect reproducibility across runs
- **Lightweight**: No heavy design tool dependencies
- **Controllable**: Precise layout control for compliance needs
- **Extensible**: Can be swapped for Adobe APIs in production

### Why Provider Abstraction?

- **Flexibility**: Easy to add Firefly, Midjourney, Stable Diffusion
- **Cost Optimization**: Route to cheapest provider meeting quality bar
- **Risk Mitigation**: No single-provider dependency
- **Quality Options**: Different models for different aesthetic needs

### Why ADK Integration?

- **Modern Agentic UX**: Natural language interface for non-technical users
- **Tool Composition**: Easy to add more tools (analytics, reporting, approval)
- **Developer Experience**: ADK Web provides excellent debugging/testing UI
- **Enterprise Alignment**: Google ADK is enterprise-ready, well-supported

---

## ROI & Business Impact

For detailed information about return on investment and business impact, see [ROI.md](ROI.md).

---

## Technical Debt & Known Issues

Being transparent about current technical debt:

1. **No Unit Tests**: Pipeline logic not covered by automated tests
2. **Hardcoded Dimensions**: Aspect ratios hardcoded, should be configurable
3. **Limited Error Messages**: Some error cases don't provide actionable guidance
4. **Memory Leaks**: Large image batches not optimized for memory usage
5. **Font Fallback**: Font handling could fail silently on some systems
6. **No Rate Limit Coordination**: Multiple products might hit rate limits unnecessarily
7. **Prompt Engineering**: Prompts are static, need optimization and testing
8. **Color Space**: No ICC profile handling, color accuracy not guaranteed

---

## License

See LICENSE file.

## Contributing

This is a demonstration project for the Adobe Forward Deployed Engineer interview.

For questions or feedback, please reach out via the contact information provided during the interview process.

To run in production, the following should be implemented first:

- Comprehensive test suite (unit, integration, e2e)
- Proper error handling and logging
- Security review and penetration testing
- Performance benchmarking and optimization
- User documentation and training materials
- Monitoring, alerting, and incident response procedures
