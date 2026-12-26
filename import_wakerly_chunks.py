
import re
import sys
import sqlite3
from pathlib import Path
from datetime import datetime
from collections import Counter

import pymupdf

from knowledge_db import get_connection, DB_PATH
from index_wakerly_textbook import extract_sections, create_chunks


SOURCE_TITLE = "Digital Design: Principles and Practices (John F. Wakerly)"

STOP_WORDS = {
    "the", "and", "for", "with", "from", "this", "that",
    "these", "those", "are", "was", "were", "is", "be",
    "to", "of", "in", "on", "by", "as", "an", "a",
    "or", "it", "its", "can", "may", "will", "which",
    "when", "where", "how", "what", "their", "they",
    "them", "than", "then", "also", "such", "using",
    "used", "use", "each", "all", "not", "one", "two",
    "three", "more", "most", "some", "other", "both",
    "into", "between", "through", "only", "very",
    "you", "your", "yours", "have", "has", "had",
    "good", "bad", "lot", "stuff", "just", "now",
    "way", "even", "still", "many", "much", "well",
    "been", "being", "does", "did", "done", "should",
    "would", "could", "might", "must", "shall",
    "four", "first", "second", "new", "same",
    "different", "called", "shown", "shows",
    "figure", "chapter", "page", "text",
    "example", "examples", "but", "there", "any",
    "over", "across", "because", "like", "often",
    "just", "quite", "now", "also", "such"
}


def generate_keywords(title, subtopic, content):
    text = f"{title} {subtopic} {content}".lower()

    words = re.findall(r"[a-zA-Z][a-zA-Z0-9'-]*", text)

    counts = Counter(
        word for word in words
        if len(word) > 2 and word not in STOP_WORDS
    )

    title_words = re.findall(
        r"[a-zA-Z][a-zA-Z0-9'-]*",
        f"{title} {subtopic}".lower()
    )

    keywords = []
    seen = set()

    for word in title_words:
        if word not in STOP_WORDS and len(word) > 2 and word not in seen:
            keywords.append(word)
            seen.add(word)

    for word, count in counts.most_common(35):
        if word not in seen:
            keywords.append(word)
            seen.add(word)

    return ", ".join(keywords[:50])


def normalize_page(value):
    return str(value or "").strip()


def duplicate_key(record):
    return (
        record["source_title"].strip().lower(),
        record["title"].strip().lower(),
        record["content"].strip(),
        record["source_page"].strip()
    )


def build_records():
    pdf_path = Path(
        "knowledge/Digital Design Principles And Practices - Wakerly.pdf"
    )

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    print("Opening Wakerly textbook...")

    pdf = pymupdf.open(pdf_path)

    try:
        sections = extract_sections(pdf)
        chunks = create_chunks(sections)
    finally:
        pdf.close()

    records = []

    for chunk in chunks:
        title = chunk["title"]
        subtopic = chunk.get("subtopic") or "General"
        content = chunk["content"]

        records.append({
            "subject": chunk.get("subject") or "Digital Electronics",
            "branch": chunk.get("branch") or "ECE",
            "topic": chunk.get("topic") or "Digital Electronics",
            "subtopic": subtopic,
            "title": title,
            "content": content,
            "keywords": generate_keywords(title, subtopic, content),
            "source_title": SOURCE_TITLE,
            "source_url": None,
            "source_page": normalize_page(chunk.get("source_page")),
            "verification_status": "unverified",
            "version": "1.0",
            "diagram_path": None
        })

    return records


def get_existing_keys():
    with get_connection() as db:
        rows = db.execute("""
            SELECT source_title, title, content, source_page
            FROM knowledge_chunks
        """).fetchall()

    return {
        (
            (row["source_title"] or "").strip().lower(),
            (row["title"] or "").strip().lower(),
            (row["content"] or "").strip(),
            (row["source_page"] or "").strip()
        )
        for row in rows
    }


def check_duplicates(records):
    existing_keys = get_existing_keys()

    new_records = []
    skipped = 0
    seen_in_import = set()

    for record in records:
        key = duplicate_key(record)

        if key in existing_keys or key in seen_in_import:
            skipped += 1
            continue

        new_records.append(record)
        seen_in_import.add(key)

    return new_records, skipped


def preview(records, new_records, skipped):
    with get_connection() as db:
        total = db.execute(
            "SELECT COUNT(*) FROM knowledge_chunks"
        ).fetchone()[0]

        wakerly = db.execute("""
            SELECT COUNT(*) FROM knowledge_chunks
            WHERE source_title LIKE '%Wakerly%'
        """).fetchone()[0]

        verified = db.execute("""
            SELECT COUNT(*) FROM knowledge_chunks
            WHERE source_title LIKE '%Wakerly%'
              AND verification_status = 'verified'
        """).fetchone()[0]

    print("\n========== WAKERLY IMPORT PREVIEW ==========")
    print("Prepared chunks:", len(records))
    print("Duplicate chunks skipped:", skipped)
    print("New records ready:", len(new_records))
    print("Existing database records:", total)
    print("Existing Wakerly records:", wakerly)
    print("Existing verified Wakerly records:", verified)

    print("\nFirst 5 new records:")

    for record in new_records[:5]:
        print("\nTitle:", record["title"])
        print("Topic:", record["topic"])
        print("Pages:", record["source_page"])
        print("Keywords:", record["keywords"][:250])
        print("Status:", record["verification_status"])

    print("\n============================================")
    print("PREVIEW ONLY")
    print("Database INSERT: NONE")
    print("Database UPDATE: NONE")
    print("Database DELETE: NONE")


def create_backup():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    backup_path = DB_PATH.with_name(
        f"devantra_backup_before_wakerly_{timestamp}.db"
    )

    source = sqlite3.connect(DB_PATH)
    destination = sqlite3.connect(backup_path)

    try:
        source.backup(destination)
    finally:
        destination.close()
        source.close()

    print("Backup created:", backup_path)
    return backup_path


def import_records(records):
    if not records:
        print("No new records to import.")
        return

    backup_path = create_backup()

    columns = [
        "subject", "branch", "topic", "subtopic",
        "title", "content", "keywords",
        "source_title", "source_url", "source_page",
        "verification_status", "version", "diagram_path"
    ]

    placeholders = ", ".join(["?"] * len(columns))
    column_sql = ", ".join(columns)

    sql = f"""
        INSERT INTO knowledge_chunks ({column_sql})
        VALUES ({placeholders})
    """

    try:
        with get_connection() as db:
            existing_keys = get_existing_keys()
            inserted = 0

            for record in records:
                key = duplicate_key(record)

                if key in existing_keys:
                    continue

                db.execute(
                    sql,
                    tuple(record[column] for column in columns)
                )

                existing_keys.add(key)
                inserted += 1

        print("\n========== IMPORT RESULT ==========")
        print("Records inserted:", inserted)
        print("Backup:", backup_path)

        with get_connection() as db:
            total = db.execute(
                "SELECT COUNT(*) FROM knowledge_chunks"
            ).fetchone()[0]

        print("Final database record count:", total)
        print("===================================")

    except Exception:
        print("IMPORT FAILED. Database transaction rolled back.")
        print("Backup retained:", backup_path)
        raise


def main():
    import_mode = "--import" in sys.argv

    print("DEVANTRA WAKERLY IMPORTER")
    print("Mode:", "IMPORT" if import_mode else "PREVIEW ONLY")

    records = build_records()
    new_records, skipped = check_duplicates(records)

    if not import_mode:
        preview(records, new_records, skipped)
        return

    print("\nImport will insert new UNVERIFIED records only.")
    print("Existing records will not be updated or deleted.")

    confirmation = input(
        "\nType IMPORT to confirm database changes: "
    ).strip()

    if confirmation != "IMPORT":
        print("Import cancelled. Database unchanged.")
        return

    import_records(new_records)


if __name__ == "__main__":
    main()
