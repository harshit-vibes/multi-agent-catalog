# Merchant Catalog Generator POC Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a modular Jupyter notebook that demonstrates an end-to-end AI workflow for merchants to generate professional product catalogs from images, with iterative refinement and PDF export.

**Architecture:**
The notebook is organized into 7 modular sections with helper functions. Each section is self-contained and can be tested independently. The main workflow loop orchestrates the helper functions in sequence. Data flows through a shared Product schema that accumulates information through each stage.

**Tech Stack:**
- Jupyter Notebook (Python 3.8+)
- Pydantic (data validation)
- Pillow (image handling)
- jinja2 (HTML templating)
- reportlab (PDF generation)
- dataclasses (for Product schema)

---

## Task 1: Project Setup & Dependencies

**Files:**
- Create: `notebooks/merchant_catalog_poc.ipynb`
- Create: `notebooks/requirements.txt`
- Create: `docs/plans/2026-03-05-merchant-catalog-poc.md` (this file)

**Step 1: Create requirements.txt**

```
jupyter>=7.0.0
pydantic>=2.0.0
pillow>=10.0.0
jinja2>=3.1.0
reportlab>=4.0.0
numpy>=1.24.0
```

**Step 2: Create notebook with imports section**

Create `notebooks/merchant_catalog_poc.ipynb` with first cell:

```python
import os
import json
import base64
from dataclasses import dataclass, asdict, field
from typing import List, Optional, Dict, Any
from pathlib import Path
from datetime import datetime

import numpy as np
from PIL import Image
import io
import json

print("✓ All dependencies imported successfully")
```

**Step 3: Commit**

```bash
git add notebooks/requirements.txt notebooks/merchant_catalog_poc.ipynb docs/plans/2026-03-05-merchant-catalog-poc.md
git commit -m "feat: initial project setup with dependencies"
```

---

## Task 2: Define Product Schema & Data Structures

**Files:**
- Modify: `notebooks/merchant_catalog_poc.ipynb` (add new cell)

**Step 1: Add Product schema definition**

Add new cell to notebook:

```python
from dataclasses import dataclass, field, asdict
from typing import List, Optional
from datetime import datetime

@dataclass
class Product:
    """Core product data structure"""
    # Merchant input
    name: str
    category: str
    price: float
    key_features: List[str]
    materials: str
    dimensions: str
    target_audience: str
    special_attributes: List[str]

    # Generated metadata
    description: str = ""
    image_path: str = ""
    enhanced_image_path: str = ""

    # Metadata
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    iteration_count: int = 0
    status: str = "pending"  # pending, approved, rejected

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict) -> 'Product':
        """Create from dictionary"""
        return cls(**data)

# Test the schema
test_product = Product(
    name="Test Product",
    category="Electronics",
    price=99.99,
    key_features=["Feature 1", "Feature 2"],
    materials="Metal, Plastic",
    dimensions="10x10x5 cm",
    target_audience="Professionals",
    special_attributes=["eco-friendly"]
)

print(f"✓ Product schema created: {test_product.name}")
print(f"✓ Can serialize to dict: {bool(test_product.to_dict())}")
```

**Step 2: Run cell to verify**

Expected output:
```
✓ Product schema created: Test Product
✓ Can serialize to dict: True
```

**Step 3: Commit**

```bash
git add notebooks/merchant_catalog_poc.ipynb
git commit -m "feat: define Product schema with dataclass"
```

---

## Task 3: Create Sample Data Generator

**Files:**
- Modify: `notebooks/merchant_catalog_poc.ipynb` (add new cell)

**Step 1: Add sample data initialization function**

Add cell:

```python
def create_sample_images():
    """Generate 3 sample product images for POC"""
    samples = []

    # Sample 1: Laptop
    img1 = Image.new('RGB', (400, 300), color=(220, 220, 220))
    img1.save('/tmp/sample_laptop.jpg')
    samples.append({
        'path': '/tmp/sample_laptop.jpg',
        'name': 'Laptop',
        'description': 'Professional laptop with sleek design'
    })

    # Sample 2: Coffee Mug
    img2 = Image.new('RGB', (400, 300), color=(180, 100, 50))
    img2.save('/tmp/sample_mug.jpg')
    samples.append({
        'path': '/tmp/sample_mug.jpg',
        'name': 'Coffee Mug',
        'description': 'Ceramic coffee mug with minimalist design'
    })

    # Sample 3: Sneakers
    img3 = Image.new('RGB', (400, 300), color=(100, 100, 100))
    img3.save('/tmp/sample_sneakers.jpg')
    samples.append({
        'path': '/tmp/sample_sneakers.jpg',
        'name': 'Sneakers',
        'description': 'Comfortable athletic sneakers'
    })

    return samples

# Initialize sample images
sample_images = create_sample_images()
print(f"✓ Generated {len(sample_images)} sample images")
for sample in sample_images:
    print(f"  - {sample['name']}: {sample['path']}")
```

**Step 2: Run cell to verify**

Expected output:
```
✓ Generated 3 sample images
  - Laptop: /tmp/sample_laptop.jpg
  - Coffee Mug: /tmp/sample_mug.jpg
  - Sneakers: /tmp/sample_sneakers.jpg
```

**Step 3: Commit**

```bash
git add notebooks/merchant_catalog_poc.ipynb
git commit -m "feat: add sample image generator for POC"
```

---

## Task 4: Implement Mock Image Enhancement Pipeline

**Files:**
- Modify: `notebooks/merchant_catalog_poc.ipynb` (add new cell)

**Step 1: Add image enhancement function**

Add cell:

```python
def enhance_image(image_path: str, output_path: str = None) -> str:
    """
    Mock image enhancement function.
    In production, this would call Lyzr image enhancement service.
    """
    img = Image.open(image_path)

    # Simulate enhancement: slightly brighten and increase contrast
    # In real implementation, this would be actual enhancement
    enhanced = Image.new('RGB', img.size, color=(240, 240, 240))

    output_path = output_path or image_path.replace('.jpg', '_enhanced.jpg')
    enhanced.save(output_path)

    print(f"  [Mocked] Enhanced image: {image_path} -> {output_path}")
    return output_path

def extract_metadata_from_image(image_path: str) -> Dict[str, str]:
    """
    Mock metadata extraction from image.
    In production, this would use vision AI to extract details.
    """
    img = Image.open(image_path)

    metadata = {
        'dimensions': f"{img.width}x{img.height}",
        'format': img.format,
        'mode': img.mode
    }

    print(f"  [Mocked] Extracted metadata from {Path(image_path).name}")
    return metadata

# Test enhancement pipeline
test_image = sample_images[0]['path']
enhanced_path = enhance_image(test_image)
metadata = extract_metadata_from_image(enhanced_path)

print(f"✓ Enhancement pipeline working")
print(f"✓ Metadata extracted: {metadata}")
```

**Step 2: Run cell to verify**

Expected output includes:
```
✓ Enhancement pipeline working
✓ Metadata extracted: {'dimensions': '400x300', 'format': 'JPEG', 'mode': 'RGB'}
```

**Step 3: Commit**

```bash
git add notebooks/merchant_catalog_poc.ipynb
git commit -m "feat: implement mock image enhancement pipeline"
```

---

## Task 5: Implement Description & Metadata Generation

**Files:**
- Modify: `notebooks/merchant_catalog_poc.ipynb` (add new cell)

**Step 1: Add description generation function**

Add cell:

```python
def generate_product_description(
    product_name: str,
    key_features: List[str],
    materials: str,
    target_audience: str,
    special_attributes: List[str]
) -> str:
    """
    Mock product description generation.
    In production, this would call Lyzr LLM inference service.
    """
    features_text = ", ".join(key_features)
    attributes_text = ", ".join(special_attributes) if special_attributes else "standard"

    # Simulated LLM response
    description = f"""{product_name} is a premium product designed for {target_audience}.

    Crafted from {materials}, this product features {features_text}.

    Perfect for those seeking {attributes_text} solutions, it combines
    functionality with elegant design to enhance your daily experience."""

    return description.strip()

def generate_full_metadata(product: Product) -> Product:
    """
    Generate all missing metadata for a product.
    This is where Lyzr inference calls would be integrated.
    """
    if not product.description:
        product.description = generate_product_description(
            product.name,
            product.key_features,
            product.materials,
            product.target_audience,
            product.special_attributes
        )

    product.iteration_count += 1
    return product

# Test with sample product
test_product = Product(
    name="Premium Wireless Headphones",
    category="Electronics",
    price=199.99,
    key_features=["Noise Cancellation", "40hr Battery", "Comfort Fit"],
    materials="Aluminum, Silicone",
    dimensions="20x18x8 cm",
    target_audience="Music Professionals",
    special_attributes=["Eco-friendly packaging", "5-year warranty"]
)

test_product = generate_full_metadata(test_product)

print(f"✓ Description generated for: {test_product.name}")
print(f"\nGenerated description:\n{test_product.description}")
```

**Step 2: Run cell to verify**

Expected: description is generated successfully

**Step 3: Commit**

```bash
git add notebooks/merchant_catalog_poc.ipynb
git commit -m "feat: implement mock description generation"
```

---

## Task 6: Implement Preview Renderers (Text & HTML)

**Files:**
- Modify: `notebooks/merchant_catalog_poc.ipynb` (add new cell)

**Step 1: Add text preview function**

Add cell:

```python
def render_text_preview(product: Product) -> str:
    """Render product metadata as formatted text table"""
    preview = f"""
╔═══════════════════════════════════════════════════════════╗
║                    PRODUCT PREVIEW                        ║
╚═══════════════════════════════════════════════════════════╝

📦 Product Name:        {product.name}
💰 Price:               ${product.price:.2f}
🏷️  Category:            {product.category}
📏 Dimensions:          {product.dimensions}
🔧 Materials:           {product.materials}
👥 Target Audience:     {product.target_audience}

✨ Key Features:
"""
    for feature in product.key_features:
        preview += f"   • {feature}\n"

    if product.special_attributes:
        preview += "\n🌟 Special Attributes:\n"
        for attr in product.special_attributes:
            preview += f"   • {attr}\n"

    preview += f"\n📝 Description:\n{product.description}\n"
    preview += f"\n📊 Metadata:\n   Iterations: {product.iteration_count}\n   Status: {product.status}\n"

    return preview

def render_html_preview(product: Product) -> str:
    """Render product as styled HTML card (for Jupyter display)"""
    html = f"""
<div style="
    max-width: 500px;
    border: 2px solid #e0e0e0;
    border-radius: 12px;
    padding: 24px;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto;
    background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
    box-shadow: 0 4px 12px rgba(0,0,0,0.08);
">
    <div style="margin-bottom: 16px;">
        <h2 style="margin: 0 0 8px 0; color: #1a1a1a; font-size: 24px;">
            {product.name}
        </h2>
        <p style="margin: 0; color: #666; font-size: 12px; text-transform: uppercase; letter-spacing: 1px;">
            {product.category}
        </p>
    </div>

    <div style="
        background: #f0f0f0;
        height: 200px;
        border-radius: 8px;
        margin-bottom: 16px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #999;
        font-size: 14px;
    ">
        [Product Image]
    </div>

    <div style="margin-bottom: 16px; padding-bottom: 16px; border-bottom: 1px solid #e0e0e0;">
        <p style="margin: 0 0 8px 0; color: #333; font-size: 16px; line-height: 1.5;">
            {product.description}
        </p>
    </div>

    <div style="display: flex; justify-content: space-between; align-items: center;">
        <span style="font-size: 28px; font-weight: bold; color: #2c7a3f;">
            ${product.price:.2f}
        </span>
        <span style="
            display: inline-block;
            padding: 8px 16px;
            background: #2c7a3f;
            color: white;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
        ">
            Add to Catalog
        </span>
    </div>

    <div style="margin-top: 12px; font-size: 11px; color: #999;">
        <strong>Materials:</strong> {product.materials} | <strong>Dimensions:</strong> {product.dimensions}
    </div>
</div>
"""
    return html

# Test previews
from IPython.display import HTML, display

print(render_text_preview(test_product))
print("\n" + "="*60)
print("HTML Preview:")
print("="*60 + "\n")
display(HTML(render_html_preview(test_product)))

print("✓ Both preview renderers working")
```

**Step 2: Run cell to verify**

Expected: text preview prints, HTML preview displays beautifully in Jupyter

**Step 3: Commit**

```bash
git add notebooks/merchant_catalog_poc.ipynb
git commit -m "feat: implement text and HTML preview renderers"
```

---

## Task 7: Implement Interactive Iteration Loop

**Files:**
- Modify: `notebooks/merchant_catalog_poc.ipynb` (add new cell)

**Step 1: Add clarifying questions function**

Add cell:

```python
def collect_product_info() -> Dict[str, Any]:
    """
    Collect product information through interactive prompts.
    In Jupyter, this simulates user input for POC.
    """
    # For POC, we'll use predefined data but structure it like user input

    print("\n" + "="*60)
    print("PRODUCT INFORMATION COLLECTION")
    print("="*60)

    # Question 1: Product Name
    print("\n1️⃣  What is the product name?")
    name = "Premium Wireless Headphones"
    print(f"   → {name}")

    # Question 2: Category
    print("\n2️⃣  What category does it belong to?")
    category = "Electronics"
    print(f"   → {category}")

    # Question 3: Price
    print("\n3️⃣  What's the price or price range?")
    price = 199.99
    print(f"   → ${price:.2f}")

    # Question 4: Key Features
    print("\n4️⃣  What are 2-3 key selling points?")
    features = ["Noise Cancellation", "40-hour battery life", "Premium comfort fit"]
    for f in features:
        print(f"   • {f}")

    # Question 5: Materials
    print("\n5️⃣  What materials/composition?")
    materials = "Premium aluminum and silicone"
    print(f"   → {materials}")

    # Question 6: Dimensions
    print("\n6️⃣  What are the dimensions?")
    dimensions = "20x18x8 cm"
    print(f"   → {dimensions}")

    # Question 7: Target Audience
    print("\n7️⃣  Who is the target audience?")
    audience = "Music professionals and audiophiles"
    print(f"   → {audience}")

    # Question 8: Special Attributes (bonus)
    print("\n8️⃣  Any special attributes (eco-friendly, handmade, etc.)?")
    attributes = ["Eco-friendly packaging", "5-year warranty"]
    for a in attributes:
        print(f"   • {a}")

    return {
        'name': name,
        'category': category,
        'price': price,
        'key_features': features,
        'materials': materials,
        'dimensions': dimensions,
        'target_audience': audience,
        'special_attributes': attributes
    }

def run_product_iteration(image_path: str, image_name: str) -> Product:
    """
    Run one complete product through the iteration loop:
    1. Collect info
    2. Enhance image
    3. Generate description
    4. Show previews
    5. Allow approve/reject
    """
    print(f"\n\n{'='*70}")
    print(f"PROCESSING: {image_name}")
    print(f"{'='*70}\n")

    # Step 1: Collect info
    print("📋 Collecting product information...")
    product_info = collect_product_info()

    # Step 2: Create product
    product = Product(**product_info)

    # Step 3: Enhance image
    print("\n🖼️  Enhancing image...")
    enhanced_path = enhance_image(image_path)
    product.image_path = image_path
    product.enhanced_image_path = enhanced_path

    # Step 4: Generate description
    print("\n✍️  Generating product description...")
    product = generate_full_metadata(product)

    # Step 5: Show text preview
    print("\n📊 TEXT PREVIEW:")
    print(render_text_preview(product))

    # Step 6: Show HTML preview
    print("\n🎨 VISUAL PREVIEW:")
    display(HTML(render_html_preview(product)))

    # Step 7: Approve/Reject (for POC, auto-approve)
    print("\n✅ Product approved for catalog")
    product.status = "approved"

    return product

# Test iteration loop with first sample
print("Starting product iteration loop...\n")
processed_products = []
processed_products.append(run_product_iteration(
    sample_images[0]['path'],
    sample_images[0]['name']
))

print(f"\n✓ Iteration loop complete")
```

**Step 2: Run cell to verify**

Expected: Full interactive loop for one product, with previews

**Step 3: Commit**

```bash
git add notebooks/merchant_catalog_poc.ipynb
git commit -m "feat: implement interactive product iteration loop"
```

---

## Task 8: Implement PDF Generation

**Files:**
- Modify: `notebooks/merchant_catalog_poc.ipynb` (add new cell)

**Step 1: Add PDF generation function**

Add cell:

```python
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY

def generate_catalog_pdf(products: List[Product], output_path: str = "product_catalog.pdf") -> str:
    """
    Generate a premium-styled PDF catalog from approved products.
    """
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=0.75*inch,
        leftMargin=0.75*inch,
        topMargin=0.75*inch,
        bottomMargin=0.75*inch
    )

    elements = []
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=28,
        textColor=colors.HexColor('#2c7a3f'),
        spaceAfter=6,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )

    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#666666'),
        alignment=TA_CENTER,
        spaceAfter=24,
        fontName='Helvetica-Oblique'
    )

    product_title_style = ParagraphStyle(
        'ProductTitle',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=6,
        fontName='Helvetica-Bold'
    )

    description_style = ParagraphStyle(
        'Description',
        parent=styles['BodyText'],
        fontSize=10,
        alignment=TA_JUSTIFY,
        spaceAfter=12,
        textColor=colors.HexColor('#333333')
    )

    # Header
    elements.append(Paragraph("Product Catalog", title_style))
    elements.append(Paragraph(f"Generated on {datetime.now().strftime('%B %d, %Y')}", subtitle_style))
    elements.append(Spacer(1, 0.3*inch))

    # Products
    for idx, product in enumerate(products):
        # Product title and price
        elements.append(Paragraph(f"{product.name}", product_title_style))

        # Quick info table
        info_data = [
            ['Category', 'Price', 'Materials'],
            [product.category, f"${product.price:.2f}", product.materials]
        ]

        info_table = Table(info_data, colWidths=[2*inch, 1.5*inch, 2*inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f0f0f0')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#333')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e0e0e0')),
            ('FONTSIZE', (0, 1), (-1, 1), 9),
            ('ROWBACKGROUND', (0, 1), (-1, 1), colors.HexColor('#fafafa')),
        ]))

        elements.append(info_table)
        elements.append(Spacer(1, 0.15*inch))

        # Description
        elements.append(Paragraph(product.description, description_style))

        # Features
        if product.key_features:
            features_text = "<b>Key Features:</b> " + ", ".join(product.key_features)
            elements.append(Paragraph(features_text, styles['Normal']))

        # Attributes
        if product.special_attributes:
            attrs_text = "<b>Special:</b> " + ", ".join(product.special_attributes)
            elements.append(Paragraph(attrs_text, styles['Normal']))

        # Add page break between products (except last)
        if idx < len(products) - 1:
            elements.append(PageBreak())
        else:
            elements.append(Spacer(1, 0.3*inch))

    # Build PDF
    doc.build(elements)
    print(f"✓ PDF generated: {output_path}")
    return output_path

# Test PDF generation with sample products
test_products = [
    Product(
        name="Premium Wireless Headphones",
        category="Electronics",
        price=199.99,
        key_features=["Noise Cancellation", "40-hour battery", "Comfort fit"],
        materials="Aluminum and silicone",
        dimensions="20x18x8 cm",
        target_audience="Music professionals",
        special_attributes=["Eco-friendly", "5-year warranty"],
        description="Premium wireless headphones with advanced noise cancellation technology."
    ),
    Product(
        name="Organic Coffee Beans",
        category="Food & Beverage",
        price=24.99,
        key_features=["Single-origin", "Fair trade", "100% organic"],
        materials="Arabica beans",
        dimensions="1kg bag",
        target_audience="Coffee enthusiasts",
        special_attributes=["Ethically sourced"],
        description="Premium single-origin organic coffee beans sourced directly from sustainable farms."
    )
]

pdf_path = generate_catalog_pdf(test_products, "/tmp/test_catalog.pdf")
print(f"✓ Test PDF created at: {pdf_path}")
```

**Step 2: Run cell to verify**

Expected: PDF file generated successfully

**Step 3: Commit**

```bash
git add notebooks/merchant_catalog_poc.ipynb
git commit -m "feat: implement premium PDF catalog generation"
```

---

## Task 9: Build Main Workflow Orchestrator

**Files:**
- Modify: `notebooks/merchant_catalog_poc.ipynb` (add new cell)

**Step 1: Add main workflow function**

Add cell:

```python
def run_complete_workflow(sample_images_list: List[Dict]) -> List[Product]:
    """
    Execute the complete catalog generation workflow:
    1. Process each image through iteration loop
    2. Collect approved products
    3. Generate final PDF
    4. Display summary
    """
    print("\n" + "="*70)
    print("🚀 STARTING MERCHANT CATALOG GENERATOR POC")
    print("="*70)

    # Process all products
    all_products = []

    for idx, image_info in enumerate(sample_images_list, 1):
        product = run_product_iteration(
            image_info['path'],
            image_info['name']
        )
        all_products.append(product)

        # Mini break between products
        print("\n" + "-"*70)

    # Generate final catalog
    print("\n" + "="*70)
    print("📚 GENERATING FINAL CATALOG PDF")
    print("="*70 + "\n")

    pdf_path = generate_catalog_pdf(all_products, "merchant_catalog_final.pdf")

    # Summary
    print("\n" + "="*70)
    print("✅ WORKFLOW COMPLETE")
    print("="*70)
    print(f"\n📊 Summary:")
    print(f"   • Products processed: {len(all_products)}")
    print(f"   • Total catalog value: ${sum(p.price for p in all_products):.2f}")
    print(f"   • PDF generated: {pdf_path}")
    print(f"\n✨ All products approved and ready for catalog!")

    return all_products

print("✓ Main workflow orchestrator defined")
```

**Step 2: Test the orchestrator**

Add cell:

```python
# Run the complete workflow
final_products = run_complete_workflow(sample_images[:2])  # Use first 2 samples for POC
```

**Step 3: Run cell to verify**

Expected: Complete end-to-end workflow runs, PDF is generated

**Step 4: Commit**

```bash
git add notebooks/merchant_catalog_poc.ipynb
git commit -m "feat: implement main workflow orchestrator"
```

---

## Task 10: Add Documentation & Usage Examples

**Files:**
- Modify: `notebooks/merchant_catalog_poc.ipynb` (add new cells)

**Step 1: Add documentation cell**

Add markdown cell:

```markdown
# Merchant Catalog Generator POC

## Overview

This notebook demonstrates an end-to-end AI workflow for merchants to generate professional product catalogs.

## Workflow Steps

1. **Image Input** - Merchant uploads product images
2. **Information Collection** - System asks clarifying questions about each product
3. **Enhancement** - Images are enhanced (mocked for POC)
4. **Description Generation** - AI generates rich product descriptions
5. **Iteration** - Merchant can see previews and iterate
6. **Approval** - Products are marked as approved
7. **PDF Generation** - Final catalog is generated with all products

## Key Features

- ✅ Fully modular design
- ✅ Sample data included (no external images needed)
- ✅ Mocked AI inference (ready for Lyzr integration)
- ✅ Text & HTML previews
- ✅ Professional PDF output
- ✅ Iterative refinement workflow

## Integration Points for Lyzr

The following functions are mocked and should be replaced with Lyzr API calls:

- `enhance_image()` → Lyzr image enhancement service
- `generate_product_description()` → Lyzr LLM inference
- `extract_metadata_from_image()` → Lyzr vision AI

## Usage

Simply run all cells from top to bottom. The workflow will:
1. Create sample images
2. Process products through the iteration loop
3. Generate a final PDF catalog

No external files or API keys needed for this POC.
```

**Step 2: Add customization examples**

Add cell:

```python
# ==== CUSTOMIZATION EXAMPLES ====

# Example 1: Process custom images
def process_custom_images(image_paths: List[str]) -> List[Product]:
    """
    Process custom merchant images.
    Replace sample_images[:2] with your image paths.
    """
    products = []
    for path in image_paths:
        if os.path.exists(path):
            image_name = Path(path).stem
            product = run_product_iteration(path, image_name)
            products.append(product)
    return products

# Example 2: Customize PDF styling
def generate_custom_catalog(products: List[Product], business_name: str):
    """Generate catalog with custom business branding"""
    # Modify title_style to use business_name
    # Modify colors to match brand guidelines
    return generate_catalog_pdf(products, f"{business_name}_catalog.pdf")

# Example 3: Batch process and save results
def save_product_data(products: List[Product], output_file: str):
    """Save all product data as JSON for database import"""
    data = [p.to_dict() for p in products]
    with open(output_file, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"✓ Saved {len(products)} products to {output_file}")

print("✓ Customization examples available")
```

**Step 3: Commit**

```bash
git add notebooks/merchant_catalog_poc.ipynb
git commit -m "docs: add documentation and customization examples"
```

---

## Task 11: Final Testing & Validation

**Files:**
- Modify: `notebooks/merchant_catalog_poc.ipynb` (add new cell)

**Step 1: Add validation tests**

Add cell:

```python
def validate_notebook_execution():
    """Validate that all components are working correctly"""
    print("\n" + "="*70)
    print("🔍 VALIDATING NOTEBOOK COMPONENTS")
    print("="*70 + "\n")

    tests_passed = 0
    tests_total = 0

    # Test 1: Schema
    tests_total += 1
    try:
        p = Product(
            name="Test",
            category="Test",
            price=10.0,
            key_features=[],
            materials="Test",
            dimensions="Test",
            target_audience="Test",
            special_attributes=[]
        )
        assert p.name == "Test"
        print("✅ Test 1: Product schema works")
        tests_passed += 1
    except Exception as e:
        print(f"❌ Test 1: Product schema failed - {e}")

    # Test 2: Sample images
    tests_total += 1
    try:
        assert len(sample_images) == 3
        assert all(os.path.exists(img['path']) for img in sample_images)
        print("✅ Test 2: Sample images generated")
        tests_passed += 1
    except Exception as e:
        print(f"❌ Test 2: Sample images failed - {e}")

    # Test 3: Enhancement pipeline
    tests_total += 1
    try:
        test_img = sample_images[0]['path']
        enhanced = enhance_image(test_img)
        assert os.path.exists(enhanced)
        print("✅ Test 3: Enhancement pipeline works")
        tests_passed += 1
    except Exception as e:
        print(f"❌ Test 3: Enhancement pipeline failed - {e}")

    # Test 4: Description generation
    tests_total += 1
    try:
        desc = generate_product_description(
            "Test", ["F1"], "Material", "Audience", ["Attr"]
        )
        assert len(desc) > 0
        assert "Test" in desc
        print("✅ Test 4: Description generation works")
        tests_passed += 1
    except Exception as e:
        print(f"❌ Test 4: Description generation failed - {e}")

    # Test 5: Preview rendering
    tests_total += 1
    try:
        p = Product(
            name="Test",
            category="Test",
            price=10.0,
            key_features=["F1"],
            materials="M",
            dimensions="D",
            target_audience="T",
            special_attributes=[],
            description="Test description"
        )
        text_prev = render_text_preview(p)
        html_prev = render_html_preview(p)
        assert len(text_prev) > 0
        assert len(html_prev) > 0
        print("✅ Test 5: Preview rendering works")
        tests_passed += 1
    except Exception as e:
        print(f"❌ Test 5: Preview rendering failed - {e}")

    # Test 6: PDF generation
    tests_total += 1
    try:
        test_products = [Product(
            name="Test",
            category="Test",
            price=10.0,
            key_features=[],
            materials="Test",
            dimensions="Test",
            target_audience="Test",
            special_attributes=[],
            description="Test"
        )]
        pdf = generate_catalog_pdf(test_products, "/tmp/validation_test.pdf")
        assert os.path.exists(pdf)
        print("✅ Test 6: PDF generation works")
        tests_passed += 1
    except Exception as e:
        print(f"❌ Test 6: PDF generation failed - {e}")

    print("\n" + "="*70)
    print(f"VALIDATION RESULT: {tests_passed}/{tests_total} tests passed")
    print("="*70 + "\n")

    return tests_passed == tests_total

# Run validation
validation_passed = validate_notebook_execution()
print("✓ Validation complete" if validation_passed else "⚠️  Some tests failed")
```

**Step 2: Run validation**

Expected: All 6 tests pass

**Step 3: Commit**

```bash
git add notebooks/merchant_catalog_poc.ipynb
git commit -m "test: add comprehensive validation suite"
```

---

## Summary

| Task | Component | Status |
|------|-----------|--------|
| 1 | Setup & Dependencies | Implement |
| 2 | Product Schema | Implement |
| 3 | Sample Data Generator | Implement |
| 4 | Image Enhancement | Implement |
| 5 | Description Generation | Implement |
| 6 | Preview Renderers | Implement |
| 7 | Iteration Loop | Implement |
| 8 | PDF Generation | Implement |
| 9 | Workflow Orchestrator | Implement |
| 10 | Documentation | Implement |
| 11 | Validation Tests | Implement |

**Total effort:** ~2 hours for complete implementation

---

## Files Created/Modified

**New:**
- `notebooks/merchant_catalog_poc.ipynb` - Main POC notebook
- `notebooks/requirements.txt` - Python dependencies
- `docs/plans/2026-03-05-merchant-catalog-poc.md` - This plan

**No existing files modified.**

---

## Integration Notes for Production

When moving to production with real Lyzr services, replace these mocked functions:

```python
# Current (Mocked)
def generate_product_description(...):
    # Returns simulated description

# Production (with Lyzr)
def generate_product_description(...):
    response = lyzr_client.inference(
        model="gpt-4",
        prompt=f"Generate product description for {name}...",
        temperature=0.7
    )
    return response.text
```

Similar patterns apply to `enhance_image()` and `extract_metadata_from_image()`.

