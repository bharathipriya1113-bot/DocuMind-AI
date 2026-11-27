
from backend.pdf_processor import extract_text_from_pdf

pdf_path = input("Enter PDF file path: ")

text = extract_text_from_pdf(pdf_path)

if text:
    print("\n----- EXTRACTED PDF TEXT -----\n")
    print(text)
else:
    print("Unable to read PDF.")
