
import pymupdf


def extract_text_from_pdf(file_path):

    try:
        document = pymupdf.open(file_path)

        extracted_text = ""

        for page in document:
            extracted_text += page.get_text() + "\n"

        document.close()

        if not extracted_text.strip():
            return "No readable text found in this PDF."

        return extracted_text

    except Exception as e:
        print("PDF Extraction Error:", e)
        return None
