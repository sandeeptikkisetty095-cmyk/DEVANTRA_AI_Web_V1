
from knowledge_db import get_connection

with get_connection() as db:
    rows = db.execute("""
        SELECT id, subtopic, title, source_page, verification_status
        FROM knowledge_chunks
        WHERE topic = '8051 Microcontroller'
        ORDER BY id
    """).fetchall()

    print("\nDEVANTRA - 8051 KNOWLEDGE DATABASE")
    print("-" * 60)

    for row in rows:
        print(
            f"ID: {row['id']} | "
            f"Topic: {row['subtopic']} | "
            f"Title: {row['title']} | "
            f"PDF Page: {row['source_page']} | "
            f"Status: {row['verification_status']}"
        )

    print("-" * 60)
    print("Total records:", len(rows))
