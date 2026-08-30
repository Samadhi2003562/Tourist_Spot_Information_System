import os
import re

from PIL import Image, ImageFilter, ImageOps
import pytesseract


class OCRService:
    """
    Service Layer:
    Handles OCR text extraction from uploaded images.
    Supports English, Sinhala, and Tamil through Tesseract language data.
    """

    @staticmethod
    def configure_tesseract():
        tesseract_cmd = os.getenv("TESSERACT_CMD", "")

        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    @staticmethod
    def preprocess_image(image):
        """
        Basic preprocessing to improve OCR accuracy.
        """

        image = image.convert("RGB")

        # Resize image for better OCR if image is small
        width, height = image.size

        if width < 1200:
            scale_ratio = 1200 / width
            new_height = int(height * scale_ratio)

            image = image.resize(
                (1200, new_height),
                Image.Resampling.LANCZOS
            )

        # Convert to grayscale
        image = ImageOps.grayscale(image)

        # Increase contrast
        image = ImageOps.autocontrast(image)

        # Sharpen text edges
        image = image.filter(ImageFilter.SHARPEN)

        return image

    @staticmethod
    def clean_extracted_text(text):
        """
        Cleans OCR output before sending it to the search bar.
        """

        if not text:
            return ""

        # Remove too many spaces and empty lines
        text = re.sub(r"\s+", " ", text)

        return text.strip()

    @staticmethod
    def extract_text_from_image(file_storage):
        """
        Extracts text from uploaded image using English + Sinhala + Tamil OCR.
        """

        try:
            if not file_storage:
                return {
                    "success": False,
                    "message": "Please upload an image.",
                    "text": ""
                }

            if file_storage.filename == "":
                return {
                    "success": False,
                    "message": "No image selected.",
                    "text": ""
                }

            allowed_extensions = {"png", "jpg", "jpeg", "webp", "bmp"}

            if "." not in file_storage.filename:
                return {
                    "success": False,
                    "message": "Invalid image file.",
                    "text": ""
                }

            extension = file_storage.filename.rsplit(".", 1)[1].lower()

            if extension not in allowed_extensions:
                return {
                    "success": False,
                    "message": "Only PNG, JPG, JPEG, WEBP, and BMP images are allowed.",
                    "text": ""
                }

            OCRService.configure_tesseract()

            image = Image.open(file_storage.stream)

            processed_image = OCRService.preprocess_image(image)

            extracted_text = pytesseract.image_to_string(
                processed_image,
                lang="eng+sin+tam",
                config="--oem 1 --psm 6"
            )

            cleaned_text = OCRService.clean_extracted_text(extracted_text)

            if not cleaned_text:
                return {
                    "success": False,
                    "message": "No readable text was detected in the image.",
                    "text": ""
                }

            return {
                "success": True,
                "message": "Text extracted successfully.",
                "text": cleaned_text
            }

        except pytesseract.TesseractNotFoundError:
            return {
                "success": False,
                "message": "Tesseract OCR is not installed or the path is incorrect. Check TESSERACT_CMD in .env.",
                "text": ""
            }

        except Exception as error:
            return {
                "success": False,
                "message": f"OCR failed: {str(error)}",
                "text": ""
            }