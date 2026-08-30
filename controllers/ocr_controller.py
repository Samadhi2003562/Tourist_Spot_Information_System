from flask import Blueprint, request, jsonify

from services.ocr_service import OCRService


ocr_bp = Blueprint("ocr", __name__)


@ocr_bp.route("/api/ocr/extract", methods=["POST"])
def extract_text_from_image():
    """
    API endpoint:
    Receives uploaded image and returns extracted OCR text.
    """

    image_file = request.files.get("ocr_image")

    result = OCRService.extract_text_from_image(image_file)

    return jsonify(result)