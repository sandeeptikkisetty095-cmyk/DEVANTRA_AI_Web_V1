"""
Marks the 8085 records that were checked against the book as 'verified'.

Book: The 8085 Microprocessor: Architecture, Programming and Interfacing,
      K. Udaya Kumar and B. S. Umashankar, Pearson Education, 2008.

Page numbers are printed book pages, found from the book's text, so they can be
off by one. Open the book at these pages and check each record before you run this.

Run:  python verify_8085_book.py
Only these 8 records are touched. The 12 other draft records stay 'unverified'.
"""

from knowledge_db import get_connection

BOOK = ("The 8085 Microprocessor: Architecture, Programming and Interfacing "
        "(K. Udaya Kumar and B. S. Umashankar, Pearson Education, 2008)")

CHECKED = {
    "8085 Microprocessor Features and Overview": "pp. 29-33, 128-129, 134-135, 297-299, 445",
    "8085 Registers and Flag Register": "pp. 34-36, 66-68, 92-93, 136-137",
    "8085 Address/Data Multiplexing and ALE": "pp. 31-33, 136-137",
    "8085 Control and Status Signals": "pp. 30-35, 135-137, 445",
    "8085 Timing, T-states and Machine Cycles": "pp. 135, 140-151",
    "8085 Interrupts": "pp. 283-299",
    "8085 Addressing Modes": "pp. 59-62",
    "8085 Stack and Stack Pointer": "pp. 90-94",
}


def main():
    db = get_connection()
    done = 0
    for title, pages in CHECKED.items():
        cur = db.execute(
            """
            UPDATE knowledge_chunks
            SET verification_status = 'verified', source_title = ?, source_page = ?
            WHERE title = ?
            """,
            (BOOK, pages, title),
        )
        if cur.rowcount:
            done += 1
            print(f"verified: {title}  ({pages})")
        else:
            print(f"NOT FOUND: {title}")
    db.commit()
    db.close()
    print(f"\n{done} of {len(CHECKED)} records marked verified.")


if __name__ == "__main__":
    main()
