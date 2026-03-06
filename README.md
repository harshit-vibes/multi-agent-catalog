# Multi-Agent Catalog System

A merchant-agnostic, production-grade multi-agent system for generating product catalogs from images. Upload product photos, get a polished PDF catalog — powered by GPT-4o Vision, DALL-E 3, and PydanticAI.

Built as an educational demo showing how to build real agent pipelines with structured outputs, human-in-the-loop (HITL) control, and provider-agnostic design.

---

## What This Demonstrates

| Concept | Implementation |
|---------|---------------|
| **Structured Outputs** | PydanticAI agents return typed Pydantic models, not free-form text |
| **Human-in-the-Loop** | User approves/rejects at 3 critical checkpoints per product |
| **Merchant-Agnostic** | One universal `Product` schema works for cutlery, apparel, electronics |
| **Provider Agnostic** | Swap OpenAI for Lyzr, Anthropic, or any provider by changing one config line |
| **BYOK** | Bring Your Own Key — runs in demo mode with mock data if no API key |

---

## Pipeline

```
SETUP
  └─ [BYOK] Enter OpenAI API key (or press Enter for demo mode)
  └─ [Merchant Profile] Business name, category, style preference

PER PRODUCT (repeat for each image)
  ├─ [Agent 1] Image Analyzer     — GPT-4o Vision extracts metadata
  ├─ [Agent 2] Prompt Crafter     — Crafts DALL-E prompt from merchant + image
  │                 ↑ HITL: approve or edit the prompt
  ├─ [Agent 3] Image Generator    — DALL-E 3 generates catalog-quality image
  │                 ↑ HITL: approve or regenerate
  ├─ [Agent 4] Data Mapper        — Maps to Product schema with description
  │                 ↑ HITL: review or edit product data
  └─ [Agent 5] Template Filler   — Fills markdown template (no LLM)

FINAL
  └─ [Agent 6] PDF Generator     — Combines all products into one catalog PDF
```

---

## Quick Start

```bash
# 1. Clone and set up
git clone https://github.com/harshit-vibes/multi-agent-catalog.git
cd multi-agent-catalog

python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. Launch the notebook
jupyter lab notebooks/multi_agent_catalog_poc.ipynb
```

When prompted, enter your **OpenAI API key** for the full live experience, or press **Enter** to run in demo mode using the included sample data.

---

## Project Structure

```
multi-agent-catalog/
├── notebooks/
│   └── multi_agent_catalog_poc.ipynb   # 11-cell educational notebook
├── src/
│   ├── models.py                        # 5 Pydantic schemas
│   ├── agents.py                        # 6 agent definitions
│   ├── hitl.py                          # HITL helpers (display + approve loop)
│   └── config.py                        # Paths and config
├── assets/
│   ├── images/                          # Sample product images (3 included)
│   ├── generated/                       # DALL-E outputs saved here
│   ├── metadata/                        # Pre-extracted metadata for demo mode
│   └── templates/
│       └── catalog_template.md          # Markdown template with placeholders
├── scripts/
│   ├── generate_sample_images.py        # One-time: generate sample images via Gemini
│   └── generate_sample_catalog.py       # One-time: generate sample PDF from metadata
├── output/                              # Generated catalog PDFs
├── docs/plans/                          # Design and implementation docs
└── requirements.txt
```

---

## Switching Providers

PydanticAI abstracts the LLM provider. Change one line to switch:

```python
# OpenAI (default)
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider

model = OpenAIChatModel('gpt-4o', provider=OpenAIProvider(api_key='your-key'))

# Anthropic
from pydantic_ai.models.anthropic import AnthropicModel
model = AnthropicModel('claude-sonnet-4-20250514', api_key='your-key')

# Lyzr (or any OpenAI-compatible endpoint)
model = OpenAIChatModel('model-name', provider=OpenAIProvider(
    base_url='https://api.lyzr.ai/v1',
    api_key='your-lyzr-key',
))
```

The agent definitions, Pydantic schemas, HITL logic, and PDF generation are all unchanged.

---

## Sample Output

Running with 3 sample products (headphones, coffee beans, sneakers) in demo mode produces a 4-page styled PDF catalog with cover page, product pages, specs tables, and key features.

---

## Dependencies

```
pydantic-ai     # Agent framework
openai          # GPT-4o Vision + DALL-E 3
pydantic        # Schema validation
reportlab       # PDF generation
pillow          # Image handling
jupyterlab      # Notebook environment
```

---

## Part of Lyzr Demos

This is one demo in the [lyzr-demos](https://github.com/harshit-vibes/lyzr-demos) collection of educational AI agent patterns.
