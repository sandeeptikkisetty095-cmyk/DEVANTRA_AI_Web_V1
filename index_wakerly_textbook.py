
from pathlib import Path
import re
import pymupdf

PDF = Path("knowledge/Digital Design Principles And Practices - Wakerly.pdf")

SOURCE_TITLE = "Digital Design: Principles and Practices (John F. Wakerly)"

START_PAGE = 2
END_PAGE = 863

TARGET_CHUNK_SIZE = 4500
MAX_CHUNK_SIZE = 5000
MIN_CHUNK_SIZE = 1200

HEADING_PATTERN = re.compile(
    r"^\s*\*?\s*(\d+\.\d+(?:\.\d+)*)\s+(.+?)\s*$"
)


def clean_line(text):
    text = text.strip()

    if not text:
        return ""

    if "DO NOT COPY" in text.upper():
        return ""

    if "COPYING PROHIBITED" in text.upper():
        return ""

    if text.startswith("Draft of July 6, 1999"):
        return ""

    return text


def read_page_lines(page, page_number):
    data = page.get_text("dict")
    lines = []

    ssram_heading_found = False
    counter_heading_found = False

    for block in data.get("blocks", []):
        for line in block.get("lines", []):
            spans = line.get("spans", [])

            text = clean_line(
                "".join(s["text"] for s in spans)
            )

            if not text:
                continue

            bold_heading = (
                bool(spans)
                and all(
                    "Helvetica-Bold" in s["font"]
                    for s in spans
                )
                and all(
                    s["size"] >= 12
                    for s in spans
                )
            )

            is_appendix = False

            if page_number == 820 and text == "A P P E N D I X":
                text = "Appendix A IEEE Standard Symbols"
                is_appendix = True

            elif page_number == 840 and text == "A P P E N D I X":
                text = "Appendix B Electrical Circuits Review"
                is_appendix = True

            match = HEADING_PATTERN.match(text)
            is_heading = bool(match and bold_heading) or is_appendix

            if (
                page_number == 796
                and not ssram_heading_found
                and "SYNCHRONOUS SRAM" in text.upper()
            ):
                is_heading = True
                text = "10.3.5 Synchronous SRAM"
                ssram_heading_found = True

            if (
                page_number == 858
                and not counter_heading_found
                and "COUNTER DESIGN WITH PLDS" in text.upper()
            ):
                is_heading = True
                text = "10.5 Counter Design with PLDs"
                counter_heading_found = True

            lines.append({
                "page": page_number,
                "text": text,
                "heading": is_heading
            })

    return lines


def chapter_topic(section_number):
    chapter = section_number.split(".")[0]

    topics = {
        "1": "Introduction to Digital Design",
        "2": "Number Systems and Codes",
        "3": "Logic Gates and Digital Circuits",
        "4": "Boolean Algebra and Logic Design",
        "5": "Combinational Circuits",
        "6": "Combinational Design Examples",
        "7": "Sequential Circuits",
        "8": "Sequential Circuit Design",
        "9": "Sequential Design Examples",
        "10": "Memory, CPLDs and FPGAs",
        "A": "IEEE Standard Symbols",
        "B": "Electrical Circuits Review"
    }

    return topics.get(chapter, "Digital Design")


def extract_sections(pdf):
    sections = []
    current = None

    for page_number in range(START_PAGE, END_PAGE + 1):
        page = pdf[page_number - 1]
        page_lines = read_page_lines(page, page_number)

        for item in page_lines:
            if item["heading"]:

                if current is not None:
                    sections.append(current)

                match = HEADING_PATTERN.match(item["text"])

                if match:
                    section_number = match.group(1)
                    title = item["text"].lstrip("*").strip()

                else:
                    if page_number == 796:
                        section_number = "10.3.5"
                    elif page_number == 820:
                        section_number = "A"
                    elif page_number == 840:
                        section_number = "B"
                    else:
                        section_number = "10.5"

                    title = item["text"]

                current = {
                    "section_number": section_number,
                    "title": title,
                    "topic": chapter_topic(section_number),
                    "lines": []
                }

                current["lines"].append(item)

            elif current is not None:
                current["lines"].append(item)

    if current is not None:
        sections.append(current)

    return sections


def split_long_line(item):
    words = item["text"].split()
    result = []
    current = ""

    for word in words:
        candidate = (current + " " + word).strip()

        if len(candidate) > MAX_CHUNK_SIZE and current:
            result.append({
                "page": item["page"],
                "text": current
            })
            current = word
        else:
            current = candidate

    if current:
        result.append({
            "page": item["page"],
            "text": current
        })

    return result


def make_chunk(section, lines, part_number):
    content = "\n".join(
        item["text"] for item in lines
    )

    pages = [
        item["page"] for item in lines
    ]

    title = section["title"]

    if part_number > 1:
        title += f" (Part {part_number})"

    return {
        "subject": "Digital Electronics",
        "branch": "ECE",
        "topic": section["topic"],
        "subtopic": section["title"],
        "title": title,
        "content": content,
        "source_title": SOURCE_TITLE,
        "source_page": f"PDF pp. {min(pages)}-{max(pages)}",
        "verification_status": "unverified",
        "characters": len(content),
        "pages": set(pages)
    }


def create_chunks(sections):
    chunks = []

    for section in sections:
        current_lines = []
        current_size = 0
        part_number = 1

        for item in section["lines"]:
            pieces = split_long_line(item)

            for piece in pieces:
                text = piece["text"]

                if (
                    current_lines
                    and current_size + len(text) + 1 > TARGET_CHUNK_SIZE
                ):
                    chunks.append(
                        make_chunk(section, current_lines, part_number)
                    )

                    part_number += 1
                    current_lines = []
                    current_size = 0

                current_lines.append(piece)
                current_size += len(text) + 1

        if current_lines:
            chunks.append(
                make_chunk(section, current_lines, part_number)
            )

    # Merge small chunks into the previous chunk of the same section.
    merged_chunks = []

    for chunk in chunks:
        if (
            merged_chunks
            and chunk["characters"] < MIN_CHUNK_SIZE
            and merged_chunks[-1]["subtopic"] == chunk["subtopic"]
            and merged_chunks[-1]["characters"] + chunk["characters"] + 1
            <= MAX_CHUNK_SIZE
        ):
            previous = merged_chunks[-1]

            previous["content"] += "\n" + chunk["content"]
            previous["characters"] = len(previous["content"])
            previous["pages"].update(chunk["pages"])

            page_numbers = sorted(previous["pages"])
            previous["source_page"] = (
                f"PDF pp. {page_numbers[0]}-{page_numbers[-1]}"
            )

        else:
            merged_chunks.append(chunk)

    return merged_chunks


def main():
    if not PDF.exists():
        print("ERROR: Wakerly PDF not found.")
        return

    print("Opening Wakerly textbook...")
    pdf = pymupdf.open(PDF)

    if len(pdf) < END_PAGE:
        print("ERROR: PDF has fewer pages than expected.")
        pdf.close()
        return

    print("PDF pages:", len(pdf))
    print("Scanning pages:", START_PAGE, "to", END_PAGE)

    sections = extract_sections(pdf)
    chunks = create_chunks(sections)

    pdf.close()

    sizes = [
        chunk["characters"] for chunk in chunks
    ]

    represented_pages = set()

    for chunk in chunks:
        represented_pages.update(chunk["pages"])

    expected_pages = set(
        range(START_PAGE, END_PAGE + 1)
    )

    missing_pages = sorted(
        expected_pages - represented_pages
    )

    outside_pages = sorted(
        represented_pages - expected_pages
    )

    print("\n========== DRY RUN REPORT ==========")
    print("Detected sections:", len(sections))
    print("Generated chunks:", len(chunks))

    if sizes:
        print("Smallest chunk:", min(sizes))
        print("Largest chunk:", max(sizes))
        print("Average chunk:", round(sum(sizes) / len(sizes)))

    print(
        "Chunks below minimum:",
        sum(1 for size in sizes if size < MIN_CHUNK_SIZE)
    )

    print("Expected pages:", len(expected_pages))
    print("Represented pages:", len(represented_pages))
    print("Missing pages:", missing_pages)
    print("Unexpected pages:", outside_pages)

    print("\n========== SECTION LIST ==========")

    for section in sections:
        print(
            section["section_number"],
            "|",
            section["title"],
            "| lines:",
            len(section["lines"])
        )

    print("\n========== SMALL CHUNKS ==========")

    for chunk in chunks:
        if chunk["characters"] < MIN_CHUNK_SIZE:
            print(
                chunk["title"],
                "|",
                chunk["source_page"],
                "| chars:",
                chunk["characters"]
            )

    print("\n========== CHUNK PREVIEW ==========")

    for index, chunk in enumerate(chunks[:5], start=1):
        print(f"\nChunk {index}: {chunk['title']}")
        print("Pages:", chunk["source_page"])
        print("Characters:", chunk["characters"])
        print("Preview:", chunk["content"][:250])

    print("\n========== DATABASE SAFETY ==========")
    print("Database writes: NONE")
    print("Database updates: NONE")
    print("Database deletes: NONE")
    print("New chunks marked: unverified")
    print("DRY RUN COMPLETE")


if __name__ == "__main__":
    main()
