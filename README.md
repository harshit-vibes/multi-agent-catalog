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
