from pathlib import Path
import re
import pymupdf

PDF = Path("knowledge/Digital Design Principles And Practices - Wakerly.pdf")
TARGET = 4500
OUTPUT_START = 2
OUTPUT_END = 858  # Exclusive: main text through PDF page 857

HEADING_PATTERN = re.compile(
    r"^\s*\*?\s*(\d+\.\d+(?:\.\d+)*)\s+(.+?)\s*$"
)

def clean_line(text):
    text = text.strip()
    if not text:
        return ""
    if "DO NOT COPY" in text.upper():
        return ""
    return text

def read_page_lines(page, page_number):
    data = page.get_text("dict")
    lines = []

    for block in data.get("blocks", []):
        for line in block.get("lines", []):
            spans = line.get("spans", [])
            text = clean_line("".join(s["text"] for s in spans))

            if not text:
                continue

            bold_heading = (
                bool(spans)
                and all("Helvetica-Bold" in s["font"] for s in spans)
                and all(s["size"] >= 12 for s in spans)
            )

            match = HEADING_PATTERN.match(text)
            is_heading = bool(match and bold_heading)

            # Manually include headings whose formatting differs.
            if page_number == 796 and "SYNCHRONOUS SRAM" in text.upper():
                is_heading = True
                text = "10.3.5 Synchronous SRAM"

            if page_number == 858 and "COUNTER DESIGN WITH PLDS" in text.upper():
                is_heading = True
                text = "10.5 Counter Design with PLDs"

            lines.append({
                "page": page_number,
                "text": text,
                "heading": is_heading
            })

    return lines

def split_into_chunks(lines, section_title):
    chunks = []
    current = []
    current_size = 0

    for item in lines:
        text = item["text"]
        if not text:
            continue

        if current and current_size + len(text) + 1 > TARGET:
            chunks.append(current)
            current = []
            current_size = 0

        current.append(item)
        current_size += len(text) + 1

    if current:
        chunks.append(current)

    result = []

    for index, chunk in enumerate(chunks, 1):
        content = "\n".join(item["text"] for item in chunk).strip()
        pages = [item["page"] for item in chunk]

        result.append({
            "title": f"{section_title} - Part {index:02d}",
            "content": content,
            "start_page": min(pages),
            "end_page": max(pages),
            "characters": len(content)
        })

    return result

def main():
    if not PDF.exists():
        raise FileNotFoundError(PDF)

    document = pymupdf.open(PDF)
    sections = []
    current_title = None
    current_lines = []

    for page_number in range(OUTPUT_START, OUTPUT_END):
        page = document[page_number - 1]

        for item in read_page_lines(page, page_number):
            if item["heading"]:
                if current_title and current_lines:
                    sections.append((current_title, current_lines))

                current_title = item["text"]
                current_lines = [item]
            elif current_title:
                current_lines.append(item)

    if current_title and current_lines:
        sections.append((current_title, current_lines))

    chunks = []

    for title, lines in sections:
        chunks.extend(split_into_chunks(lines, title))

    # Keep the appendices separate from the numbered chapters.
    for start, end, title in [
        (820, 840, "Appendix A - IEEE Standard Symbols"),
        (840, 858, "Appendix B - Electrical Circuits Review")
    ]:
        appendix_lines = []

        for page_number in range(start, end):
            page = document[page_number - 1]
            for item in read_page_lines(page, page_number):
                item["heading"] = False
                appendix_lines.append(item)

        chunks.extend(split_into_chunks(appendix_lines, title))

    document.close()

    print("\nWAKERLY INDEXING DRY RUN")
    print("=" * 65)
    print("Detected sections:", len(sections))
    print("Generated chunks:", len(chunks))
    print("Database changes: NONE")

    if chunks:
        sizes = [item["characters"] for item in chunks]
        print("Smallest chunk:", min(sizes), "characters")
        print("Largest chunk:", max(sizes), "characters")
        print("Average chunk:", round(sum(sizes) / len(sizes)), "characters")

    print("\nFIRST 30 CHUNKS")
    print("-" * 65)

    for item in chunks[:30]:
        print(
            f'{item["title"]} | '
            f'PDF pp. {item["start_page"]}-{item["end_page"]} | '
            f'{item["characters"]} chars'
        )

    print("\nLAST 15 CHUNKS")
    print("-" * 65)

    for item in chunks[-15:]:
        print(
            f'{item["title"]} | '
            f'PDF pp. {item["start_page"]}-{item["end_page"]} | '
            f'{item["characters"]} chars'
        )

    print("\nNOTE: This is a preliminary dry run.")
    print("No database records were inserted or modified.")

if __name__ == "__main__":
    main()
