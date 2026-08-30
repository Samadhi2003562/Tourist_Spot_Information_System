from deep_translator import GoogleTranslator


class LanguageUtils:
    """
    Detects Sinhala, Tamil, or English using Unicode ranges.
    Translates the final answer to the detected language.
    """

    @staticmethod
    def detect_language(text):
        for character in text:
            unicode_value = ord(character)

            # Sinhala Unicode range
            if 0x0D80 <= unicode_value <= 0x0DFF:
                return "si"

            # Tamil Unicode range
            if 0x0B80 <= unicode_value <= 0x0BFF:
                return "ta"

        return "en"

    @staticmethod
    def get_language_name(language_code):
        language_names = {
            "en": "English",
            "si": "Sinhala",
            "ta": "Tamil"
        }

        return language_names.get(language_code, "English")

    @staticmethod
    def translate_text(text, target_language):
        """
        Translates the English system answer to Sinhala or Tamil.
        If translation fails, it returns the English answer.
        """

        if target_language == "en":
            return text

        try:
            translated_text = GoogleTranslator(
                source="auto",
                target=target_language
            ).translate(text)

            return translated_text

        except Exception as error:
            print("Translation failed:", error)
            return text