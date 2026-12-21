
import re
from knowledge_db import get_connection


STOP_WORDS = {
    "what", "is", "the", "an", "of", "for",
    "to", "in", "on", "and", "explain", "tell",
    "me", "about", "how", "does", "do", "work",
    "can", "could", "would", "should", "please",
    "describe", "define", "give", "show", "with",
    "which", "why", "where", "when", "this", "that"
}


GENERIC_WORDS = {
    "8051", "microcontroller", "microcontrollers",
    "microprocessor", "microprocessors"
}


# Related technical terms.
# These groups help retrieve records when students
# use different words for the same engineering concept.

SYNONYM_GROUPS = [
    {"accumulator", "acc", "registera", "register a"},
    {"bregister", "registerb", "register b"},
    {"programcounter", "pc", "program counter"},
    {"datapointer", "dptr", "data pointer"},
    {"stackpointer", "sp", "stack pointer"},
    {"programstatusword", "psw", "status register"},
    {"ram", "random access memory", "data memory"},
    {"rom", "read only memory", "program memory", "code memory"},
    {"uart", "serial port", "serial communication"},
    {"timer", "timer counter", "counter"},
    {"interrupt", "interrupt service routine", "isr"},
    {"input output", "io", "i/o", "i/o ports", "ports"},
    {"cpu", "central processing unit", "processor"},
    {"alu", "arithmetic logic unit"},
    {"gpio", "general purpose input output"},
    {"adc", "analog to digital converter"},
    {"dac", "digital to analog converter"},
    {"pwm", "pulse width modulation"},
    {"mcu", "microcontroller"}
]


def tokenize(text):
    """Convert text into searchable words."""

    if not text:
        return set()

    text = text.lower()

    # Normalize common technical phrases.
    text = text.replace("i/o", " io ")

    return set(re.findall(r"[a-zA-Z0-9]+", text))


def expand_query(query_words):
    """Add related technical terms to the query."""

    expanded = set(query_words)

    for group in SYNONYM_GROUPS:
        group_words = set()

        for phrase in group:
            group_words.update(tokenize(phrase))

        if query_words.intersection(group_words):
            expanded.update(group_words)

    return expanded


def search_knowledge(query, limit=5):
    """Search knowledge records using technical relevance."""

    query_words = tokenize(query)
    query_words -= STOP_WORDS

    if not query_words:
        return []

    meaningful_words = query_words - GENERIC_WORDS

    if not meaningful_words:
        meaningful_words = query_words

    expanded_words = expand_query(query_words)

    with get_connection() as db:
        rows = db.execute("""
            SELECT id, subject, branch, topic, subtopic,
                   title, content, keywords,
                   source_title, source_url, source_page,
                   verification_status
            FROM knowledge_chunks
        """).fetchall()

    results = []

    for row in rows:

        title_words = tokenize(row["title"])
        subtopic_words = tokenize(row["subtopic"])
        keyword_words = tokenize(row["keywords"])
        topic_words = tokenize(row["topic"])
        content_words = tokenize(row["content"])

        score = 0
        matched_words = set()

        fields = [
            (title_words, 10),
            (subtopic_words, 8),
            (keyword_words, 7),
            (topic_words, 4),
            (content_words, 1)
        ]

        for field_words, weight in fields:

            direct_matches = query_words.intersection(field_words)
            related_matches = (
                expanded_words - query_words
            ).intersection(field_words)

            score += len(direct_matches) * weight
            score += len(related_matches) * max(1, weight // 2)

            matched_words.update(direct_matches)
            matched_words.update(related_matches)

        # Require a meaningful match in the main fields.
        primary_fields = (
            title_words |
            subtopic_words |
            keyword_words
        )

        primary_matches = (
            expanded_words - GENERIC_WORDS
        ).intersection(primary_fields)

        if not primary_matches:
            continue

        # Verified records receive higher priority.
        status = (
            row["verification_status"] or ""
        ).lower()

        if status == "verified":
            score += 5

        elif status == "unverified":
            score -= 2

        if score < 5:
            continue

        results.append({
            "id": row["id"],
            "title": row["title"],
            "subtopic": row["subtopic"],
            "content": row["content"],
            "source_title": row["source_title"],
            "source_url": row["source_url"],
            "source_page": row["source_page"],
            "verification_status": row["verification_status"],
            "score": score,
            "matched_words": sorted(matched_words)
        })

    results.sort(
        key=lambda item: (
            item["score"],
            len(item["matched_words"])
        ),
        reverse=True
    )

    return results[:max(1, limit)]


if __name__ == "__main__":

    question = input("Ask a technical question: ")

    results = search_knowledge(question)

    print("\nDEVANTRA KNOWLEDGE ENGINE V2")
    print("-" * 60)

    if not results:

        print("No sufficiently relevant knowledge found.")

    else:

        for item in results:

            print("\nTitle:", item["title"])
            print("Topic:", item["subtopic"])
            print("Information:", item["content"])
            print("Source:", item["source_title"])
            print("PDF Page:", item["source_page"])
            print("Status:", item["verification_status"])
            print("Matched words:", item["matched_words"])
            print("Relevance score:", item["score"])

    print("\nSearch completed.")
