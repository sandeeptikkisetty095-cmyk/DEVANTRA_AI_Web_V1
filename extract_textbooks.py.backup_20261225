
import re
from pathlib import Path
import pymupdf

ROOT = Path(__file__).resolve().parent
KNOWLEDGE_DIR = ROOT / "knowledge"
OUTPUT_DIR = KNOWLEDGE_DIR / "extracted_textbooks"

BOOKS = [
    {
        "file": "Digital Design Principles And Practices - Wakerly.pdf",
        "output": "digital_electronics",
    },
    {
        "file": "CMOS_VLSI_Design_4th_Edition(WWW.SabzElco.IR).pdf",
        "output": "vlsi",
    },
]


def clean_text(text):
    text = text.replace("\x00", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def find_chapters(document, output):
    toc = document.get_toc()
    chapters = []

    if output == "digital_electronics":
        for i, entry in enumerate(toc):
            level, title, page = entry

            if level == 4 and re.fullmatch(
                r"c\d+\.pdf", title.strip(), re.IGNORECASE
            ):
                chapter_title = next(
                    (
                        item[1].strip()
                        for item in toc[i + 1:]
                        if item[0] == 5
                        and item[2] == page
                    ),
                    title.strip()
                )

                if 1 <= page <= document.page_count:
                    chapters.append((chapter_title, page - 1))

    else:
        for level, title, page in toc:
            if (
                level == 1
                and re.match(r"^Chapter\s+\d+", title.strip())
                and 1 <= page <= document.page_count
            ):
                chapters.append((title.strip(), page - 1))

    return chapters


def extract_book(book):
    pdf_path = KNOWLEDGE_DIR / book["file"]

    if not pdf_path.exists():
        print(f"PDF not found: {pdf_path.name}")
        return

    output_folder = OUTPUT_DIR / book["output"]
    output_folder.mkdir(parents=True, exist_ok=True)

    document = pymupdf.open(pdf_path)
    chapters = find_chapters(document, book["output"])

    if not chapters:
        print(f"No chapters found: {pdf_path.name}")
        document.close()
        return

    for index, (title, start_page) in enumerate(chapters):
        if index + 1 < len(chapters):
            end_page = chapters[index + 1][1]
        else:
            end_page = document.page_count

        output_file = output_folder / f"chapter_{index + 1:02d}.txt"

        with output_file.open("w", encoding="utf-8") as file:
            file.write(f"BOOK: {pdf_path.name}\n")
            file.write(f"CHAPTER: {title}\n")
            file.write(f"PDF START PAGE: {start_page + 1}\n")
            file.write(f"PDF END PAGE: {end_page}\n")
            file.write("=" * 70 + "\n")

            for page_index in range(start_page, end_page):
                page = document.load_page(page_index)
                text = clean_text(page.get_text("text"))

                if text:
                    file.write(
                        f"\n--- PDF PAGE {page_index + 1} ---\n\n"
                    )
                    file.write(text + "\n")

        print(f"Saved: {output_file.name} | {title}")

    print(f"Completed: {pdf_path.name}")
    print(f"Chapters extracted: {len(chapters)}")

    document.close()


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for book in BOOKS:
        print("\n" + "=" * 60)
        print(f"PROCESSING: {book['file']}")
        print("=" * 60)
        extract_book(book)

    print("\nEXTRACTION FINISHED.")


if __name__ == "__main__":
    main()
