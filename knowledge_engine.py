
import re
from knowledge_db import get_connection

STOP_WORDS = {
    "what", "is", "the", "a", "an", "of", "for",
    "to", "in", "on", "and", "explain", "tell", "me",
    "about", "how", "does", "do", "work",
    "can", "could", "would", "should", "please"
}

# Common terms that should not determine relevance by themselves.
GENERIC_WORDS = {
    "8051", "microcontroller", "microcontrollers"
}


def tokenize(text):
    """Convert text into exact searchable words."""
    if not text:
        return set()

    return set(re.findall(r"[a-zA-Z0-9]+", text.lower()))


def search_knowledge(query, limit=5):
    query_words = tokenize(query)
    query_words -= STOP_WORDS

    if not query_words:
        return []

    meaningful_words = query_words - GENERIC_WORDS

    if not meaningful_words:
        meaningful_words = query_words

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
        primary_matches = set()

        # Exact word matching with field-specific importance.
        fields = [
            (title_words, 8),
            (subtopic_words, 6),
            (keyword_words, 5),
            (topic_words, 3),
            (content_words, 1)
        ]

        for field_words, weight in fields:
            matches = query_words.intersection(field_words)

            score += len(matches) * weight
            matched_words.update(matches)

        # Require a meaningful match in the main topic fields.
        primary_matches.update(
            meaningful_words.intersection(title_words)
        )
        primary_matches.update(
            meaningful_words.intersection(subtopic_words)
        )
        primary_matches.update(
            meaningful_words.intersection(keyword_words)
        )

        # Give verified records a small priority.
        status = (row["verification_status"] or "").lower()

        if status == "verified":
            score += 2

        # Avoid returning unrelated records.
        if not primary_matches:
            continue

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
    question = input("Ask a question about 8051: ")

    results = search_knowledge(question)

    print("\nDEVANTRA KNOWLEDGE SEARCH")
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

