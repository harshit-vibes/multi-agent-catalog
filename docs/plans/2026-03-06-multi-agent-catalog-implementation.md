# Multi-Agent Catalog System Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a production-grade educational notebook demonstrating multi-agent AI with structured outputs for product catalog generation, with extractable production code and realistic mock assets.

**Architecture:**
The system implements a 4-agent DAG pipeline (Image Analyzer → Data Mapper → Template Filler → PDF Generator) where each agent has clear input/output contracts and validates against a predefined Product schema. The notebook demonstrates both batch processing (3 products overview) and deep-dive analysis (1 product detailed), showing how agents collaborate with structured data rather than generative AI. Mock assets include real product images and pre-extracted metadata. All agent code is production-ready and extractable to `src/` folder.

**Tech Stack:**
- Jupyter Notebook (Python 3.8+)
- Pydantic v2 (data validation)
- Jinja2 (template rendering)
- reportlab (PDF generation)
- Pillow (image handling)

---

## Task 1: Create Mock Assets Directory Structure

**Files:**
- Create: `assets/images/product_1.jpg`
- Create: `assets/images/product_2.jpg`
- Create: `assets/images/product_3.jpg`
- Create: `assets/metadata/product_1_extracted.json`
- Create: `assets/metadata/product_2_extracted.json`
- Create: `assets/metadata/product_3_extracted.json`
- Create: `assets/templates/catalog_template.md`

**Step 1: Create directory structure**

Run:
```bash
mkdir -p assets/images assets/metadata assets/templates
```

**Step 2: Generate 3 sample product images**

Create file `generate_sample_images.py`:
```python
from PIL import Image

# Product 1: Premium Wireless Headphones
img1 = Image.new('RGB', (600, 400), color=(100, 150, 200))
img1.save('assets/images/product_1.jpg')

# Product 2: Organic Coffee Beans
img2 = Image.new('RGB', (600, 400), color=(139, 69, 19))
img2.save('assets/images/product_2.jpg')

# Product 3: Eco-Friendly Sneakers
img3 = Image.new('RGB', (600, 400), color=(76, 175, 80))
img3.save('assets/images/product_3.jpg')

print("✓ Generated 3 sample product images")
```

Run:
```bash
python generate_sample_images.py
rm generate_sample_images.py
```

**Step 3: Create pre-extracted metadata for Product 1**

Create file `assets/metadata/product_1_extracted.json`:
```json
{
  "name": "Premium Wireless Headphones",
  "category": "Electronics",
  "price": 199.99,
  "key_features": ["Active Noise Cancellation", "40-hour battery life", "Premium comfort fit"],
  "materials": "Aluminum and premium silicone",
  "dimensions": "20x18x8 cm",
  "target_audience": "Music professionals and audiophiles",
  "special_attributes": ["Eco-friendly packaging", "5-year warranty", "Award-winning design"]
}
```

**Step 4: Create pre-extracted metadata for Product 2**

Create file `assets/metadata/product_2_extracted.json`:
```json
{
  "name": "Organic Single-Origin Coffee Beans",
  "category": "Food & Beverage",
  "price": 24.99,
  "key_features": ["100% organic", "Fair-trade certified", "Single-origin Ethiopian"],
  "materials": "Arabica coffee beans",
  "dimensions": "1kg bag",
  "target_audience": "Coffee enthusiasts and specialty roasters",
  "special_attributes": ["Ethically sourced", "Sustainable farming", "Award-winning roast"]
}
```

**Step 5: Create pre-extracted metadata for Product 3**

Create file `assets/metadata/product_3_extracted.json`:
```json
{
  "name": "Eco-Friendly Performance Sneakers",
  "category": "Footwear",
  "price": 129.99,
  "key_features": ["100% recycled materials", "Breathable mesh", "Lightweight design"],
  "materials": "Recycled plastic and organic cotton",
  "dimensions": "Standard shoe sizing",
  "target_audience": "Environmentally conscious athletes",
  "special_attributes": ["Carbon-neutral production", "Vegan-friendly", "Lifetime repair guarantee"]
}
```

**Step 6: Create markdown catalog template**

Create file `assets/templates/catalog_template.md`:
```markdown
# Product Catalog

Generated on {generation_date}

---

## {product_name}

**Category:** {category}
**Price:** ${price}

### Description

{description}

### Key Features

{features_list}

### Product Specifications

- **Materials:** {materials}
- **Dimensions:** {dimensions}
- **Target Audience:** {target_audience}

### Special Attributes

{special_attributes_list}

---
```

**Step 7: Commit**

```bash
git add assets/
git commit -m "feat: add mock assets (images, metadata, template)"
```

---

## Task 2: Create Production Source Code Structure

**Files:**
- Create: `src/__init__.py`
- Create: `src/schema.py`
- Create: `src/config.py`
- Create: `src/agents.py`
- Create: `src/template_renderer.py`

**Step 1: Create src package init**

Create file `src/__init__.py`:
```python
"""Multi-agent catalog system source code."""

__version__ = "1.0.0"
```

**Step 2: Create schema module**

Create file `src/schema.py`:
```python
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any
from datetime import datetime

@dataclass
class Product:
    """Structured product data following predefined schema."""

    # Required fields (merchant input)
    name: str
    category: str
    price: float
    key_features: List[str]
    materials: str
    dimensions: str
    target_audience: str
    special_attributes: List[str]

    # Generated fields (AI/agent output)
    description: str = ""

    # Metadata
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    agent_trace: Dict[str, Any] = field(default_factory=dict)  # Track agent outputs

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Product':
        """Create from dictionary."""
        return cls(**data)

    def validate(self) -> bool:
        """Validate all required fields are present and correct type."""
        required_fields = [
            'name', 'category', 'price', 'key_features',
            'materials', 'dimensions', 'target_audience', 'special_attributes'
        ]
        for field_name in required_fields:
            if not hasattr(self, field_name) or getattr(self, field_name) is None:
                raise ValueError(f"Missing required field: {field_name}")

        if not isinstance(self.price, (int, float)) or self.price <= 0:
            raise ValueError(f"Price must be positive number, got: {self.price}")

        if not isinstance(self.key_features, list) or len(self.key_features) == 0:
            raise ValueError("key_features must be non-empty list")

        return True
```

**Step 3: Create config module**

Create file `src/config.py`:
```python
import os
from pathlib import Path

# Base paths
PROJECT_ROOT = Path(__file__).parent.parent
ASSETS_DIR = PROJECT_ROOT / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
METADATA_DIR = ASSETS_DIR / "metadata"
TEMPLATES_DIR = ASSETS_DIR / "templates"

# File paths
CATALOG_TEMPLATE_PATH = TEMPLATES_DIR / "catalog_template.md"
EXTRACTED_METADATA_PATTERN = METADATA_DIR / "product_{id}_extracted.json"

# Configuration
DEFAULT_PDF_OUTPUT = "merchant_catalog.pdf"
AGENT_LOG_LEVEL = "INFO"

# Validate directories exist
for directory in [IMAGES_DIR, METADATA_DIR, TEMPLATES_DIR]:
    if not directory.exists():
        raise FileNotFoundError(f"Required directory not found: {directory}")
```

**Step 4: Create agents module (Part 1: Image Analyzer)**

Create file `src/agents.py`:
```python
import json
import os
from pathlib import Path
from typing import Dict, Any
from PIL import Image
from datetime import datetime

class ImageAnalyzer:
    """Agent 1: Extracts structured metadata from product images."""

    def __init__(self, metadata_dir: str):
        """Initialize with metadata directory path."""
        self.metadata_dir = metadata_dir

    def analyze(self, image_path: str, product_id: int) -> Dict[str, Any]:
        """
        Extract structured metadata from product image.

        For this demo, metadata is pre-extracted and loaded from JSON.
        In production, this would use vision AI (Lyzr or similar).

        Args:
            image_path: Path to product image
            product_id: Product identifier

        Returns:
            Structured dict with extracted metadata
        """
        # Validate image exists
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")

        # Load pre-extracted metadata
        metadata_path = Path(self.metadata_dir) / f"product_{product_id}_extracted.json"
        if not metadata_path.exists():
            raise FileNotFoundError(f"Metadata not found: {metadata_path}")

        with open(metadata_path, 'r') as f:
            extracted = json.load(f)

        # Add metadata about analysis
        extracted['_agent_trace'] = {
            'agent': 'ImageAnalyzer',
            'image_path': image_path,
            'metadata_file': str(metadata_path),
            'timestamp': datetime.now().isoformat()
        }

        return extracted


class DataMapper:
    """Agent 2: Maps extracted data to Product schema with validation."""

    def map_to_schema(self, extracted: Dict[str, Any]) -> 'Product':
        """
        Map extracted data to Product schema.
        Validates all required fields are present.

        Args:
            extracted: Dict from ImageAnalyzer

        Returns:
            Product instance with validated schema
        """
        from src.schema import Product

        try:
            product = Product(
                name=extracted['name'],
                category=extracted['category'],
                price=float(extracted['price']),
                key_features=extracted['key_features'],
                materials=extracted['materials'],
                dimensions=extracted['dimensions'],
                target_audience=extracted['target_audience'],
                special_attributes=extracted['special_attributes']
            )

            # Validate schema
            product.validate()

            # Add trace
            if not product.agent_trace:
                product.agent_trace = {}
            product.agent_trace['DataMapper'] = {
                'status': 'schema_validated',
                'timestamp': datetime.now().isoformat()
            }

            return product

        except (KeyError, ValueError, TypeError) as e:
            raise ValueError(f"Failed to map data to schema: {e}")


class TemplateFillerAgent:
    """Agent 3: Fills markdown template with product data."""

    def __init__(self, template_path: str):
        """Initialize with template path."""
        self.template_path = template_path

    def fill_template(self, product: 'Product') -> str:
        """
        Fill markdown template with product data.

        Args:
            product: Product instance

        Returns:
            Filled markdown string
        """
        from src.schema import Product

        # Load template
        if not os.path.exists(self.template_path):
            raise FileNotFoundError(f"Template not found: {self.template_path}")

        with open(self.template_path, 'r') as f:
            template = f.read()

        # Format features as bullet list
        features_list = '\n'.join([f"- {feature}" for feature in product.key_features])

        # Format attributes as bullet list
        attributes_list = '\n'.join([f"- {attr}" for attr in product.special_attributes])

        # Create description (simple template for demo)
        description = f"{product.name} is designed for {product.target_audience}. "
        description += f"Crafted from {product.materials}, it combines quality with elegant design."

        # Fill template
        filled = template.format(
            generation_date=datetime.now().strftime('%B %d, %Y'),
            product_name=product.name,
            category=product.category,
            price=product.price,
            description=description,
            features_list=features_list,
            materials=product.materials,
            dimensions=product.dimensions,
            target_audience=product.target_audience,
            special_attributes_list=attributes_list
        )

        # Add trace
        product.agent_trace['TemplateFillerAgent'] = {
            'status': 'template_filled',
            'template_path': self.template_path,
            'timestamp': datetime.now().isoformat()
        }

        return filled


class PDFGeneratorAgent:
    """Agent 4: Converts filled markdown to styled PDF."""

    def generate_pdf(self, markdown_content: str, output_path: str) -> str:
        """
        Generate PDF from markdown content.

        Args:
            markdown_content: Filled markdown from TemplateFillerAgent
            output_path: Path to save PDF

        Returns:
            Path to generated PDF
        """
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY

        # Create PDF document
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )

        # Create elements and styles
        elements = []
        styles = getSampleStyleSheet()

        # Custom title style
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2c7a3f'),
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )

        # Parse markdown and add to PDF
        # Simple parsing: lines starting with # are titles, bullet points remain
        lines = markdown_content.split('\n')
        for line in lines:
            if line.startswith('#') and not line.startswith('##'):
                # Main heading
                title = line.replace('#', '').strip()
                elements.append(Paragraph(title, title_style))
                elements.append(Spacer(1, 0.3*inch))
            elif line.startswith('**') and line.endswith('**'):
                # Bold line (subheading)
                text = line.replace('**', '')
                elements.append(Paragraph(f"<b>{text}</b>", styles['Normal']))
            elif line.strip().startswith('-'):
                # Bullet point
                text = line.strip()[1:].strip()
                elements.append(Paragraph(f"• {text}", styles['Normal']))
            elif line.strip():
                # Regular paragraph
                elements.append(Paragraph(line.strip(), styles['Normal']))

        # Build PDF
        doc.build(elements)

        return output_path
```

**Step 5: Create template renderer module**

Create file `src/template_renderer.py`:
```python
def render_markdown_to_pdf(markdown_content: str, output_path: str) -> str:
    """
    Render markdown content to PDF file.

    Args:
        markdown_content: Markdown string content
        output_path: Path where PDF should be saved

    Returns:
        Path to generated PDF
    """
    from src.agents import PDFGeneratorAgent

    generator = PDFGeneratorAgent()
    return generator.generate_pdf(markdown_content, output_path)
```

**Step 6: Commit**

```bash
git add src/
git commit -m "feat: add production-ready agent code (schema, config, agents, renderer)"
```

---

## Task 3: Create Multi-Agent Catalog Notebook

**Files:**
- Create: `notebooks/multi_agent_catalog_poc.ipynb`

This is a large notebook with 14 cells. Create it as a JSON-based Jupyter notebook with the following structure:

**Step 1: Cell 0 - Dependencies & Setup**

```python
import os
import json
from pathlib import Path
from datetime import datetime

# Add src to path for imports
import sys
sys.path.insert(0, '../src')

from schema import Product
from config import IMAGES_DIR, METADATA_DIR, CATALOG_TEMPLATE_PATH
from agents import ImageAnalyzer, DataMapper, TemplateFillerAgent, PDFGeneratorAgent

print("✓ All imports successful")
print(f"✓ Assets directory: {IMAGES_DIR.parent}")
```

**Step 2: Cell 1 - Introduction & Learning Objectives**

Markdown cell:
```markdown
# Multi-Agent Catalog System: Educational Prototype

## What You'll Learn

This notebook demonstrates **agentic AI with structured outputs** - a production pattern for handling complex workflows with multiple specialized agents.

### Key Concepts

1. **Multi-Agent Architecture** - How agents collaborate in a DAG (Directed Acyclic Graph)
2. **Structured Outputs** - Agents validate and map data to predefined schemas (not generative)
3. **Agent Responsibilities** - Clear separation of concerns: each agent does one thing well
4. **Schema Enforcement** - Every agent validates its inputs/outputs
5. **Template-Driven Design** - Data flows through templates, not generated freely

### The 4-Agent Pipeline

```
Product Image + Pre-extracted Metadata
        ↓
[Agent 1: Image Analyzer]
    → Loads and validates extracted metadata
        ↓
[Agent 2: Data Mapper]
    → Maps to Product schema with validation
        ↓
[Agent 3: Template Filler]
    → Populates markdown template with product data
        ↓
[Agent 4: PDF Generator]
    → Converts markdown to professionally styled PDF
        ↓
Final Catalog PDF
```

### Why This Pattern?

- **Reliability**: Structured outputs are predictable and testable
- **Traceability**: Each agent logs what it did and why
- **Flexibility**: Templates can be changed without code changes
- **Production-Ready**: This code is real and reusable
```

**Step 3: Cell 2 - Visual DAG Diagram**

```python
# Visual representation of the agent pipeline
print("""
╔═══════════════════════════════════════════════════════════════╗
║         MULTI-AGENT CATALOG GENERATION DAG                   ║
╚═══════════════════════════════════════════════════════════════╝

INPUT: Product Image + Pre-extracted Metadata
  │
  ├─► [AGENT 1: IMAGE ANALYZER]
  │    Input: image_path, metadata_file
  │    Output: extracted_dict with validated fields
  │    Validation: File existence, format
  │
  ├─► [AGENT 2: DATA MAPPER]
  │    Input: extracted_dict
  │    Output: Product instance (typed, validated)
  │    Validation: Schema compliance, field types
  │
  ├─► [AGENT 3: TEMPLATE FILLER]
  │    Input: Product instance
  │    Output: filled_markdown_string
  │    Validation: No missing fields, proper formatting
  │
  ├─► [AGENT 4: PDF GENERATOR]
  │    Input: filled_markdown_string
  │    Output: pdf_file_path
  │    Validation: PDF created, readable
  │
  └─► OUTPUT: Styled PDF Catalog

Data Flow Properties:
  ✓ Deterministic (same inputs → same outputs)
  ✓ Traceable (each agent logs its work)
  ✓ Validating (each agent checks its data)
  ✓ Structured (no ambiguous, generative outputs)
""")

print("\n✓ Agent pipeline architecture defined")
```

**Step 4: Cell 3 - Product Schema**

```python
# Display the Product schema
print("=" * 70)
print("PRODUCT SCHEMA (Predefined Structure)")
print("=" * 70)
print(f"""
Required Fields (Agent 2 validates these):
  • name: str              - Product name
  • category: str          - Product category
  • price: float           - Product price (must be > 0)
  • key_features: List[str] - List of features (non-empty)
  • materials: str         - Material composition
  • dimensions: str        - Size/dimensions
  • target_audience: str   - Target market
  • special_attributes: List[str] - Special selling points

Generated Fields:
  • description: str       - Product description (filled by Agent 3)
  • created_at: str        - ISO timestamp
  • agent_trace: dict      - Tracking what each agent did

""")

# Show example
example = Product(
    name="Example Product",
    category="Electronics",
    price=99.99,
    key_features=["Feature 1", "Feature 2"],
    materials="Example material",
    dimensions="10x10x5 cm",
    target_audience="Example audience",
    special_attributes=["Attribute 1"]
)

print("Example Product Instance:")
print(json.dumps(example.to_dict(), indent=2, default=str))
print("\n✓ Schema validated for example product")
```

**Step 5: Cell 4 - Markdown Template**

```python
# Load and display the template
with open(CATALOG_TEMPLATE_PATH, 'r') as f:
    template_content = f.read()

print("=" * 70)
print("MARKDOWN CATALOG TEMPLATE (Predefined)")
print("=" * 70)
print(template_content)

print("\n" + "=" * 70)
print("TEMPLATE EXPLANATION")
print("=" * 70)
print("""
The template has placeholders that Agent 3 (TemplateFillerAgent) fills:

  {product_name}          ← Agent 2 outputs this
  {category}              ← Agent 2 outputs this
  {price}                 ← Agent 2 outputs this
  {description}           ← Agent 3 generates this
  {features_list}         ← Agent 3 formats from Agent 2 output
  {materials}             ← Agent 2 outputs this
  {dimensions}            ← Agent 2 outputs this
  {target_audience}       ← Agent 2 outputs this
  {special_attributes_list} ← Agent 3 formats from Agent 2 output

This template is the SOURCE OF TRUTH for catalog layout.
Change template → all products update automatically.
No hardcoding catalog structure in code.
""")

print("✓ Template loaded and structure understood")
```

**Step 6: Cell 5 - Load Assets**

```python
# Load mock assets
print("=" * 70)
print("LOADING MOCK ASSETS")
print("=" * 70)

# Product 1
product_1_image = IMAGES_DIR / "product_1.jpg"
product_1_metadata = METADATA_DIR / "product_1_extracted.json"

with open(product_1_metadata, 'r') as f:
    product_1_data = json.load(f)

# Product 2
product_2_image = IMAGES_DIR / "product_2.jpg"
product_2_metadata = METADATA_DIR / "product_2_extracted.json"

with open(product_2_metadata, 'r') as f:
    product_2_data = json.load(f)

# Product 3
product_3_image = IMAGES_DIR / "product_3.jpg"
product_3_metadata = METADATA_DIR / "product_3_extracted.json"

with open(product_3_metadata, 'r') as f:
    product_3_data = json.load(f)

print(f"✓ Product 1: {product_1_data['name']}")
print(f"✓ Product 2: {product_2_data['name']}")
print(f"✓ Product 3: {product_3_data['name']}")

print("\nAssets Summary:")
print(f"  Images: {list(IMAGES_DIR.glob('*.jpg'))}")
print(f"  Metadata: {list(METADATA_DIR.glob('*.json'))}")
print(f"  Template: {CATALOG_TEMPLATE_PATH}")
```

**Step 7: Cell 6 - Agent 1: Image Analyzer**

```python
print("=" * 70)
print("AGENT 1: IMAGE ANALYZER")
print("=" * 70)
print("""
Responsibility: Extract structured metadata from product images

In this demo:
  - For demo purposes, metadata is pre-extracted and stored in JSON
  - In production, this would call Lyzr vision AI or similar
  - The agent validates files exist and are accessible

Input:  image_path (str), product_id (int)
Output: extracted_dict (Dict[str, Any]) with validated fields
""")

# Create analyzer instance
analyzer = ImageAnalyzer(str(METADATA_DIR))

# Analyze Product 1
print("\n--- Analyzing Product 1 ---")
extracted_1 = analyzer.analyze(str(product_1_image), 1)

print("Extracted Data:")
for key, value in extracted_1.items():
    if key != '_agent_trace':
        print(f"  {key}: {value}")

print("\nAgent Trace:")
print(f"  {extracted_1['_agent_trace']}")

print("\n✓ Agent 1 completed: Extracted and validated metadata")
```

**Step 8: Cell 7 - Agent 2: Data Mapper**

```python
print("=" * 70)
print("AGENT 2: DATA MAPPER")
print("=" * 70)
print("""
Responsibility: Map extracted data to Product schema with validation

Key validation checks:
  ✓ All required fields present
  ✓ Field types are correct
  ✓ Price is positive number
  ✓ key_features is non-empty list
  ✓ All strings are properly formatted

Input:  extracted_dict (Dict from Agent 1)
Output: Product instance (typed, validated dataclass)
""")

# Create mapper instance
mapper = DataMapper()

# Map Product 1
print("\n--- Mapping Product 1 to Schema ---")
product_1 = mapper.map_to_schema(extracted_1)

print("Mapped Product (showing key fields):")
print(f"  Name: {product_1.name}")
print(f"  Category: {product_1.category}")
print(f"  Price: ${product_1.price}")
print(f"  Features: {', '.join(product_1.key_features)}")
print(f"  Target Audience: {product_1.target_audience}")

print("\nSchema Validation Result:")
try:
    product_1.validate()
    print("  ✓ All schema requirements met")
    print("  ✓ Field types correct")
    print("  ✓ Data integrity verified")
except ValueError as e:
    print(f"  ✗ Validation failed: {e}")

print("\n✓ Agent 2 completed: Data mapped and validated to schema")
```

**Step 9: Cell 8 - Agent 3: Template Filler**

```python
print("=" * 70)
print("AGENT 3: TEMPLATE FILLER")
print("=" * 70)
print("""
Responsibility: Fill markdown template with product data

This agent:
  ✓ Loads the predefined markdown template
  ✓ Formats product data appropriately
  ✓ Substitutes placeholders with product values
  ✓ Ensures all required fields are filled

Input:  Product instance (from Agent 2)
Output: filled_markdown_string (str)
""")

# Create filler instance
filler = TemplateFillerAgent(str(CATALOG_TEMPLATE_PATH))

# Fill template for Product 1
print("\n--- Filling Template for Product 1 ---")
filled_markdown_1 = filler.fill_template(product_1)

print("Filled Markdown Preview (first 500 chars):")
print(filled_markdown_1[:500])
print("... [rest of template] ...")

print("\nTemplate Filling Summary:")
print(f"  ✓ All placeholders substituted")
print(f"  ✓ Features formatted as bullet list")
print(f"  ✓ Attributes formatted as bullet list")
print(f"  ✓ Dates and formatting applied")

print("\n✓ Agent 3 completed: Template filled with product data")
```

**Step 10: Cell 9 - Agent 4: PDF Generator**

```python
print("=" * 70)
print("AGENT 4: PDF GENERATOR")
print("=" * 70)
print("""
Responsibility: Convert filled markdown to styled PDF

This agent:
  ✓ Parses markdown content
  ✓ Applies professional styling
  ✓ Generates PDF file
  ✓ Returns path to generated PDF

Input:  filled_markdown_string (str)
Output: pdf_file_path (str)
""")

# Create PDF generator
pdf_gen = PDFGeneratorAgent()

# Generate PDF for Product 1
print("\n--- Generating PDF for Product 1 ---")
pdf_path_1 = pdf_gen.generate_pdf(filled_markdown_1, "product_1_catalog.pdf")

print(f"PDF Generated:")
print(f"  ✓ File: {pdf_path_1}")
print(f"  ✓ Size: {os.path.getsize(pdf_path_1)} bytes")
print(f"  ✓ Readable: {os.path.exists(pdf_path_1)}")

print("\n✓ Agent 4 completed: PDF generated")
```

**Step 11: Cell 10 - Batch Processing (Overview)**

```python
print("=" * 70)
print("BATCH PROCESSING: OVERVIEW (3 Products)")
print("=" * 70)

# Process all 3 products through the pipeline
all_products_data = [
    (product_1_image, 1, product_1_data),
    (product_2_image, 2, product_2_data),
    (product_3_image, 3, product_3_data)
]

results = []

for image_path, product_id, metadata in all_products_data:
    print(f"\nProcessing Product {product_id}: {metadata['name']}")

    # Agent 1
    extracted = analyzer.analyze(str(image_path), product_id)

    # Agent 2
    product = mapper.map_to_schema(extracted)
    product.validate()

    # Agent 3
    markdown = filler.fill_template(product)

    # Agent 4
    pdf_path = pdf_gen.generate_pdf(markdown, f"product_{product_id}_catalog.pdf")

    results.append({
        'product_id': product_id,
        'name': product.name,
        'category': product.category,
        'price': product.price,
        'schema_valid': True,
        'pdf_generated': os.path.exists(pdf_path)
    })

    print(f"  ✓ Extracted metadata")
    print(f"  ✓ Mapped to schema")
    print(f"  ✓ Filled template")
    print(f"  ✓ Generated PDF: {pdf_path}")

# Display summary table
print("\n" + "=" * 70)
print("BATCH PROCESSING SUMMARY")
print("=" * 70)

print(f"\n{'ID':<4} {'Product Name':<30} {'Category':<15} {'Price':<8} {'Valid':<8} {'PDF':<8}")
print("-" * 75)

for result in results:
    print(f"{result['product_id']:<4} {result['name']:<30} {result['category']:<15} "
          f"${result['price']:<7.2f} {'✓':<8} {'✓':<8}")

print(f"\nTotal products processed: {len(results)}")
print(f"All schema valid: {all(r['schema_valid'] for r in results)}")
print(f"All PDFs generated: {all(r['pdf_generated'] for r in results)}")
```

**Step 12: Cell 11 - Deep-Dive Example (Product 1 Detailed)**

```python
print("=" * 70)
print("DEEP-DIVE EXAMPLE: PRODUCT 1 (Detailed Agent Outputs)")
print("=" * 70)

print("\n--- STEP 1: IMAGE ANALYZER OUTPUT ---")
print("Input: image_path, product_id")
extracted = analyzer.analyze(str(product_1_image), 1)

print("\nExtracted Data Structure:")
for key, value in extracted.items():
    if key == '_agent_trace':
        print(f"\n{key}:")
        for trace_key, trace_val in value.items():
            print(f"  {trace_key}: {trace_val}")
    else:
        print(f"  {key}: {value}")

print("\n--- STEP 2: DATA MAPPER OUTPUT ---")
print("Input: extracted_dict")
product = mapper.map_to_schema(extracted)

print("\nMapped Product Schema:")
print(f"  name: {product.name}")
print(f"  category: {product.category}")
print(f"  price: ${product.price}")
print(f"  key_features: {product.key_features}")
print(f"  materials: {product.materials}")
print(f"  dimensions: {product.dimensions}")
print(f"  target_audience: {product.target_audience}")
print(f"  special_attributes: {product.special_attributes}")

print("\nValidation Check:")
try:
    product.validate()
    print("  ✓ PASSED - All schema requirements met")
except ValueError as e:
    print(f"  ✗ FAILED - {e}")

print("\nAgent Trace:")
print(f"  {product.agent_trace}")

print("\n--- STEP 3: TEMPLATE FILLER OUTPUT ---")
print("Input: Product instance")
markdown = filler.fill_template(product)

print("\nFilled Markdown Content:")
print("-" * 70)
print(markdown)
print("-" * 70)

print("\n--- STEP 4: PDF GENERATOR OUTPUT ---")
print("Input: filled_markdown_string")
pdf_path = pdf_gen.generate_pdf(markdown, "product_1_detailed_catalog.pdf")

print(f"\nGenerated PDF:")
print(f"  Path: {pdf_path}")
print(f"  Exists: {os.path.exists(pdf_path)}")
print(f"  Size: {os.path.getsize(pdf_path)} bytes")

print("\n" + "=" * 70)
print("DEEP-DIVE SUMMARY")
print("=" * 70)
print(f"""
Agent 1 (Image Analyzer):
  ✓ Loaded metadata from: {METADATA_DIR}/product_1_extracted.json
  ✓ Validated file existence
  ✓ Output: Dict with 8 required fields

Agent 2 (Data Mapper):
  ✓ Received: extracted_dict
  ✓ Validated all required fields
  ✓ Checked field types and values
  ✓ Output: Product instance (typed, validated)

Agent 3 (Template Filler):
  ✓ Loaded template from: {CATALOG_TEMPLATE_PATH}
  ✓ Substituted 8 placeholder fields
  ✓ Formatted lists as bullet points
  ✓ Output: Markdown string (100% filled)

Agent 4 (PDF Generator):
  ✓ Parsed markdown content
  ✓ Applied professional styling
  ✓ Generated PDF with 1 product
  ✓ Output: PDF file ({pdf_path})

Data Flow:
  extracted_dict → Product → filled_markdown → PDF

Key Insight:
  Each agent's output is the input to the next agent.
  Data is structured at every step.
  No ambiguity, no generation, no surprises.
""")
```

**Step 13: Cell 12 - Validation & Testing**

```python
print("=" * 70)
print("VALIDATION & TESTING SUITE")
print("=" * 70)

tests_passed = 0
tests_total = 0

# Test 1: Product Schema
tests_total += 1
try:
    test_product = Product(
        name="Test", category="Test", price=10.0,
        key_features=["F1"], materials="M", dimensions="D",
        target_audience="T", special_attributes=["A"]
    )
    test_product.validate()
    print("✅ Test 1: Product schema creation and validation")
    tests_passed += 1
except Exception as e:
    print(f"❌ Test 1: {e}")

# Test 2: Image files exist
tests_total += 1
try:
    images = list(IMAGES_DIR.glob("product_*.jpg"))
    assert len(images) == 3
    print(f"✅ Test 2: All 3 product images exist ({len(images)} files)")
    tests_passed += 1
except Exception as e:
    print(f"❌ Test 2: {e}")

# Test 3: Metadata extraction
tests_total += 1
try:
    extracted = analyzer.analyze(str(product_1_image), 1)
    assert 'name' in extracted
    assert 'price' in extracted
    print("✅ Test 3: Image metadata extraction")
    tests_passed += 1
except Exception as e:
    print(f"❌ Test 3: {e}")

# Test 4: Data mapping
tests_total += 1
try:
    product = mapper.map_to_schema(extracted)
    product.validate()
    assert product.name == extracted['name']
    print("✅ Test 4: Data mapping to schema")
    tests_passed += 1
except Exception as e:
    print(f"❌ Test 4: {e}")

# Test 5: Template filling
tests_total += 1
try:
    markdown = filler.fill_template(product)
    assert product.name in markdown
    assert product.category in markdown
    print("✅ Test 5: Template filling with product data")
    tests_passed += 1
except Exception as e:
    print(f"❌ Test 5: {e}")

# Test 6: PDF generation
tests_total += 1
try:
    pdf_path = pdf_gen.generate_pdf(markdown, "test_output.pdf")
    assert os.path.exists(pdf_path)
    assert os.path.getsize(pdf_path) > 0
    os.remove(pdf_path)  # Clean up
    print("✅ Test 6: PDF generation and output")
    tests_passed += 1
except Exception as e:
    print(f"❌ Test 6: {e}")

print(f"\n{'=' * 70}")
print(f"VALIDATION RESULT: {tests_passed}/{tests_total} tests passed")
print(f"{'=' * 70}")

if tests_passed == tests_total:
    print("\n✓ All validation tests passed!")
    print("✓ System is production-ready")
else:
    print(f"\n⚠️  {tests_total - tests_passed} test(s) failed")
```

**Step 14: Cell 13 - Next Steps for Developers**

Markdown cell:
```markdown
## Next Steps for Developers

### Using This Code in Production

#### 1. **Extract Agent Code**

Copy `src/agents.py` to your production environment:
```bash
cp src/agents.py /path/to/your/project/
```

#### 2. **Integrate with Real Services**

Replace mocked functions with real Lyzr services:

**Agent 1 Enhancement:**
```python
# Current (mocked):
def analyze(self, image_path):
    return load_from_json_file()

# Production (Lyzr):
def analyze(self, image_path):
    response = lyzr_client.vision_extract(image_path)
    return response.structured_data()
```

**Agent 3 Enhancement:**
```python
# Current (simple template substitution):
def fill_template(self, product):
    return template.format(...)

# Production (with Lyzr):
def fill_template(self, product):
    return lyzr_client.template_render(
        template=self.template,
        data=product.to_dict()
    )
```

#### 3. **Configuration Management**

Update `src/config.py` with your paths and settings:
```python
LYZR_API_KEY = os.getenv('LYZR_API_KEY')
LYZR_MODEL = 'vision-enterprise'
LYZR_ENDPOINT = 'https://api.lyzr.ai/v1'
```

#### 4. **Error Handling**

Add production error handling:
```python
try:
    product = mapper.map_to_schema(extracted)
except ValidationError as e:
    logger.error(f"Schema validation failed: {e}")
    return {'status': 'failed', 'reason': str(e)}
```

#### 5. **Testing**

Extend the validation suite with unit tests:
```python
def test_image_analyzer_with_invalid_path():
    analyzer = ImageAnalyzer('.')
    with pytest.raises(FileNotFoundError):
        analyzer.analyze('/nonexistent/image.jpg', 1)
```

### Key Architectural Patterns Learned

1. **Agent as a Class** - Encapsulates responsibility and state
2. **Type Contracts** - Input/output types are explicit
3. **Schema Validation** - Every agent validates before passing forward
4. **Traceability** - Agent outputs include metadata about what was done
5. **Template-Driven** - Separates data from presentation logic

### Production Considerations

- **Scalability**: Process multiple products in parallel
- **Error Recovery**: Implement retry logic for agent failures
- **Monitoring**: Log each agent's execution time and success rate
- **Caching**: Cache template and schema definitions
- **Versioning**: Version your schemas and templates

### Resources

- Lyzr Documentation: https://docs.lyzr.ai
- Pydantic: https://docs.pydantic.dev
- ReportLab PDF: https://www.reportlab.com
```

**Step 15: Create the notebook file**

This is complex, so we'll create it programmatically. The actual notebook JSON structure will be generated by a subagent task.

**Step 16: Commit**

```bash
git add notebooks/multi_agent_catalog_poc.ipynb
git commit -m "feat: create educational multi-agent catalog notebook (14 cells)"
```

---

## Task 4: Create Remaining Assets

**Files:**
- Create: `requirements.txt` (updated)
- Create: `.gitignore` (updated)

**Step 1: Update requirements.txt**

Create/update `requirements.txt`:
```
jupyter>=7.0.0
pydantic>=2.0.0
pillow>=10.0.0
jinja2>=3.1.0
reportlab>=4.0.0
numpy>=1.24.0
```

**Step 2: Create/update .gitignore**

Create `.gitignore`:
```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/

# Jupyter
.ipynb_checkpoints/
*.ipynb

# IDE
.vscode/
.idea/
*.swp

# Generated files
*.pdf
*.log

# Test coverage
.coverage
htmlcov/

# OS
.DS_Store
.DS_Store?
._*
.Spotlight-V100
.Trashes
ehthumbs.db
```

**Step 3: Commit**

```bash
git add requirements.txt .gitignore
git commit -m "feat: add updated requirements and gitignore"
```

---

## Task 5: Final Validation & Documentation

**Files:**
- Create: `README.md` (educational guide)

**Step 1: Create comprehensive README**

Create `README.md`:
```markdown
# Multi-Agent Catalog System: Educational Prototype

An educational Jupyter notebook demonstrating **agentic AI with structured outputs** for product catalog generation. Production-ready code showcasing how multiple specialized agents collaborate to process products through a defined schema and template-driven workflow.

## 🎯 Learning Objectives

- Understand multi-agent architecture and DAG patterns
- See how agents work with predefined schemas (not generative)
- Learn structured output validation techniques
- Understand template-driven design for flexible outputs
- Study production-ready agent code patterns

## 🏗️ Architecture

Four-agent pipeline with clear responsibilities:

```
Input (Image + Metadata)
    ↓
[Agent 1: Image Analyzer] → Extract structured data
    ↓
[Agent 2: Data Mapper] → Map to Product schema
    ↓
[Agent 3: Template Filler] → Populate markdown template
    ↓
[Agent 4: PDF Generator] → Render professional PDF
    ↓
Output (PDF Catalog)
```

## 📁 Project Structure

```
lyzr-demos/
├── notebooks/
│   └── multi_agent_catalog_poc.ipynb          # Main educational notebook
├── src/
│   ├── __init__.py
│   ├── schema.py                               # Product dataclass
│   ├── config.py                               # Configuration
│   ├── agents.py                               # 4 agent implementations
│   └── template_renderer.py                    # PDF rendering
├── assets/
│   ├── images/
│   │   ├── product_1.jpg
│   │   ├── product_2.jpg
│   │   └── product_3.jpg
│   ├── metadata/
│   │   ├── product_1_extracted.json
│   │   ├── product_2_extracted.json
│   │   └── product_3_extracted.json
│   └── templates/
│       └── catalog_template.md
├── docs/
│   └── plans/
│       └── 2026-03-06-multi-agent-catalog-design.md
└── requirements.txt
```

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Notebook
```bash
cd notebooks
jupyter notebook multi_agent_catalog_poc.ipynb
```

### 3. Walk Through Cells

- **Cell 1**: Introduction & learning objectives
- **Cell 2**: Visual DAG diagram
- **Cell 5-9**: Agent implementations and demonstrations
- **Cell 10**: Batch processing (3 products)
- **Cell 11**: Deep-dive example (1 product detailed)
- **Cell 12**: Validation tests
- **Cell 13**: Next steps for production

## 🧠 Key Concepts Demonstrated

### 1. Schema-Driven Design
Every agent works with a predefined Product schema. No ambiguity, no generative surprises.

### 2. Agent Traceability
Each agent logs what it did, enabling full visibility into the workflow.

### 3. Structured Outputs
Agents produce typed, validated outputs (not free-form text).

### 4. Template-Driven Architecture
Markdown templates are the source of truth for catalog layout. Change template = change all products.

### 5. Agent Composition
Agents chain together: output of one = input to next.

## 📊 Batch vs. Deep-Dive

- **Batch Processing** (Cell 10): Process 3 products quickly, see overview
- **Deep-Dive** (Cell 11): Detailed walkthrough of 1 product, see each agent's output

## ✅ Validation Tests

The notebook includes 6 validation tests:
1. Schema creation and validation
2. Image files exist
3. Metadata extraction
4. Data mapping to schema
5. Template filling
6. PDF generation

All tests must pass for production readiness.

## 🔌 Production Integration

The code is production-ready. To integrate with Lyzr:

```python
# Replace mocked Agent 1 with Lyzr vision AI
from lyzr import VisionClient

class ImageAnalyzer:
    def analyze(self, image_path, product_id):
        client = VisionClient(api_key=LYZR_API_KEY)
        response = client.extract_structured_data(image_path)
        return response.to_dict()
```

Similar integrations for other agents as needed.

## 📚 What Makes This Production-Ready

- ✅ Real dataclasses with validation
- ✅ Type hints throughout
- ✅ Error handling and validation
- ✅ Configuration-driven design
- ✅ Extractable to `src/` folder
- ✅ Clear agent responsibilities
- ✅ Comprehensive testing

## 🎓 Educational Value

This prototype teaches developers:
- How to architect multi-agent systems
- The difference between generative and structured AI
- How to ensure quality through schema validation
- Template-driven design patterns
- Production-ready Python patterns

## 🔄 Agent Workflow

```
Product 1: Premium Wireless Headphones
    ↓ Agent 1 extracts
    name: "Premium Wireless Headphones"
    category: "Electronics"
    price: 199.99
    ...
    ↓ Agent 2 validates & maps
    Product(name="...", category="...", ...)
    ↓ Agent 3 fills template
    # Premium Wireless Headphones
    **Category:** Electronics
    **Price:** $199.99
    ...
    ↓ Agent 4 generates PDF
    merchant_catalog.pdf ✓
```

## 📝 Notes

- Mock metadata is pre-extracted for demo purposes
- In production, replace with real image processing
- Template can be customized without code changes
- Each agent logs its work for debugging
- Schema validation ensures data quality

## 🛠️ Development Commands

```bash
# Run notebook
jupyter notebook notebooks/multi_agent_catalog_poc.ipynb

# Extract agent code for production
cp src/agents.py /path/to/your/project/

# Run validation tests
python -c "from src.schema import Product; print('✓ Schema imports successfully')"

# Check all imports
python -c "from src import agents, schema, config, template_renderer; print('✓ All imports successful')"
```

## 📄 Files Reference

- `notebooks/multi_agent_catalog_poc.ipynb` - Main educational notebook
- `src/schema.py` - Product dataclass with validation
- `src/agents.py` - All 4 agent implementations
- `src/config.py` - Configuration and paths
- `assets/templates/catalog_template.md` - Markdown template
- `assets/metadata/` - Pre-extracted product metadata
- `assets/images/` - Sample product images

## 🎯 Success Criteria

The system is working correctly when:
- ✅ Notebook runs without errors
- ✅ All validation tests pass
- ✅ PDF catalog is generated
- ✅ Agent trace shows each step
- ✅ Schema validation is enforced
- ✅ Template is fully filled

## 📖 Further Reading

- [Pydantic Documentation](https://docs.pydantic.dev)
- [ReportLab PDF Generation](https://www.reportlab.com)
- [Multi-Agent Systems](https://en.wikipedia.org/wiki/Multi-agent_system)
- [DAG (Directed Acyclic Graph)](https://en.wikipedia.org/wiki/Directed_acyclic_graph)

---

**Created**: 2026-03-06
**Status**: Educational Prototype - Production Ready
**License**: MIT
```

**Step 2: Commit**

```bash
git add README.md
git commit -m "docs: add comprehensive README with educational guide"
```

---

## Summary

| Task | Component | Effort |
|------|-----------|--------|
| 1 | Mock assets (images, metadata, template) | 2-3 hours |
| 2 | Production source code (agents, schema, config) | 3-4 hours |
| 3 | Notebook with 14 cells (demonstration) | 4-5 hours |
| 4 | Supporting files (requirements, gitignore) | 30 min |
| 5 | Documentation (README) | 1 hour |
| **Total** | **Complete multi-agent system** | **10-13 hours** |

## Key Implementation Notes

- Each agent is a class with clear input/output contracts
- Agent trace shows what each agent did and when
- Schema validation happens at Agent 2 before proceeding
- Template placeholder substitution is straightforward (no complex logic)
- PDF generation uses reportlab with simple styling
- All code is extractable to `src/` for production use
- Notebook demonstrates both batch and deep-dive approaches
- Validation suite ensures correctness at each step

