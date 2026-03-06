"""Generate a styled sample catalog PDF from product metadata.

This is a one-time setup script, not part of the notebook flow.
Reads product metadata from assets/metadata/ and generates a
multi-product catalog PDF in output/.

Usage:
    python scripts/generate_sample_catalog.py
"""

import json
import os
from datetime import datetime
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Table, TableStyle, HRFlowable, Image,
)

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
METADATA_DIR = PROJECT_ROOT / "assets" / "metadata"
IMAGES_DIR = PROJECT_ROOT / "assets" / "images"
TEMPLATE_PATH = PROJECT_ROOT / "assets" / "templates" / "catalog_template.md"
OUTPUT_DIR = PROJECT_ROOT / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def load_products():
    """Load all product metadata from JSON files."""
    products = []
    for meta_file in sorted(METADATA_DIR.glob("*_extracted.json")):
        with open(meta_file) as f:
            data = json.load(f)

        # Find matching image
        product_id = meta_file.stem.replace("_extracted", "")
        image_path = IMAGES_DIR / f"{product_id}.jpg"
        if not image_path.exists():
            image_path = IMAGES_DIR / f"{product_id}.png"

        data["_image_path"] = str(image_path) if image_path.exists() else None
        data["_id"] = product_id
        products.append(data)

    return products


def create_styles():
    """Create custom PDF styles for the catalog."""
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        'CatalogTitle',
        parent=styles['Heading1'],
        fontSize=36,
        textColor=colors.HexColor('#1a5632'),
        spaceAfter=6,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold',
        leading=42,
    ))

    styles.add(ParagraphStyle(
        'CatalogSubtitle',
        parent=styles['Normal'],
        fontSize=14,
        textColor=colors.HexColor('#666666'),
        spaceBefore=6,
        spaceAfter=24,
        alignment=TA_CENTER,
    ))

    styles.add(ParagraphStyle(
        'ProductName',
        parent=styles['Heading1'],
        fontSize=22,
        textColor=colors.HexColor('#2c7a3f'),
        spaceAfter=8,
        spaceBefore=12,
        fontName='Helvetica-Bold',
    ))

    styles.add(ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading2'],
        fontSize=13,
        textColor=colors.HexColor('#333333'),
        spaceBefore=14,
        spaceAfter=6,
        fontName='Helvetica-Bold',
    ))

    styles.add(ParagraphStyle(
        'ProductBody',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#333333'),
        spaceAfter=4,
        leading=14,
        alignment=TA_JUSTIFY,
    ))

    styles.add(ParagraphStyle(
        'BulletItem',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#444444'),
        leftIndent=20,
        spaceAfter=3,
        leading=13,
    ))

    styles.add(ParagraphStyle(
        'PriceTag',
        parent=styles['Normal'],
        fontSize=18,
        textColor=colors.HexColor('#2c7a3f'),
        fontName='Helvetica-Bold',
        spaceBefore=4,
        spaceAfter=8,
    ))

    styles.add(ParagraphStyle(
        'CategoryTag',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#888888'),
        spaceAfter=2,
    ))

    styles.add(ParagraphStyle(
        'FooterText',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.HexColor('#aaaaaa'),
        alignment=TA_CENTER,
    ))

    return styles


def build_cover_page(elements, styles, product_count):
    """Add a styled cover page to the catalog."""
    elements.append(Spacer(1, 2.5 * inch))
    elements.append(Paragraph("Product Catalog", styles['CatalogTitle']))
    elements.append(HRFlowable(
        width="40%", thickness=2,
        color=colors.HexColor('#2c7a3f'),
        spaceBefore=10, spaceAfter=10,
    ))
    elements.append(Paragraph(
        f"{product_count} Products",
        styles['CatalogSubtitle'],
    ))
    elements.append(Spacer(1, 0.5 * inch))
    elements.append(Paragraph(
        f"Generated on {datetime.now().strftime('%B %d, %Y')}",
        styles['CatalogSubtitle'],
    ))
    elements.append(Spacer(1, 1.5 * inch))
    elements.append(Paragraph(
        "Multi-Agent Catalog System Demo",
        styles['CatalogSubtitle'],
    ))
    elements.append(PageBreak())


def build_product_page(elements, styles, product, index):
    """Add a product page to the catalog."""

    # Product name
    elements.append(Paragraph(product['name'], styles['ProductName']))

    # Category and price row
    elements.append(Paragraph(
        f"<font color='#888888'>Category:</font> {product['category']}",
        styles['CategoryTag'],
    ))
    elements.append(Paragraph(f"${product['price']:.2f}", styles['PriceTag']))

    # Divider
    elements.append(HRFlowable(
        width="100%", thickness=1,
        color=colors.HexColor('#e0e0e0'),
        spaceBefore=4, spaceAfter=12,
    ))

    # Product image (if exists and is valid)
    image_path = product.get('_image_path')
    if image_path and os.path.exists(image_path):
        try:
            file_size = os.path.getsize(image_path)
            if file_size > 1000:  # Skip tiny placeholder files
                img = Image(image_path, width=3 * inch, height=3 * inch)
                img.hAlign = 'CENTER'
                elements.append(img)
                elements.append(Spacer(1, 0.2 * inch))
        except Exception:
            pass  # Skip if image can't be loaded

    # Description
    description = (
        f"{product['name']} is designed for {product['target_audience']}. "
        f"Crafted from {product['materials']}, it combines quality with elegant design."
    )
    elements.append(Paragraph("Description", styles['SectionHeader']))
    elements.append(Paragraph(description, styles['ProductBody']))

    # Key Features
    elements.append(Paragraph("Key Features", styles['SectionHeader']))
    for feature in product['key_features']:
        elements.append(Paragraph(f"• {feature}", styles['BulletItem']))

    # Specifications table
    elements.append(Paragraph("Specifications", styles['SectionHeader']))
    spec_data = [
        ['Materials', product['materials']],
        ['Dimensions', product['dimensions']],
        ['Target Audience', product['target_audience']],
    ]
    spec_table = Table(spec_data, colWidths=[1.5 * inch, 4.5 * inch])
    spec_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#555555')),
        ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#333333')),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('LINEBELOW', (0, 0), (-1, -2), 0.5, colors.HexColor('#eeeeee')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    elements.append(spec_table)

    # Special Attributes
    elements.append(Paragraph("Special Attributes", styles['SectionHeader']))
    for attr in product['special_attributes']:
        elements.append(Paragraph(f"✦ {attr}", styles['BulletItem']))

    # Bottom divider
    elements.append(Spacer(1, 0.3 * inch))
    elements.append(HRFlowable(
        width="100%", thickness=1,
        color=colors.HexColor('#2c7a3f'),
        spaceBefore=8, spaceAfter=4,
    ))
    elements.append(Paragraph(
        f"Product {index} — Generated by Multi-Agent Catalog System",
        styles['FooterText'],
    ))


def main():
    products = load_products()
    if not products:
        print("✗ No product metadata found in assets/metadata/")
        return

    print(f"Found {len(products)} products:")
    for p in products:
        print(f"  - {p['name']} ({p['category']}) — ${p['price']}")

    # Build PDF
    output_path = str(OUTPUT_DIR / "sample_catalog.pdf")
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )

    styles = create_styles()
    elements = []

    # Cover page
    build_cover_page(elements, styles, len(products))

    # Product pages
    for i, product in enumerate(products, 1):
        if i > 1:
            elements.append(PageBreak())
        print(f"  Building page for: {product['name']}...")
        build_product_page(elements, styles, product, i)

    # Build
    doc.build(elements)

    file_size = os.path.getsize(output_path)
    print(f"\n✓ Catalog PDF generated!")
    print(f"  Path: {output_path}")
    print(f"  Size: {file_size:,} bytes ({file_size / 1024:.0f} KB)")
    print(f"  Products: {len(products)}")
    print(f"  Pages: {len(products) + 1} (cover + {len(products)} products)")


if __name__ == "__main__":
    main()
