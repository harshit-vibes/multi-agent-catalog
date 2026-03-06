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
