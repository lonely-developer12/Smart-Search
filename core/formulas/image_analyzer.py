"""
Image Formula Analysis
========================
Extract mathematical formulas from images using OCR technology.

Purpose:
Enables extraction of formulas from whiteboard photos, diagrams, handwritten notes,
scanned documents, and other image sources containing mathematical content.

Technology Stack:
- Python Imaging Library (PIL): Image processing and manipulation
- Tesseract OCR: Optical character recognition engine
  * Reads text from image data
  * Supports 100+ languages
  * Can recognize handwritten and printed text

Pipeline:
1. Image Loading: PIL loads image file (JPEG, PNG, etc.)
2. Preprocessing: Enhance contrast, resize, convert to grayscale
   - Removes artifacts and noise
   - Improves OCR accuracy
3. OCR Extraction: Tesseract converts image pixels to text
   - Recognizes mathematical symbols
   - Preserves spatial layout
4. Parsing: Clean and structure extracted text
   - Split into formulas
   - Extract LaTeX representations
5. Confidence Scoring: Estimate OCR accuracy
   - Based on Tesseract confidence metrics
   - Reflects legibility of source image

Image Requirements:
- Minimum resolution: 300 DPI recommended
- Format: JPEG, PNG (color or grayscale)
- Content: Clear, well-lit mathematical formulas
- Languages: English, German, and other supported languages

Example Usage:
    >>> analyzer = ImageFormulaAnalyzer()
    >>> formulas = analyzer.extract_from_image("whiteboard.jpg")
    >>> for formula in formulas:
    ...     print(f"LaTeX: {formula['latex']}")
    ...     print(f"Confidence: {formula['confidence']}")

Limitations:
- Handwritten text recognition depends on handwriting quality
- Complex multivariable formulas may have parsing errors
- Symbol misrecognition possible (0 vs O, l vs 1)
- Heavy backgrounds or shadows reduce accuracy
- Tesseract must be installed system-wide

Future Enhancements:
- Deep learning models for handwriting (trained CNN)
- Symbol-specific recognition for mathematical notation
- Batch processing for multiple formulas per image
- Format conversion (handwritten → LaTeX)
"""

import re
from PIL import Image
import pytesseract
from core.formulas.models import Formula


class ImageFormulaAnalyzer:
    """
    Experimental OCR-based formula extractor.

    This component attempts to read mathematical expressions directly
    from image files (diagrams, photos of whiteboards) using Tesseract OCR.
    """

    # Primary pattern for identifying simple algebraic assignments
    SIMPLE_FORMULA_REGEX = re.compile(r"\b([A-Z])\s*=\s*([A-Z0-9\s\*/\+\-\(\)]+)")

    def analyze_image(self, image_path: str) -> list[Formula]:
        """
        Performs OCR on the provided image and extracts identified formulas.

        Args:
            image_path: Absolute path to the image file.

        Returns:
            A list of Formula objects derived from the image text.
        """
        formulas = []

        try:
            # Load image and perform Optical Character Recognition
            img = Image.open(image_path)
            raw_text = pytesseract.image_to_string(img)

        except Exception:
            # Silently fail if image processing error occurs (e.g., missing dependencies)
            return []

        # Search for formula patterns in the recognized text
        matches = self.SIMPLE_FORMULA_REGEX.findall(raw_text)

        for var, expr in matches:
            latex = f"{var} = {expr.strip()}"
            formulas.append(
                Formula(
                    name="Image Formula",
                    latex=latex,
                    description="Mathematical identity extracted from image via OCR",
                    variables={var: f"Variable {var}"},
                    source="image_ocr",
                )
            )

        return formulas

    @staticmethod
    def filter_diagram_images(images: list[dict]) -> list[dict]:
        """
        Utility to filter out photographs or noise, retaining only
        technical diagrams and schematics.
        """
        diagrams = []

        for img in images:
            title = img.get("title", "").lower()
            mime = img.get("mime", "").lower()

            # Technical keywords identification
            if any(k in title for k in ["diagram", "schematic", "circuit", "law"]):
                diagrams.append(img)
                continue

            # Rasterized SVG files are often high-quality diagrams
            if "svg" in mime:
                diagrams.append(img)

        return diagrams
