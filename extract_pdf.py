
from pathlib import Path
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
PDF_PATH = ROOT / "knowledge" / "8051_Reference_Manual.pdf"
OUTPUT_PATH = ROOT / "knowledge" / "8051_extracted.txt"

def extract_pdf():
    if not PDF_PATH.exists():
        print("ERROR: 8051 PDF not found.")
        return

    reader = PdfReader(str(PDF_PATH))

    print("PDF loaded successfully.")
    print("Total pages:", len(reader.pages))

    extracted_pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if text.strip():
            extracted_pages.append(
                f"\n--- PDF PAGE {page_number} ---\n{text}"
            )

    full_text = "\n".join(extracted_pages)

    OUTPUT_PATH.write_text(full_text, encoding="utf-8")

    print("Text extraction completed.")
    print("Extracted characters:", len(full_text))
    print("Saved to:", OUTPUT_PATH)

    print("\nFIRST 2000 CHARACTERS:")
    print(full_text[:2000])


if __name__ == "__main__":
    extract_pdf()
knowledge/*.pdf
knowledge/*_extracted.txt
!knowledge/devantra.db
