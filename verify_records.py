"""
Review draft knowledge records and mark them verified.

DEVANTRA only uses records whose status is 'verified', so check each record
against your book first, then record the real source title and page.

Usage (run from the project folder):

  python verify_records.py list                  show all unverified records
  python verify_records.py show 21               print one record in full
  python verify_records.py verify 21 "Book title" "page 123" ["url"]
  python verify_records.py unverify 21           put a record back to unverified
"""

import sys
from knowledge_db import get_connection


def list_records():
    with get_connection() as db:
        rows = db.execute(
            """
            SELECT id, topic, title, verification_status
            FROM knowledge_chunks
            WHERE verification_status != 'verified'
            ORDER BY topic, id
            """
        ).fetchall()

    if not rows:
        print("No unverified records.")
        return

    print(f"{len(rows)} unverified records:\n")
    for row in rows:
        print(f"  [{row['id']:>3}] {row['topic']}  |  {row['title']}")


def show_record(record_id):
    with get_connection() as db:
        row = db.execute(
            "SELECT * FROM knowledge_chunks WHERE id = ?", (record_id,)
        ).fetchone()

    if row is None:
        print(f"No record with id {record_id}.")
        return

    print(f"ID:       {row['id']}")
    print(f"Topic:    {row['topic']}")
    print(f"Title:    {row['title']}")
    print(f"Keywords: {row['keywords']}")
    print(f"Status:   {row['verification_status']}")
    print(f"Source:   {row['source_title']}  page {row['source_page']}")
    print("-" * 60)
    print(row["content"])


def verify_record(record_id, source_title, source_page, source_url=None):
    with get_connection() as db:
        cursor = db.execute(
            """
            UPDATE knowledge_chunks
            SET verification_status = 'verified',
                source_title = ?,
                source_page = ?,
                source_url = ?
            WHERE id = ?
            """,
            (source_title, source_page, source_url, record_id),
        )
        db.commit()

    if cursor.rowcount == 0:
        print(f"No record with id {record_id}.")
    else:
        print(f"Record {record_id} marked verified: {source_title}, {source_page}")


def unverify_record(record_id):
    with get_connection() as db:
        cursor = db.execute(
            "UPDATE knowledge_chunks SET verification_status = 'unverified' WHERE id = ?",
            (record_id,),
        )
        db.commit()

    if cursor.rowcount == 0:
        print(f"No record with id {record_id}.")
    else:
        print(f"Record {record_id} set back to unverified.")


def main():
    args = sys.argv[1:]

    if not args or args[0] == "list":
        list_records()
    elif args[0] == "show" and len(args) == 2:
        show_record(int(args[1]))
    elif args[0] == "verify" and len(args) in (4, 5):
        url = args[4] if len(args) == 5 else None
        verify_record(int(args[1]), args[2], args[3], url)
    elif args[0] == "unverify" and len(args) == 2:
        unverify_record(int(args[1]))
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
