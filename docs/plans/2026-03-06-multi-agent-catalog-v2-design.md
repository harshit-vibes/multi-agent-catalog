# Multi-Agent Catalog System v2: Merchant-Agnostic Design

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:writing-plans to create implementation plan.

**Goal:** Rebuild the multi-agent catalog notebook as a merchant-agnostic, HITL-driven system using PydanticAI for structured outputs and OpenAI for real image analysis + generation.

**Vision:** Any merchant (cutlery, apparel, electronics) uploads product images. The system adapts prompts and outputs based on merchant profile while keeping a common Product schema and PDF template structure. Developers learn how to build production-grade agent pipelines with real LLM integration.

---

## Architecture

### Three-Phase Pipeline

```
SETUP PHASE (Once per session)
  ├─ [BYOK] → User enters OpenAI API key
  └─ [Merchant Profile Agent] → Collects business category, style preferences
        ↓
PER-PRODUCT LOOP (3-10 products)
  ├─ [Agent 1: Image Analyzer] → GPT-4o Vision extracts metadata from uploaded image
  │     ↓
  ├─ [Agent 2: Prompt Crafter] → Builds DALL-E prompt from merchant profile + metadata
  │     ↓ HITL: User approves/edits prompt
  ├─ [Agent 3: Image Generator] → DALL-E 3 generates catalog-worthy image
  │     ↓ HITL: User approves/rejects image
  ├─ [Agent 4: Data Mapper] → Maps to Pydantic Product schema + generates description
  │     ↓ HITL: User reviews/edits product data
  └─ [Agent 5: Template Filler] → Fills markdown template for this product
        ↓
FINAL PHASE (Once, after all products)
  └─ [Agent 6: PDF Generator] → Combines all products into single catalog PDF
```

### Key Design Principles

1. **Merchant-Agnostic**: Common Product schema and template structure across all merchant categories. Only the image generation prompts and output values differ by category.
2. **Human-in-the-Loop**: User approves/rejects at 3 critical points per product (prompt, image, product data). Uses Python `input()` for simplicity.
3. **BYOK (Bring Your Own Key)**: User provides their OpenAI API key. System educates on swapping to Lyzr or other providers.
4. **Structured Outputs**: PydanticAI enforces typed, validated responses from LLMs. No free-form text - everything conforms to Pydantic models.
5. **Iterative Processing**: Products processed one-by-one through the pipeline, then combined into a single catalog PDF.

---

## Detailed Agent Design

### Setup: Merchant Profile

**Input:** User provides via `input()`:
- Business name
- Merchant category (e.g., "Cutlery", "Kids Apparel", "Electronics")
- Brief business description
- Style preference (e.g., "professional", "playful", "luxury")

**Output:** `MerchantProfile` Pydantic model stored for the session.

**Purpose:** Drives prompt crafting for all products. A cutlery merchant gets different image prompts than an apparel merchant.

### Agent 1: Image Analyzer

**Tech:** PydanticAI agent with GPT-4o Vision
**Input:** Uploaded product image (file path)
**Output:** `ImageAnalysis` Pydantic model with:
- detected_product_name
- detected_category
- detected_features (list)
- detected_materials
- estimated_dimensions
- detected_colors (list)
- confidence_score
- raw_description

**How it works:**
1. Loads image from file path
2. Sends to GPT-4o Vision with structured output schema
3. Returns validated `ImageAnalysis` model
4. No HITL here - analysis is foundational data

### Agent 2: Prompt Crafter

**Tech:** PydanticAI agent with GPT-4o
**Input:** `MerchantProfile` + `ImageAnalysis`
**Output:** `ImagePrompt` Pydantic model with:
- prompt_text (the DALL-E prompt)
- style_guidance
- negative_prompts
- rationale (why this prompt for this merchant/product)

**How it works:**
1. Takes merchant profile (category, style) + image analysis (product details)
2. Crafts a DALL-E prompt that makes the product catalog-worthy for this merchant type
3. **HITL:** Shows prompt and rationale, user approves or edits

**Merchant-agnostic behavior:**
- Cutlery merchant → clean white background, professional lighting, overhead shot
- Kids apparel merchant → colorful, playful background, lifestyle shot
- Electronics → sleek dark background, product-focused, spec overlay

### Agent 3: Image Generator

**Tech:** OpenAI DALL-E 3 API (direct, not through PydanticAI)
**Input:** Approved prompt from Agent 2
**Output:** Generated image (saved to file)

**How it works:**
1. Calls DALL-E 3 with the approved prompt
2. Downloads and saves the generated image
3. **HITL:** Displays generated image, user approves or requests regeneration
4. On rejection, loops back to Agent 2 for prompt editing

### Agent 4: Data Mapper

**Tech:** PydanticAI agent with GPT-4o
**Input:** `ImageAnalysis` + `MerchantProfile` + user context
**Output:** `Product` Pydantic model (validated)

**How it works:**
1. Takes image analysis metadata
2. Maps to Product schema fields
3. Generates a rich product description using LLM (constrained by Pydantic schema)
4. Validates all fields
5. **HITL:** Shows mapped product data, user reviews/edits

**The Product schema is the same for all merchants** - only the values differ.

### Agent 5: Template Filler

**Tech:** Python string formatting (no LLM needed)
**Input:** Validated `Product` model
**Output:** Filled markdown string

**How it works:**
1. Loads markdown template
2. Substitutes placeholders with product data
3. Formats lists as bullet points
4. Returns filled markdown
5. No HITL - deterministic transformation

### Agent 6: PDF Generator

**Tech:** reportlab
**Input:** List of filled markdown strings (all products)
**Output:** Combined catalog PDF file

**How it works:**
1. Takes all filled templates from the product loop
2. Combines into a single multi-page PDF
3. Adds cover page with merchant name
4. Consistent styling across all pages
5. Returns PDF path

---

## Pydantic Models

```python
class MerchantProfile(BaseModel):
    business_name: str
    category: str
    description: str
    style_preference: str  # "professional", "playful", "luxury"

class ImageAnalysis(BaseModel):
    detected_product_name: str
    detected_category: str
    detected_features: List[str]
    detected_materials: str
    estimated_dimensions: str
    detected_colors: List[str]
    confidence_score: float
    raw_description: str

class ImagePrompt(BaseModel):
    prompt_text: str
    style_guidance: str
    negative_prompts: List[str]
    rationale: str

class Product(BaseModel):
    name: str
    category: str
    price: float
    key_features: List[str]
    materials: str
    dimensions: str
    target_audience: str
    special_attributes: List[str]
    description: str
    image_path: str  # path to generated catalog image

class CatalogResult(BaseModel):
    merchant: MerchantProfile
    products: List[Product]
    pdf_path: str
    total_products: int
```

---

## HITL Flow Detail

At each HITL checkpoint, the pattern is:

```
1. Agent produces output
2. Display output clearly to user
3. Prompt: "Approve? (yes / no / [type feedback]):"
4. If "yes" → proceed to next agent
5. If "no" or feedback → re-run agent with feedback
6. Max 3 retries per checkpoint, then proceed with best attempt
```

---

## Provider Agnosticism

The notebook educates on swapping providers:

```python
# Current setup (OpenAI)
from pydantic_ai import Agent
agent = Agent('openai:gpt-4o', result_type=Product)

# To use Lyzr or another provider:
# 1. Change the model string
# 2. Set the appropriate API key
# agent = Agent('anthropic:claude-sonnet-4-20250514', result_type=Product)
# Or configure with Lyzr's endpoint
```

A dedicated cell explains how PydanticAI abstracts the provider, so switching from OpenAI to Lyzr requires only changing the model string and API key.

---

## Notebook Structure (Revised)

### Cell 0: Dependencies & BYOK Setup
- Install/import dependencies
- User enters OpenAI API key via `input()`
- Validate key works

### Cell 1: Introduction & Learning Objectives
- What's new in v2: HITL, real LLM, merchant-agnostic design
- Architecture diagram
- Key concepts: PydanticAI, structured outputs, HITL

### Cell 2: Pydantic Models
- Define all Pydantic models (MerchantProfile, ImageAnalysis, ImagePrompt, Product, CatalogResult)
- Show validation examples

### Cell 3: Merchant Profile Setup
- User provides merchant info via `input()`
- Create MerchantProfile instance
- Explain how this drives downstream agents

### Cell 4: Agent Definitions
- Define all 6 agents using PydanticAI
- Show how each agent uses structured outputs
- Explain the HITL wrapper function

### Cell 5: Upload Product Images
- User provides image paths (or use sample images)
- Display uploaded images
- Iterate setup

### Cell 6: Per-Product Pipeline (The Loop)
- For each product image:
  - Agent 1: Analyze image → show results
  - Agent 2: Craft prompt → HITL approve/edit
  - Agent 3: Generate image → HITL approve/reject
  - Agent 4: Map to Product → HITL review/edit
  - Agent 5: Fill template
- Collect all processed products

### Cell 7: Generate Final Catalog PDF
- Agent 6: Combine all products into single PDF
- Display PDF path and size
- Show summary table of all products

### Cell 8: Validation & Testing
- Run validation tests
- Verify schema compliance
- Check all products processed

### Cell 9: Provider Swap Education
- Show how to change from OpenAI to Lyzr/Anthropic
- Explain config-only changes
- Production deployment notes

### Cell 10: Next Steps
- Production considerations
- Scaling the pipeline
- Integration with Lyzr platform

---

## File Organization

```
lyzr-demos/
├── notebooks/
│   └── multi_agent_catalog_poc.ipynb    (Rebuilt v2 notebook)
├── assets/
│   ├── images/
│   │   ├── sample_product_1.jpg         (Sample images for demo)
│   │   ├── sample_product_2.jpg
│   │   └── sample_product_3.jpg
│   ├── generated/                       (DALL-E generated images stored here)
│   └── templates/
│       └── catalog_template.md          (Updated template)
├── src/
│   ├── __init__.py
│   ├── models.py                        (All Pydantic models)
│   ├── agents.py                        (PydanticAI agent definitions)
│   ├── hitl.py                          (HITL helper functions)
│   ├── pdf_generator.py                 (Multi-product PDF generation)
│   └── config.py                        (Configuration)
├── output/                              (Generated catalog PDFs)
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Dependencies

```
pydantic>=2.0.0
pydantic-ai>=0.1.0
openai>=1.0.0
pillow>=9.0.0
reportlab>=3.6.0
numpy>=1.21.0
jupyterlab>=3.0.0
```

---

## Success Criteria

- Merchant uploads 3+ product images and gets a single combined catalog PDF
- Each product goes through the full 6-agent pipeline with HITL checkpoints
- The same notebook works for a cutlery merchant and an apparel merchant (different outputs, same structure)
- Pydantic models validate all agent outputs
- User can swap API key to use a different provider with minimal changes
- Code is production-ready and extractable to `src/`
