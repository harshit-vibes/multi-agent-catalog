"""Generate sample product images using Google Gemini Imagen for demo assets.

This is a one-time setup script, not part of the notebook flow.
Generates 3 product images matching our sample metadata:
  1. Premium Wireless Headphones (Electronics)
  2. Organic Single-Origin Coffee Beans (Food & Beverage)
  3. Eco-Friendly Performance Sneakers (Footwear)
"""

import os
from pathlib import Path

from google import genai
from google.genai import types

API_KEY = os.environ.get("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY_HERE")
OUTPUT_DIR = Path(__file__).parent.parent / "assets" / "images"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

PRODUCTS = [
    {
        "filename": "product_1.jpg",
        "prompt": (
            "Professional product photography of premium wireless over-ear headphones "
            "on a clean white background. The headphones are matte black with aluminum "
            "accents and premium silicone ear cushions. Studio lighting, sharp focus, "
            "catalog-quality image. No text or logos."
        ),
    },
    {
        "filename": "product_2.jpg",
        "prompt": (
            "Professional product photography of a kraft paper bag of organic single-origin "
            "coffee beans, slightly open to show roasted beans spilling out. Clean white "
            "background with soft natural lighting. A few loose beans scattered artfully. "
            "Catalog-quality, sharp focus. No text or logos."
        ),
    },
    {
        "filename": "product_3.jpg",
        "prompt": (
            "Professional product photography of eco-friendly performance running sneakers "
            "on a clean white background. The shoes are made from recycled materials with "
            "a breathable mesh upper in teal and white colors. Studio lighting, sharp focus, "
            "catalog-quality image. No text or logos."
        ),
    },
]


def main():
    client = genai.Client(api_key=API_KEY)

    for product in PRODUCTS:
        output_path = OUTPUT_DIR / product["filename"]
        print(f"Generating: {product['filename']}...")
        print(f"  Prompt: {product['prompt'][:80]}...")

        response = client.models.generate_images(
            model='imagen-4.0-generate-001',
            prompt=product["prompt"],
            config=types.GenerateImagesConfig(
                number_of_images=1,
                aspect_ratio="1:1",
            ),
        )

        if response.generated_images:
            # Save as PNG first, then convert to JPG
            png_path = output_path.with_suffix(".png")
            response.generated_images[0].image.save(str(png_path))

            # Convert to JPEG
            from PIL import Image
            img = Image.open(png_path)
            img = img.convert("RGB")
            img.save(output_path, "JPEG", quality=90)
            png_path.unlink()

            size_kb = os.path.getsize(output_path) / 1024
            print(f"  ✓ Saved: {output_path} ({size_kb:.0f} KB)")
        else:
            print(f"  ✗ No image generated for {product['filename']}")

    print(f"\n✓ All {len(PRODUCTS)} product images generated!")


if __name__ == "__main__":
    main()
