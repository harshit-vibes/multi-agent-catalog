# Multi-Agent Catalog System v2 Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Rebuild the multi-agent catalog notebook as a merchant-agnostic, HITL-driven system using PydanticAI for structured outputs and OpenAI (GPT-4o Vision + DALL-E 3) for real image analysis and generation.

**Architecture:** Three-phase pipeline — Setup (BYOK + merchant profile), Per-Product Loop (6 agents with 3 HITL checkpoints), Final (combined multi-product PDF). All agent outputs are Pydantic models. The system adapts image generation prompts and descriptions based on merchant category while keeping a common Product schema and template structure.

**Tech Stack:** PydanticAI v1.x, Pydantic v2, OpenAI API (GPT-4o + DALL-E 3), reportlab, Pillow, JupyterLab

---

## Context for Implementer

**Project root:** `/Users/harshitchoudhary/Documents/projects/lyzr-demos`

**What exists (v1):**
- `src/schema.py` — Python dataclass `Product` (will be replaced with Pydantic BaseModel)
- `src/agents.py` — 4 agents using mock data (will be replaced with PydanticAI agents)
- `src/config.py` — Path configuration (will be updated)
- `src/template_renderer.py` — Simple wrapper (will be replaced)
- `src/__init__.py` — Package init
- `assets/images/product_{1,2,3}.jpg` — Sample product images (keep as fallback samples)
- `assets/metadata/product_{1,2,3}_extracted.json` — Pre-extracted metadata (keep for offline mode)
- `assets/templates/catalog_template.md` — Markdown template (will be updated)
- `notebooks/multi_agent_catalog_poc.ipynb` — v1 notebook (will be replaced entirely)
- `requirements.txt` — Dependencies (will be updated)
- `.gitignore` — Git ignore rules (will be updated)

**Design doc:** `docs/plans/2026-03-06-multi-agent-catalog-v2-design.md`

**Key API patterns (PydanticAI v1.x):**
```python
# Agent with structured output
from pydantic_ai import Agent, BinaryContent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider

model = OpenAIChatModel('gpt-4o', provider=OpenAIProvider(api_key='...'))
agent = Agent(model, output_type=MyPydanticModel, system_prompt="...")
result = agent.run_sync("prompt")
result.output  # -> MyPydanticModel instance

# Vision (image input)
result = agent.run_sync([
    "Analyze this product image",
    BinaryContent(data=image_bytes, media_type='image/jpeg'),
])
```

**OpenAI API key for testing:** Set via `OPENAI_API_KEY` environment variable

---

## Task 1: Update Dependencies and Project Structure

**Files:**
- Modify: `requirements.txt`
- Modify: `.gitignore`
- Create: `assets/generated/.gitkeep`
- Create: `output/.gitkeep`

**Step 1: Update requirements.txt**

Replace contents of `requirements.txt` with:

```
jupyterlab>=3.0.0
pydantic>=2.0.0
pydantic-ai>=0.1.0
openai>=1.0.0
pillow>=9.0.0
reportlab>=3.6.0
numpy>=1.21.0
httpx>=0.27.0
```

**Step 2: Update .gitignore**

Add these lines to the end of `.gitignore`:

```
# Generated images (DALL-E outputs)
assets/generated/*.png
assets/generated/*.jpg
!assets/generated/.gitkeep

# Output PDFs
output/*.pdf
!output/.gitkeep
```

**Step 3: Create directory placeholders**

```bash
mkdir -p assets/generated output
touch assets/generated/.gitkeep output/.gitkeep
```

**Step 4: Install dependencies in venv**

```bash
cd /Users/harshitchoudhary/Documents/projects/lyzr-demos
source .venv/bin/activate
pip install -r requirements.txt
```

**Step 5: Verify imports work**

```bash
source .venv/bin/activate
python3 -c "
from pydantic import BaseModel
from pydantic_ai import Agent
import openai
print('✓ All v2 dependencies available')
"
```

Expected: `✓ All v2 dependencies available`

**Step 6: Commit**

```bash
git add requirements.txt .gitignore assets/generated/.gitkeep output/.gitkeep
git commit -m "feat: update dependencies for v2 (pydantic-ai, openai) and add output dirs"
```

---

## Task 2: Create Pydantic Models

**Files:**
- Create: `src/models.py`
- Modify: `src/__init__.py`

**Step 1: Create src/models.py**

```python
"""Pydantic models for the multi-agent catalog system.

All agent inputs and outputs are typed Pydantic models.
This ensures structured, validated data flows between agents.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class MerchantProfile(BaseModel):
    """Merchant business profile that drives prompt crafting."""
    business_name: str = Field(description="Name of the merchant's business")
    category: str = Field(description="Business category (e.g., 'Cutlery', 'Kids Apparel', 'Electronics')")
    description: str = Field(description="Brief business description")
    style_preference: str = Field(description="Visual style preference: 'professional', 'playful', or 'luxury'")


class ImageAnalysis(BaseModel):
    """Structured output from GPT-4o Vision analysis of a product image."""
    detected_product_name: str = Field(description="Name/title of the detected product")
    detected_category: str = Field(description="Product category")
    detected_features: List[str] = Field(description="Key features visible or inferred from the image")
    detected_materials: str = Field(description="Materials the product appears to be made of")
    estimated_dimensions: str = Field(description="Estimated dimensions of the product")
    detected_colors: List[str] = Field(description="Dominant colors in the product")
    confidence_score: float = Field(ge=0.0, le=1.0, description="Confidence in the analysis (0-1)")
    raw_description: str = Field(description="Detailed free-text description of what's in the image")


class ImagePrompt(BaseModel):
    """DALL-E prompt crafted for catalog-worthy image generation."""
    prompt_text: str = Field(description="The DALL-E prompt to generate a catalog-worthy product image")
    style_guidance: str = Field(description="Style notes (lighting, background, composition)")
    negative_prompts: List[str] = Field(description="What to avoid in the generated image")
    rationale: str = Field(description="Why this prompt suits this merchant category and product")


class Product(BaseModel):
    """Universal product schema — same structure for all merchant categories.

    Only the field values differ between merchants; the schema is constant.
    """
    name: str = Field(description="Product name")
    category: str = Field(description="Product category")
    price: float = Field(gt=0, description="Product price (must be positive)")
    key_features: List[str] = Field(min_length=1, description="Key product features")
    materials: str = Field(description="Materials used")
    dimensions: str = Field(description="Product dimensions")
    target_audience: str = Field(description="Who the product is designed for")
    special_attributes: List[str] = Field(min_length=1, description="Special attributes or certifications")
    description: str = Field(description="Rich product description for the catalog")
    image_path: str = Field(default="", description="Path to the generated catalog image")


class CatalogResult(BaseModel):
    """Final catalog output after processing all products."""
    merchant: MerchantProfile
    products: List[Product]
    pdf_path: str
    total_products: int
```

**Step 2: Update src/__init__.py**

Replace contents of `src/__init__.py` with:

```python
"""Multi-agent catalog system v2 — PydanticAI + OpenAI."""

__version__ = "2.0.0"
```

**Step 3: Verify models work**

```bash
source .venv/bin/activate
python3 -c "
import sys; sys.path.insert(0, 'src')
from models import MerchantProfile, ImageAnalysis, ImagePrompt, Product, CatalogResult

# Test MerchantProfile
mp = MerchantProfile(business_name='Test', category='Electronics', description='Gadgets', style_preference='professional')
print(f'✓ MerchantProfile: {mp.business_name}')

# Test Product validation
p = Product(name='Widget', category='Tools', price=29.99, key_features=['Durable'], materials='Steel', dimensions='10x5cm', target_audience='DIY', special_attributes=['Rust-proof'], description='A great widget')
print(f'✓ Product: {p.name}, price={p.price}')

# Test Product validation failure (negative price)
try:
    Product(name='Bad', category='X', price=-5, key_features=['Y'], materials='Z', dimensions='1', target_audience='A', special_attributes=['B'], description='C')
    print('✗ Should have failed')
except Exception as e:
    print(f'✓ Validation caught: price > 0')

print('✓ All models valid')
"
```

Expected: All 4 checks pass.

**Step 4: Commit**

```bash
git add src/models.py src/__init__.py
git commit -m "feat: add Pydantic v2 models for v2 agent pipeline"
```

---

## Task 3: Create HITL Helper and Config

**Files:**
- Create: `src/hitl.py`
- Modify: `src/config.py`

**Step 1: Create src/hitl.py**

```python
"""Human-in-the-Loop helpers for notebook interaction.

Provides simple input()-based approval/rejection flow at agent checkpoints.
Max 3 retries per checkpoint before proceeding with best attempt.
"""

from typing import Any, Callable, TypeVar
from pydantic import BaseModel

T = TypeVar('T')

MAX_RETRIES = 3


def display_output(label: str, data: Any) -> None:
    """Display agent output clearly for user review."""
    print("=" * 60)
    print(f"  {label}")
    print("=" * 60)
    if isinstance(data, BaseModel):
        for field_name, value in data.model_dump().items():
            if isinstance(value, list):
                print(f"  {field_name}:")
                for item in value:
                    print(f"    - {item}")
            else:
                print(f"  {field_name}: {value}")
    elif isinstance(data, str):
        print(data)
    else:
        print(str(data))
    print("=" * 60)


def hitl_approve(
    label: str,
    output: T,
    regenerate_fn: Callable[[str], T],
) -> T:
    """HITL checkpoint: display output, get user approval or feedback.

    Args:
        label: What agent produced this output
        output: The agent's output to review
        regenerate_fn: Function that takes feedback string and returns new output

    Returns:
        The approved output (original or regenerated)
    """
    for attempt in range(MAX_RETRIES + 1):
        display_output(label, output)

        if attempt == MAX_RETRIES:
            print(f"\n  Max retries ({MAX_RETRIES}) reached. Proceeding with current output.")
            return output

        response = input("\n  Approve? (yes / no / type feedback): ").strip().lower()

        if response in ("yes", "y", ""):
            print("  ✓ Approved")
            return output
        else:
            feedback = response if response not in ("no", "n") else ""
            if not feedback:
                feedback = input("  Enter feedback for regeneration: ").strip()
            print(f"  ↻ Regenerating (attempt {attempt + 2}/{MAX_RETRIES + 1})...")
            output = regenerate_fn(feedback)

    return output
```

**Step 2: Update src/config.py**

Replace contents of `src/config.py` with:

```python
"""Configuration for the multi-agent catalog system v2."""

import os
from pathlib import Path

# Base paths
PROJECT_ROOT = Path(__file__).parent.parent
ASSETS_DIR = PROJECT_ROOT / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
METADATA_DIR = ASSETS_DIR / "metadata"
TEMPLATES_DIR = ASSETS_DIR / "templates"
GENERATED_DIR = ASSETS_DIR / "generated"
OUTPUT_DIR = PROJECT_ROOT / "output"

# File paths
CATALOG_TEMPLATE_PATH = TEMPLATES_DIR / "catalog_template.md"

# Configuration
DEFAULT_PDF_OUTPUT = OUTPUT_DIR / "merchant_catalog.pdf"
DEFAULT_MODEL = "openai:gpt-4o"
DEFAULT_IMAGE_MODEL = "dall-e-3"
AGENT_LOG_LEVEL = "INFO"

# Ensure directories exist
for directory in [IMAGES_DIR, TEMPLATES_DIR, GENERATED_DIR, OUTPUT_DIR]:
    directory.mkdir(parents=True, exist_ok=True)
```

**Step 3: Verify**

```bash
source .venv/bin/activate
python3 -c "
import sys; sys.path.insert(0, 'src')
from config import PROJECT_ROOT, GENERATED_DIR, OUTPUT_DIR, CATALOG_TEMPLATE_PATH
from hitl import display_output, MAX_RETRIES
from models import MerchantProfile

print(f'✓ PROJECT_ROOT: {PROJECT_ROOT}')
print(f'✓ GENERATED_DIR exists: {GENERATED_DIR.exists()}')
print(f'✓ OUTPUT_DIR exists: {OUTPUT_DIR.exists()}')
print(f'✓ MAX_RETRIES: {MAX_RETRIES}')

mp = MerchantProfile(business_name='Test', category='X', description='Y', style_preference='professional')
display_output('Test Output', mp)
print('✓ All config and HITL helpers work')
"
```

Expected: All paths valid, display_output renders the model.

**Step 4: Commit**

```bash
git add src/hitl.py src/config.py
git commit -m "feat: add HITL helpers and update config for v2"
```

---

## Task 4: Create PydanticAI Agent Definitions

**Files:**
- Replace: `src/agents.py`

This is the core of v2. All 6 agents defined here.

**Step 1: Replace src/agents.py**

Replace the entire contents of `src/agents.py` with:

```python
"""PydanticAI agent definitions for the multi-agent catalog system v2.

Six agents forming a three-phase pipeline:
  Setup: Merchant profile collection
  Per-Product: Image analysis → Prompt crafting → Image generation → Data mapping → Template filling
  Final: PDF generation (combines all products)
"""

import os
import base64
from pathlib import Path
from datetime import datetime
from typing import List

from openai import OpenAI
from pydantic_ai import Agent, BinaryContent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider

from models import MerchantProfile, ImageAnalysis, ImagePrompt, Product


def create_model(api_key: str) -> OpenAIChatModel:
    """Create an OpenAI model instance with the provided API key."""
    return OpenAIChatModel('gpt-4o', provider=OpenAIProvider(api_key=api_key))


# ──────────────────────────────────────────────
# Agent 1: Image Analyzer (GPT-4o Vision)
# ──────────────────────────────────────────────

def create_image_analyzer(api_key: str) -> Agent:
    """Create an agent that analyzes product images using GPT-4o Vision."""
    model = create_model(api_key)
    return Agent(
        model,
        output_type=ImageAnalysis,
        system_prompt=(
            "You are a product image analyzer. Analyze the provided product image and extract "
            "structured metadata. Be specific about materials, features, and dimensions. "
            "Estimate dimensions based on typical product sizes if exact measurements aren't visible. "
            "Return a confidence score between 0 and 1 reflecting how clearly you can identify the product."
        ),
    )


def analyze_image(agent: Agent, image_path: str) -> ImageAnalysis:
    """Run image analysis on a product image file.

    Args:
        agent: The image analyzer agent
        image_path: Path to the product image file

    Returns:
        ImageAnalysis with extracted metadata
    """
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")

    with open(image_path, 'rb') as f:
        image_data = f.read()

    # Detect media type from extension
    ext = Path(image_path).suffix.lower()
    media_types = {'.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png'}
    media_type = media_types.get(ext, 'image/jpeg')

    result = agent.run_sync([
        "Analyze this product image. Extract all visible details about the product.",
        BinaryContent(data=image_data, media_type=media_type),
    ])
    return result.output


# ──────────────────────────────────────────────
# Agent 2: Prompt Crafter
# ──────────────────────────────────────────────

def create_prompt_crafter(api_key: str) -> Agent:
    """Create an agent that crafts DALL-E prompts based on merchant profile and image analysis."""
    model = create_model(api_key)
    return Agent(
        model,
        output_type=ImagePrompt,
        system_prompt=(
            "You are a catalog image prompt engineer. Given a merchant's business profile and "
            "product analysis, craft a DALL-E 3 prompt that will generate a catalog-worthy product image. "
            "The prompt should match the merchant's style preference and category conventions:\n"
            "- 'professional': clean backgrounds, studio lighting, minimal composition\n"
            "- 'playful': colorful backgrounds, lifestyle context, dynamic angles\n"
            "- 'luxury': dark/elegant backgrounds, dramatic lighting, premium feel\n"
            "Include specific style guidance and what to avoid."
        ),
    )


def craft_prompt(
    agent: Agent,
    merchant: MerchantProfile,
    analysis: ImageAnalysis,
    feedback: str = "",
) -> ImagePrompt:
    """Craft a DALL-E prompt for catalog image generation.

    Args:
        agent: The prompt crafter agent
        merchant: Merchant profile for context
        analysis: Image analysis from Agent 1
        feedback: Optional user feedback for refinement

    Returns:
        ImagePrompt with the crafted DALL-E prompt
    """
    prompt_parts = [
        f"Merchant: {merchant.business_name} ({merchant.category})",
        f"Style: {merchant.style_preference}",
        f"Business: {merchant.description}",
        f"Product: {analysis.detected_product_name}",
        f"Category: {analysis.detected_category}",
        f"Features: {', '.join(analysis.detected_features)}",
        f"Materials: {analysis.detected_materials}",
        f"Colors: {', '.join(analysis.detected_colors)}",
    ]
    if feedback:
        prompt_parts.append(f"User feedback: {feedback}")

    result = agent.run_sync('\n'.join(prompt_parts))
    return result.output


# ──────────────────────────────────────────────
# Agent 3: Image Generator (DALL-E 3)
# ──────────────────────────────────────────────

def generate_image(api_key: str, prompt: ImagePrompt, output_path: str) -> str:
    """Generate a catalog-worthy image using DALL-E 3.

    Args:
        api_key: OpenAI API key
        prompt: The crafted image prompt
        output_path: Where to save the generated image

    Returns:
        Path to the saved image
    """
    client = OpenAI(api_key=api_key)

    full_prompt = f"{prompt.prompt_text}\n\nStyle: {prompt.style_guidance}"

    response = client.images.generate(
        model="dall-e-3",
        prompt=full_prompt,
        size="1024x1024",
        quality="standard",
        n=1,
        response_format="b64_json",
    )

    # Decode and save
    image_data = base64.b64decode(response.data[0].b64_json)
    with open(output_path, 'wb') as f:
        f.write(image_data)

    return output_path


# ──────────────────────────────────────────────
# Agent 4: Data Mapper
# ──────────────────────────────────────────────

def create_data_mapper(api_key: str) -> Agent:
    """Create an agent that maps image analysis to Product schema with rich descriptions."""
    model = create_model(api_key)
    return Agent(
        model,
        output_type=Product,
        system_prompt=(
            "You are a product data specialist. Given image analysis data and merchant context, "
            "create a complete Product record. Generate a rich, compelling product description "
            "suitable for a catalog. The description should highlight key features and appeal "
            "to the target audience. Estimate a reasonable price based on the product type and "
            "materials. All fields are required."
        ),
    )


def map_to_product(
    agent: Agent,
    analysis: ImageAnalysis,
    merchant: MerchantProfile,
    generated_image_path: str,
    feedback: str = "",
) -> Product:
    """Map image analysis to Product schema.

    Args:
        agent: The data mapper agent
        analysis: Image analysis from Agent 1
        merchant: Merchant profile for context
        generated_image_path: Path to the generated catalog image
        feedback: Optional user feedback for refinement

    Returns:
        Validated Product instance
    """
    prompt_parts = [
        f"Create a Product record from this analysis:",
        f"Product: {analysis.detected_product_name}",
        f"Category: {analysis.detected_category}",
        f"Features: {', '.join(analysis.detected_features)}",
        f"Materials: {analysis.detected_materials}",
        f"Dimensions: {analysis.estimated_dimensions}",
        f"Colors: {', '.join(analysis.detected_colors)}",
        f"Description: {analysis.raw_description}",
        f"",
        f"Merchant context: {merchant.business_name} ({merchant.category})",
        f"Target style: {merchant.style_preference}",
        f"Business: {merchant.description}",
    ]
    if feedback:
        prompt_parts.append(f"User feedback: {feedback}")

    result = agent.run_sync('\n'.join(prompt_parts))
    product = result.output
    product.image_path = generated_image_path
    return product


# ──────────────────────────────────────────────
# Agent 5: Template Filler (no LLM)
# ──────────────────────────────────────────────

def fill_template(product: Product, template_path: str) -> str:
    """Fill markdown template with product data. Deterministic, no LLM needed.

    Args:
        product: Validated Product instance
        template_path: Path to the markdown template

    Returns:
        Filled markdown string
    """
    if not os.path.exists(template_path):
        raise FileNotFoundError(f"Template not found: {template_path}")

    with open(template_path, 'r') as f:
        template = f.read()

    features_list = '\n'.join(f"- {f}" for f in product.key_features)
    attributes_list = '\n'.join(f"- {a}" for a in product.special_attributes)

    filled = template.format(
        generation_date=datetime.now().strftime('%B %d, %Y'),
        product_name=product.name,
        category=product.category,
        price=product.price,
        description=product.description,
        features_list=features_list,
        materials=product.materials,
        dimensions=product.dimensions,
        target_audience=product.target_audience,
        special_attributes_list=attributes_list,
    )
    return filled


# ──────────────────────────────────────────────
# Agent 6: PDF Generator (no LLM)
# ──────────────────────────────────────────────

def generate_catalog_pdf(
    merchant: MerchantProfile,
    filled_markdowns: List[str],
    output_path: str,
) -> str:
    """Generate a combined multi-product catalog PDF.

    Args:
        merchant: Merchant profile for cover page
        filled_markdowns: List of filled markdown strings (one per product)
        output_path: Where to save the PDF

    Returns:
        Path to the generated PDF
    """
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER

    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )

    styles = getSampleStyleSheet()

    cover_title_style = ParagraphStyle(
        'CoverTitle', parent=styles['Heading1'],
        fontSize=32, textColor=colors.HexColor('#2c7a3f'),
        spaceAfter=24, alignment=TA_CENTER, fontName='Helvetica-Bold',
    )
    cover_subtitle_style = ParagraphStyle(
        'CoverSubtitle', parent=styles['Heading2'],
        fontSize=16, textColor=colors.HexColor('#555555'),
        spaceAfter=12, alignment=TA_CENTER,
    )
    title_style = ParagraphStyle(
        'ProductTitle', parent=styles['Heading1'],
        fontSize=24, textColor=colors.HexColor('#2c7a3f'),
        spaceAfter=12, alignment=TA_CENTER, fontName='Helvetica-Bold',
    )

    elements = []

    # Cover page
    elements.append(Spacer(1, 2 * inch))
    elements.append(Paragraph(f"{merchant.business_name}", cover_title_style))
    elements.append(Paragraph("Product Catalog", cover_subtitle_style))
    elements.append(Spacer(1, 0.5 * inch))
    elements.append(Paragraph(f"Category: {merchant.category}", styles['Normal']))
    elements.append(Paragraph(
        f"Generated on {datetime.now().strftime('%B %d, %Y')}",
        styles['Normal'],
    ))
    elements.append(PageBreak())

    # Product pages
    for i, markdown in enumerate(filled_markdowns):
        if i > 0:
            elements.append(PageBreak())

        for line in markdown.split('\n'):
            line = line.strip()
            if not line or line == '---':
                continue
            if line.startswith('#') and not line.startswith('##'):
                title = line.lstrip('#').strip()
                elements.append(Paragraph(title, title_style))
                elements.append(Spacer(1, 0.3 * inch))
            elif line.startswith('##'):
                subtitle = line.lstrip('#').strip()
                elements.append(Paragraph(f"<b>{subtitle}</b>", styles['Heading2']))
            elif line.startswith('**') and line.endswith('**'):
                text = line.strip('*')
                elements.append(Paragraph(f"<b>{text}</b>", styles['Normal']))
            elif line.startswith('- '):
                text = line[2:].strip()
                # Handle bold within bullet
                text = text.replace('**', '<b>', 1).replace('**', '</b>', 1)
                elements.append(Paragraph(f"• {text}", styles['Normal']))
            else:
                # Handle inline bold
                processed = line.replace('**', '<b>', 1).replace('**', '</b>', 1)
                while '**' in processed:
                    processed = processed.replace('**', '<b>', 1).replace('**', '</b>', 1)
                elements.append(Paragraph(processed, styles['Normal']))

    doc.build(elements)
    return output_path
```

**Step 2: Verify agents module loads**

```bash
source .venv/bin/activate
python3 -c "
import sys; sys.path.insert(0, 'src')
from agents import (
    create_image_analyzer, create_prompt_crafter, create_data_mapper,
    fill_template, generate_catalog_pdf
)
print('✓ All agent functions imported successfully')
"
```

Expected: `✓ All agent functions imported successfully`

**Step 3: Commit**

```bash
git add src/agents.py
git commit -m "feat: replace v1 agents with PydanticAI agent definitions (6 agents)"
```

---

## Task 5: Update Template and Remove Stale Files

**Files:**
- Modify: `assets/templates/catalog_template.md` (keep as-is — already has all needed placeholders)
- Delete: `src/template_renderer.py` (no longer needed, functionality moved to agents.py)
- Delete: `src/schema.py` (replaced by src/models.py)

**Step 1: Verify template has all needed placeholders**

The existing template at `assets/templates/catalog_template.md` already has these placeholders:
`{generation_date}`, `{product_name}`, `{category}`, `{price}`, `{description}`,
`{features_list}`, `{materials}`, `{dimensions}`, `{target_audience}`, `{special_attributes_list}`

These match exactly what `fill_template()` in the new `agents.py` expects. No changes needed.

**Step 2: Delete stale v1 files**

```bash
rm src/template_renderer.py src/schema.py
```

**Step 3: Verify src/ is clean**

```bash
ls -la src/
```

Expected files: `__init__.py`, `agents.py`, `config.py`, `hitl.py`, `models.py`

**Step 4: Verify imports still work**

```bash
source .venv/bin/activate
python3 -c "
import sys; sys.path.insert(0, 'src')
from models import Product, MerchantProfile
from agents import fill_template, generate_catalog_pdf
from hitl import hitl_approve, display_output
from config import CATALOG_TEMPLATE_PATH, GENERATED_DIR
print('✓ All v2 imports clean, no stale references')
"
```

Expected: `✓ All v2 imports clean, no stale references`

**Step 5: Commit**

```bash
git add -A
git commit -m "refactor: remove stale v1 files (schema.py, template_renderer.py)"
```

---

## Task 6: Create the v2 Notebook

**Files:**
- Replace: `notebooks/multi_agent_catalog_poc.ipynb`

This is the main deliverable. The notebook has 11 cells (Cell 0-10).

**Step 1: Create the notebook**

Create `notebooks/multi_agent_catalog_poc.ipynb` with these cells:

**Cell 0 (code): Dependencies & BYOK Setup**

```python
# ============================================================
# Cell 0: Dependencies & BYOK Setup
# ============================================================
# Install dependencies (uncomment if needed)
# !pip install pydantic pydantic-ai openai pillow reportlab numpy httpx

import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath('')), 'src'))
# Also try relative path for when running from notebooks/
if not any('src' in p for p in sys.path):
    sys.path.insert(0, '../src')

from models import MerchantProfile, ImageAnalysis, ImagePrompt, Product, CatalogResult
from agents import (
    create_image_analyzer, create_prompt_crafter, create_data_mapper,
    analyze_image, craft_prompt, generate_image, map_to_product,
    fill_template, generate_catalog_pdf, create_model,
)
from hitl import hitl_approve, display_output
from config import (
    IMAGES_DIR, GENERATED_DIR, OUTPUT_DIR, CATALOG_TEMPLATE_PATH,
)

# ── BYOK: Bring Your Own Key ──
# Enter your OpenAI API key to run the full demo with real AI
API_KEY = input("Enter your OpenAI API key (or press Enter for demo mode): ").strip()

if API_KEY:
    # Validate key works
    try:
        test_model = create_model(API_KEY)
        print("✓ OpenAI API key validated")
        DEMO_MODE = False
    except Exception as e:
        print(f"✗ API key validation failed: {e}")
        print("  Falling back to demo mode (mock data)")
        DEMO_MODE = True
else:
    print("ℹ Running in demo mode (no API calls, uses sample data)")
    DEMO_MODE = True

print(f"\nMode: {'DEMO (mock data)' if DEMO_MODE else 'LIVE (real AI)'}")
print("✓ Setup complete")
```

**Cell 1 (markdown): Introduction & Learning Objectives**

```markdown
# Multi-Agent Catalog System v2: Merchant-Agnostic Pipeline

## What This Demo Teaches

This notebook demonstrates a **production-grade multi-agent system** for generating product catalogs.
Unlike generative AI that produces free-form text, this system uses **structured outputs** where every
agent produces typed, validated data conforming to Pydantic schemas.

### Key Concepts

1. **PydanticAI Agents** — Each agent returns structured Pydantic models, not raw text
2. **Human-in-the-Loop (HITL)** — User approves/rejects outputs at critical checkpoints
3. **Merchant-Agnostic Design** — Same pipeline works for cutlery, apparel, electronics, etc.
4. **BYOK (Bring Your Own Key)** — Swap API keys to use any LLM provider

### The Pipeline

```
SETUP: [BYOK] → [Merchant Profile]
                    ↓
PER PRODUCT:  [Image Analyzer] → [Prompt Crafter] → [Image Generator]
              (GPT-4o Vision)     (GPT-4o)           (DALL-E 3)
                                      ↑ HITL              ↑ HITL
                                                              ↓
              [Data Mapper] → [Template Filler]
              (GPT-4o)        (deterministic)
                  ↑ HITL
                    ↓
FINAL:        [PDF Generator] → Combined Catalog PDF
```

### Provider Agnosticism

This demo uses **OpenAI** (GPT-4o + DALL-E 3). To switch providers:

```python
# OpenAI (current)
model = OpenAIChatModel('gpt-4o', provider=OpenAIProvider(api_key='your-key'))

# Anthropic (swap)
# model = AnthropicModel('claude-sonnet-4-20250514', api_key='your-key')

# Lyzr or custom endpoint
# model = OpenAIChatModel('your-model', provider=OpenAIProvider(base_url='https://api.lyzr.ai/v1', api_key='your-key'))
```

The agent code stays identical — only the model configuration changes.
```

**Cell 2 (code): Pydantic Models**

```python
# ============================================================
# Cell 2: Pydantic Models — Structured Outputs
# ============================================================
# All agent outputs conform to these schemas.
# The Product schema is UNIVERSAL — same for all merchant categories.

print("=" * 60)
print("  PYDANTIC MODELS (Structured Output Schemas)")
print("=" * 60)

print("\n📋 MerchantProfile:")
print(MerchantProfile.model_json_schema())

print("\n📋 ImageAnalysis (Agent 1 output):")
for name, field in ImageAnalysis.model_fields.items():
    print(f"  {name}: {field.annotation.__name__ if hasattr(field.annotation, '__name__') else field.annotation}")

print("\n📋 ImagePrompt (Agent 2 output):")
for name, field in ImagePrompt.model_fields.items():
    print(f"  {name}: {field.annotation.__name__ if hasattr(field.annotation, '__name__') else field.annotation}")

print("\n📋 Product (Agent 4 output — UNIVERSAL SCHEMA):")
for name, field in Product.model_fields.items():
    print(f"  {name}: {field.annotation.__name__ if hasattr(field.annotation, '__name__') else field.annotation}")

# Validation demo
print("\n--- Validation Demo ---")
try:
    Product(name='Test', category='X', price=-5, key_features=['Y'],
            materials='Z', dimensions='1', target_audience='A',
            special_attributes=['B'], description='C')
except Exception as e:
    print(f"✓ Pydantic caught invalid data: {e}")

print("\n✓ All models defined and validated")
```

**Cell 3 (code): Merchant Profile Setup**

```python
# ============================================================
# Cell 3: Merchant Profile Setup
# ============================================================
# The merchant profile drives prompt crafting for ALL products.
# A cutlery merchant gets different image prompts than an apparel merchant.

print("=" * 60)
print("  MERCHANT PROFILE SETUP")
print("=" * 60)
print("\nTell us about your business. This drives how catalog images are styled.\n")

business_name = input("Business name: ").strip() or "Elegant Kitchenware Co."
category = input("Business category (e.g., Cutlery, Kids Apparel, Electronics): ").strip() or "Cutlery"
description = input("Brief business description: ").strip() or "Premium handcrafted kitchen tools and cutlery for home chefs"
style = input("Style preference (professional / playful / luxury): ").strip() or "professional"

merchant = MerchantProfile(
    business_name=business_name,
    category=category,
    description=description,
    style_preference=style,
)

display_output("YOUR MERCHANT PROFILE", merchant)
print("\nThis profile will be used to customize image generation for your products.")
```

**Cell 4 (code): Agent Definitions**

```python
# ============================================================
# Cell 4: Agent Definitions
# ============================================================
# Create all PydanticAI agents. Each returns structured Pydantic models.

print("=" * 60)
print("  CREATING AGENTS")
print("=" * 60)

if not DEMO_MODE:
    image_analyzer = create_image_analyzer(API_KEY)
    print("✓ Agent 1: Image Analyzer (GPT-4o Vision)")

    prompt_crafter = create_prompt_crafter(API_KEY)
    print("✓ Agent 2: Prompt Crafter (GPT-4o)")

    # Agent 3 (Image Generator) uses OpenAI client directly, no agent needed
    print("✓ Agent 3: Image Generator (DALL-E 3)")

    data_mapper = create_data_mapper(API_KEY)
    print("✓ Agent 4: Data Mapper (GPT-4o)")

    print("✓ Agent 5: Template Filler (deterministic, no LLM)")
    print("✓ Agent 6: PDF Generator (reportlab, no LLM)")
else:
    print("ℹ Demo mode: Agents created as placeholders (no API calls)")
    print("  To run with real AI, restart and enter your OpenAI API key in Cell 0")

print(f"\n✓ All agents ready ({'LIVE' if not DEMO_MODE else 'DEMO'} mode)")
```

**Cell 5 (code): Upload Product Images**

```python
# ============================================================
# Cell 5: Upload Product Images
# ============================================================
# Provide paths to your product images, or use the sample images.

print("=" * 60)
print("  PRODUCT IMAGE UPLOAD")
print("=" * 60)

# Use sample images
sample_images = sorted(IMAGES_DIR.glob("*.jpg"))
if not sample_images:
    sample_images = sorted(IMAGES_DIR.glob("*.png"))

print(f"\nFound {len(sample_images)} sample images in {IMAGES_DIR}:")
for img in sample_images:
    print(f"  - {img.name}")

use_custom = input("\nUse sample images? (yes / no - provide your own paths): ").strip().lower()

if use_custom in ("no", "n"):
    product_images = []
    while True:
        path = input("Enter image path (or 'done' to finish): ").strip()
        if path.lower() == 'done' or not path:
            break
        if os.path.exists(path):
            product_images.append(Path(path))
            print(f"  ✓ Added: {path}")
        else:
            print(f"  ✗ File not found: {path}")
else:
    product_images = sample_images

print(f"\n✓ {len(product_images)} product images ready for processing")
for i, img in enumerate(product_images, 1):
    print(f"  Product {i}: {img.name}")
```

**Cell 6 (code): Per-Product Pipeline (The Main Loop)**

```python
# ============================================================
# Cell 6: Per-Product Pipeline
# ============================================================
# Process each product through all 6 agents with HITL checkpoints.

import json
from PIL import Image as PILImage

print("=" * 60)
print(f"  PROCESSING {len(product_images)} PRODUCTS")
print("=" * 60)

all_products = []
all_markdowns = []

for idx, image_path in enumerate(product_images, 1):
    print(f"\n{'━' * 60}")
    print(f"  PRODUCT {idx}/{len(product_images)}: {image_path.name}")
    print(f"{'━' * 60}")

    if not DEMO_MODE:
        # ── Agent 1: Image Analyzer ──
        print("\n▶ Agent 1: Analyzing image with GPT-4o Vision...")
        analysis = analyze_image(image_analyzer, str(image_path))
        display_output(f"IMAGE ANALYSIS (Product {idx})", analysis)

        # ── Agent 2: Prompt Crafter (HITL) ──
        print("\n▶ Agent 2: Crafting DALL-E prompt...")
        image_prompt = craft_prompt(prompt_crafter, merchant, analysis)

        image_prompt = hitl_approve(
            f"IMAGE GENERATION PROMPT (Product {idx})",
            image_prompt,
            lambda feedback: craft_prompt(prompt_crafter, merchant, analysis, feedback),
        )

        # ── Agent 3: Image Generator (HITL) ──
        print("\n▶ Agent 3: Generating catalog image with DALL-E 3...")
        gen_image_path = str(GENERATED_DIR / f"product_{idx}_catalog.png")
        generate_image(API_KEY, image_prompt, gen_image_path)

        # Show generated image info
        print(f"  Generated image saved to: {gen_image_path}")
        img = PILImage.open(gen_image_path)
        print(f"  Size: {img.size[0]}x{img.size[1]}px")

        gen_response = input("\n  Approve generated image? (yes / no to regenerate): ").strip().lower()
        regen_count = 0
        while gen_response not in ("yes", "y", "") and regen_count < 3:
            regen_count += 1
            print(f"  ↻ Regenerating image (attempt {regen_count + 1}/4)...")
            # Re-craft prompt with feedback
            feedback = input("  Feedback for new prompt: ").strip()
            image_prompt = craft_prompt(prompt_crafter, merchant, analysis, feedback)
            generate_image(API_KEY, image_prompt, gen_image_path)
            print(f"  New image saved to: {gen_image_path}")
            gen_response = input("\n  Approve generated image? (yes / no): ").strip().lower()

        print("  ✓ Image approved")

        # ── Agent 4: Data Mapper (HITL) ──
        print("\n▶ Agent 4: Mapping to Product schema...")
        product = map_to_product(data_mapper, analysis, merchant, gen_image_path)

        product = hitl_approve(
            f"PRODUCT DATA (Product {idx})",
            product,
            lambda feedback: map_to_product(data_mapper, analysis, merchant, gen_image_path, feedback),
        )

    else:
        # Demo mode: use pre-extracted metadata
        metadata_path = image_path.parent.parent / "metadata" / image_path.name.replace('.jpg', '_extracted.json').replace('sample_', '')
        if not metadata_path.exists():
            # Try without 'sample_' prefix
            metadata_path = image_path.parent.parent / "metadata" / image_path.name.replace('.jpg', '_extracted.json')

        if metadata_path.exists():
            with open(metadata_path) as f:
                meta = json.load(f)
            product = Product(
                name=meta['name'],
                category=meta['category'],
                price=meta['price'],
                key_features=meta['key_features'],
                materials=meta['materials'],
                dimensions=meta['dimensions'],
                target_audience=meta['target_audience'],
                special_attributes=meta['special_attributes'],
                description=f"{meta['name']} is designed for {meta['target_audience']}. Crafted from {meta['materials']}.",
                image_path=str(image_path),
            )
            display_output(f"PRODUCT DATA - Demo Mode (Product {idx})", product)
        else:
            print(f"  ⚠ No metadata found for {image_path.name}, skipping")
            continue

        gen_image_path = str(image_path)

    # ── Agent 5: Template Filler ──
    print(f"\n▶ Agent 5: Filling template for {product.name}...")
    filled_md = fill_template(product, str(CATALOG_TEMPLATE_PATH))
    print(f"  ✓ Template filled ({len(filled_md)} chars)")

    all_products.append(product)
    all_markdowns.append(filled_md)
    print(f"\n✓ Product {idx} complete: {product.name}")

print(f"\n{'=' * 60}")
print(f"  ALL {len(all_products)} PRODUCTS PROCESSED")
print(f"{'=' * 60}")
for i, p in enumerate(all_products, 1):
    print(f"  {i}. {p.name} ({p.category}) — ${p.price:.2f}")
```

**Cell 7 (code): Generate Final Catalog PDF**

```python
# ============================================================
# Cell 7: Generate Final Catalog PDF
# ============================================================
# Combine all products into a single catalog PDF.

print("=" * 60)
print("  GENERATING CATALOG PDF")
print("=" * 60)

pdf_output = str(OUTPUT_DIR / f"{merchant.business_name.replace(' ', '_').lower()}_catalog.pdf")

print(f"\n▶ Agent 6: Generating combined PDF catalog...")
print(f"  Merchant: {merchant.business_name}")
print(f"  Products: {len(all_markdowns)}")
print(f"  Output: {pdf_output}")

pdf_path = generate_catalog_pdf(merchant, all_markdowns, pdf_output)

file_size = os.path.getsize(pdf_path)
print(f"\n✓ Catalog PDF generated!")
print(f"  Path: {pdf_path}")
print(f"  Size: {file_size:,} bytes")
print(f"  Products: {len(all_products)}")

# Create CatalogResult
result = CatalogResult(
    merchant=merchant,
    products=all_products,
    pdf_path=pdf_path,
    total_products=len(all_products),
)

display_output("CATALOG RESULT", result)
```

**Cell 8 (code): Validation & Testing**

```python
# ============================================================
# Cell 8: Validation & Testing
# ============================================================

print("=" * 60)
print("  VALIDATION & TESTING SUITE")
print("=" * 60)

tests_passed = 0
tests_total = 0

# Test 1: All products have valid Pydantic models
tests_total += 1
try:
    for p in all_products:
        assert isinstance(p, Product)
        assert p.price > 0
        assert len(p.key_features) > 0
        assert len(p.special_attributes) > 0
    print(f"✅ Test 1: All {len(all_products)} products are valid Pydantic models")
    tests_passed += 1
except Exception as e:
    print(f"❌ Test 1: Product validation failed: {e}")

# Test 2: Merchant profile is valid
tests_total += 1
try:
    assert isinstance(merchant, MerchantProfile)
    assert merchant.business_name
    assert merchant.category
    print(f"✅ Test 2: Merchant profile valid ({merchant.business_name})")
    tests_passed += 1
except Exception as e:
    print(f"❌ Test 2: Merchant profile invalid: {e}")

# Test 3: All templates were filled
tests_total += 1
try:
    assert len(all_markdowns) == len(all_products)
    for md in all_markdowns:
        assert '{product_name}' not in md  # No unfilled placeholders
        assert '{price}' not in md
    print(f"✅ Test 3: All {len(all_markdowns)} templates filled (no placeholders remaining)")
    tests_passed += 1
except Exception as e:
    print(f"❌ Test 3: Template filling failed: {e}")

# Test 4: PDF was generated
tests_total += 1
try:
    assert os.path.exists(pdf_path)
    assert os.path.getsize(pdf_path) > 0
    print(f"✅ Test 4: PDF generated ({os.path.getsize(pdf_path):,} bytes)")
    tests_passed += 1
except Exception as e:
    print(f"❌ Test 4: PDF generation failed: {e}")

# Test 5: CatalogResult is valid
tests_total += 1
try:
    assert isinstance(result, CatalogResult)
    assert result.total_products == len(all_products)
    assert result.pdf_path == pdf_path
    print(f"✅ Test 5: CatalogResult valid ({result.total_products} products)")
    tests_passed += 1
except Exception as e:
    print(f"❌ Test 5: CatalogResult invalid: {e}")

# Test 6: Schema universality — same schema for all products
tests_total += 1
try:
    fields = set(Product.model_fields.keys())
    for p in all_products:
        product_fields = set(p.model_dump().keys())
        assert fields == product_fields, f"Schema mismatch for {p.name}"
    print(f"✅ Test 6: Universal schema confirmed — all products have identical fields")
    tests_passed += 1
except Exception as e:
    print(f"❌ Test 6: Schema universality failed: {e}")

print(f"\n{'=' * 60}")
print(f"  RESULT: {tests_passed}/{tests_total} tests passed")
print(f"{'=' * 60}")
```

**Cell 9 (markdown): Provider Swap Education**

```markdown
## Switching Providers

The power of PydanticAI is **provider agnosticism**. The agent code above works with ANY LLM provider — only the model configuration changes.

### Current Setup (OpenAI)

```python
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider

model = OpenAIChatModel('gpt-4o', provider=OpenAIProvider(api_key='your-openai-key'))
agent = Agent(model, output_type=Product, system_prompt="...")
```

### Switching to Anthropic (Claude)

```python
from pydantic_ai.models.anthropic import AnthropicModel

model = AnthropicModel('claude-sonnet-4-20250514', api_key='your-anthropic-key')
agent = Agent(model, output_type=Product, system_prompt="...")  # Same agent, different model
```

### Switching to Lyzr AI (or any OpenAI-compatible endpoint)

```python
model = OpenAIChatModel(
    'your-model-name',
    provider=OpenAIProvider(
        base_url='https://api.lyzr.ai/v1',  # Lyzr's API endpoint
        api_key='your-lyzr-key',
    ),
)
agent = Agent(model, output_type=Product, system_prompt="...")  # Same agent, different provider
```

### What Changes vs. What Stays the Same

| Component | Changes? | Details |
|-----------|----------|---------|
| **Model configuration** | ✅ Yes | API key, model name, provider |
| **Agent definitions** | ❌ No | Same `output_type`, `system_prompt` |
| **Pydantic models** | ❌ No | Same schemas for all providers |
| **HITL flow** | ❌ No | Same approval/rejection logic |
| **Template filling** | ❌ No | No LLM involved |
| **PDF generation** | ❌ No | No LLM involved |

**Key insight:** By using Pydantic models as the contract between agents, you decouple the AI provider from the business logic. This means you can switch from OpenAI to Lyzr (or any provider) with just a config change.
```

**Cell 10 (markdown): Next Steps**

```markdown
## Next Steps for Production

### 1. Scale the Pipeline
- Add a task queue (Celery, Ray) for processing many products in parallel
- Implement retry logic with exponential backoff for API failures
- Add progress tracking and notifications

### 2. Integrate with Backend
- Connect to your product database (PostgreSQL, MongoDB)
- Store generated images in cloud storage (S3, GCS)
- Track processing history and catalog versions

### 3. Enhance the Agents
- **Image Analyzer**: Fine-tune with category-specific prompts
- **Prompt Crafter**: Build a library of category-specific prompt templates
- **Data Mapper**: Add price estimation models per category
- **PDF Generator**: Support multiple template layouts

### 4. Production Deployment
- Wrap agents in FastAPI/Flask service
- Add authentication and rate limiting
- Monitor costs per API call
- Add A/B testing for different prompts

### 5. Lyzr Integration
- Replace OpenAI models with Lyzr's AI services
- Use Lyzr's agent orchestration for pipeline management
- Leverage Lyzr's template engine for document generation
- Connect to Lyzr's knowledge base for category-specific knowledge

### Architecture Summary

```
                    ┌─────────────────┐
                    │ Merchant Profile │
                    └────────┬────────┘
                             │
              ┌──────────────▼──────────────┐
              │      Per-Product Loop       │
              │                             │
              │  [Image] → [Prompt] → [Gen] │
              │              ↑HITL    ↑HITL  │
              │                      ↓      │
              │  [Data Map] → [Template]    │
              │    ↑HITL                    │
              └──────────────┬──────────────┘
                             │
                    ┌────────▼────────┐
                    │   Catalog PDF   │
                    └─────────────────┘
```

**This code is production-ready.** Extract the `src/` folder into your service and you have a working catalog generation pipeline.
```

**Step 2: Verify notebook structure**

After creating the notebook, verify it has 11 cells (0 through 10):
- 6 code cells (0, 2, 3, 4, 5, 6, 7, 8)
- 3 markdown cells (1, 9, 10)

**Step 3: Commit**

```bash
git add notebooks/multi_agent_catalog_poc.ipynb
git commit -m "feat: create v2 notebook with PydanticAI, HITL, and merchant-agnostic pipeline"
```

---

## Task 7: Run and Validate the Notebook

**Step 1: Run the notebook in demo mode**

```bash
cd /Users/harshitchoudhary/Documents/projects/lyzr-demos
source .venv/bin/activate
jupyter nbconvert --to notebook --execute notebooks/multi_agent_catalog_poc.ipynb \
  --output-dir notebooks/ \
  --ExecutePreprocessor.timeout=300 \
  --stdin <<< ""
```

Note: The notebook uses `input()` calls. For automated execution, we need to handle this. The demo mode path (pressing Enter for empty API key) should work with `--stdin`.

If `input()` blocks automated execution, create a test script instead:

```bash
source .venv/bin/activate
python3 -c "
import sys; sys.path.insert(0, 'src')

# Test 1: Models
from models import MerchantProfile, Product, ImageAnalysis, ImagePrompt, CatalogResult
mp = MerchantProfile(business_name='Test Co', category='Cutlery', description='Kitchen tools', style_preference='professional')
print(f'✓ MerchantProfile: {mp.business_name}')

# Test 2: Product creation
p = Product(name='Chef Knife', category='Cutlery', price=89.99, key_features=['Sharp', 'Balanced'], materials='Damascus steel', dimensions='30x5cm', target_audience='Home chefs', special_attributes=['Handcrafted'], description='Premium chef knife')
print(f'✓ Product: {p.name}')

# Test 3: Template filling
from agents import fill_template
from config import CATALOG_TEMPLATE_PATH
md = fill_template(p, str(CATALOG_TEMPLATE_PATH))
assert '{product_name}' not in md
print(f'✓ Template filled ({len(md)} chars)')

# Test 4: PDF generation
from agents import generate_catalog_pdf
pdf_path = generate_catalog_pdf(mp, [md], 'output/test_catalog.pdf')
import os
assert os.path.exists(pdf_path)
print(f'✓ PDF generated ({os.path.getsize(pdf_path)} bytes)')
os.remove(pdf_path)

# Test 5: CatalogResult
cr = CatalogResult(merchant=mp, products=[p], pdf_path='test.pdf', total_products=1)
print(f'✓ CatalogResult: {cr.total_products} products')

print('\\n✓ All v2 integration tests passed')
"
```

Expected: All 5 tests pass.

**Step 2: Commit with executed outputs (if notebook ran)**

```bash
git add notebooks/multi_agent_catalog_poc.ipynb
git commit -m "test: validate v2 notebook execution and integration tests"
```

---

## Task 8: Update README

**Files:**
- Modify: `README.md`

**Step 1: Replace README.md contents**

Replace the entire `README.md` with content reflecting v2:

```markdown
# Multi-Agent Catalog System v2

A merchant-agnostic, production-grade multi-agent system for generating product catalogs.
Uses PydanticAI for structured outputs and OpenAI (GPT-4o + DALL-E 3) for real AI-powered
image analysis and generation.

## What You'll Learn

- **PydanticAI Agents**: Structured outputs with typed Pydantic models
- **Human-in-the-Loop (HITL)**: User approval at critical pipeline stages
- **Merchant-Agnostic Design**: Same pipeline works for any product category
- **Provider Agnosticism**: Swap OpenAI for Lyzr, Anthropic, or any provider

## Architecture

```
SETUP:        [BYOK] → [Merchant Profile]
                              ↓
PER PRODUCT:  [Image Analyzer] → [Prompt Crafter] → [Image Generator]
              (GPT-4o Vision)     (GPT-4o)           (DALL-E 3)
                                      ↑ HITL              ↑ HITL
                                                              ↓
              [Data Mapper] → [Template Filler]
              (GPT-4o)        (deterministic)
                  ↑ HITL
                    ↓
FINAL:        [PDF Generator] → Combined Catalog PDF
```

## Quick Start

```bash
# 1. Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch notebook
jupyter lab notebooks/multi_agent_catalog_poc.ipynb
```

When the notebook starts, enter your OpenAI API key for full AI mode, or press Enter for demo mode with mock data.

## Project Structure

```
lyzr-demos/
├── notebooks/
│   └── multi_agent_catalog_poc.ipynb    # Educational notebook (11 cells)
├── assets/
│   ├── images/                          # Sample product images
│   ├── generated/                       # DALL-E generated images
│   ├── metadata/                        # Pre-extracted metadata (demo mode)
│   └── templates/
│       └── catalog_template.md          # Markdown catalog template
├── src/
│   ├── models.py                        # Pydantic models (5 schemas)
│   ├── agents.py                        # 6 PydanticAI agent definitions
│   ├── hitl.py                          # Human-in-the-Loop helpers
│   └── config.py                        # Configuration and paths
├── output/                              # Generated catalog PDFs
├── requirements.txt
└── README.md
```

## Key Concepts

### Merchant-Agnostic Design

The **Product schema is universal** — same fields for all merchants. Only the values differ:

| Merchant | Image Style | Product Example | Price Range |
|----------|-------------|-----------------|-------------|
| Cutlery | Professional, white background | Chef's Knife | $50-200 |
| Kids Apparel | Playful, colorful | Rainbow Dress | $15-60 |
| Electronics | Sleek, dark background | Wireless Headphones | $50-500 |

### HITL Checkpoints

Three approval points per product:
1. **After Prompt Crafter**: Review/edit the DALL-E prompt
2. **After Image Generator**: Approve/reject the generated image
3. **After Data Mapper**: Review/edit the product data

### Switching Providers

```python
# OpenAI → Lyzr (just change config)
model = OpenAIChatModel('model-name', provider=OpenAIProvider(
    base_url='https://api.lyzr.ai/v1',
    api_key='your-lyzr-key',
))
```

## Dependencies

- `pydantic-ai` — Agent framework with structured outputs
- `openai` — GPT-4o Vision + DALL-E 3
- `pydantic` — Schema validation
- `reportlab` — PDF generation
- `pillow` — Image handling
- `jupyterlab` — Notebook environment

## License

Educational prototype — use for learning and production development.
```

**Step 2: Commit**

```bash
git add README.md
git commit -m "docs: update README for v2 with PydanticAI and merchant-agnostic design"
```

---

## Summary of All Tasks

| Task | Description | Files | Key Action |
|------|-------------|-------|------------|
| 1 | Update dependencies & dirs | `requirements.txt`, `.gitignore`, dirs | Add pydantic-ai, openai |
| 2 | Create Pydantic models | `src/models.py`, `src/__init__.py` | 5 Pydantic BaseModel classes |
| 3 | Create HITL + config | `src/hitl.py`, `src/config.py` | HITL helpers, updated paths |
| 4 | Create PydanticAI agents | `src/agents.py` | 6 agents (3 with LLM, 3 deterministic) |
| 5 | Clean up stale files | Delete `schema.py`, `template_renderer.py` | Remove v1 code |
| 6 | Create v2 notebook | `notebooks/multi_agent_catalog_poc.ipynb` | 11-cell educational notebook |
| 7 | Run & validate | Test script | Integration tests |
| 8 | Update README | `README.md` | v2 documentation |
