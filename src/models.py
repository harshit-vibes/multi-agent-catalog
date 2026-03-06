"""Pydantic models for the multi-agent catalog system.

All agent inputs and outputs are typed Pydantic models.
This ensures structured, validated data flows between agents.
"""

from typing import List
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
    """Universal product schema - same structure for all merchant categories.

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
