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
