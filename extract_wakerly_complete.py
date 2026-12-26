from pathlib import Path
import pymupdf

PDF = Path("knowledge/Digital Design Principles And Practices - Wakerly.pdf")
OUTPUT = Path("knowledge/extracted_textbooks/digital_electronics")

# Page ranges use: start inclusive, end exclusive.
SECTIONS = [
    ("chapter_09.txt", "Chapter 9 - Sequential-Circuit Design Examples", 760, 796),

    ("chapter_10_excerpt_01.txt", "Chapter 10 - Supplementary Excerpt 1", 796, 801),
    ("chapter_10_excerpt_02.txt", "Chapter 10 - Supplementary Excerpt 2", 801, 811),
    ("chapter_10_excerpt_03.txt", "Chapter 10 - Supplementary Excerpt 3", 811, 820),

    ("appendix_A_ieee_symbols.txt", "Appendix A - IEEE Standard Symbols", 820, 840),
    ("appendix_B_electrical_circuits_review.txt", "Appendix B - Electrical Circuits Review", 840, 858),

    ("chapter_10_excerpt_04.txt", "Chapter 10 - Section 10.5 Counter Design with PLDs", 858, 865),

    ("solutions_sxc01.txt", "Student Solutions - SXC01", 865, 867),
    ("solutions_sxc02.txt", "Student Solutions - SXC02", 867, 871),
    ("solutions_sxc03.txt", "Student Solutions - SXC03", 871, 878),
    ("solutions_sxc04.txt", "Student Solutions - SXC04", 878, 885),
    ("solutions_sxc05.txt", "Student Solutions - SXC05", 885, 895),
    ("solutions_sxc07.txt", "Student Solutions - SXC07", 895, 904),
    ("solutions_sxc08.txt", "Student Solutions - SXC08", 904, 925),

    ("device_reference_combSSI.txt", "Device Reference - combSSI", 925, 926),
    ("device_reference_combMSI.txt", "Device Reference - combMSI", 926, 927),
    ("device_reference_PLD_RAM.txt", "Device Reference - PLD and RAM", 927, 928),
]


def extract_section(document, filename, title, start, end):
    output_file = OUTPUT / filename
    empty_pages = []
    character_count = 0

    with output_file.open("w", encoding="utf-8") as file:
        file.write(f"BOOK: {PDF.name}\n")
        file.write(f"SECTION: {title}\n")
        file.write(f"PDF START PAGE: {start}\n")
        file.write(f"PDF END PAGE (exclusive): {end}\n")
        file.write("=" * 70 + "\n")

        for page_number in range(start, end):
            page_text = document[page_number - 1].get_text("text").strip()

            file.write(f"\n--- PDF PAGE {page_number} ---\n\n")

            if page_text:
                file.write(page_text + "\n")
                character_count += len(page_text)
            else:
                file.write("[No extractable text on this page. Check the original PDF for diagrams or scanned content.]\n")
                empty_pages.append(page_number)

    print(
        f"Saved: {filename} | Pages {start}-{end - 1} | "
        f"Characters: {character_count} | Empty-text pages: {empty_pages}"
    )


def main():
    if not PDF.exists():
        raise FileNotFoundError(f"PDF not found: {PDF}")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    document = pymupdf.open(PDF)

    if document.page_count != 927:
        raise ValueError(
            f"Expected 927 PDF pages, found {document.page_count}. "
            "No extraction performed."
        )

    for filename, title, start, end in SECTIONS:
        extract_section(document, filename, title, start, end)

    document.close()
    print("\nWAKERLY EXTRACTION FINISHED.")
    print("Database was not modified.")
    print("Original extract_textbooks.py was not modified.")


if __name__ == "__main__":
    main()
