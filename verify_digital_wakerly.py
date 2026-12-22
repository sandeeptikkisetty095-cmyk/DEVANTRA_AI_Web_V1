"""
Marks the Digital Electronics records that were checked against the book as 'verified'.

Book: Digital Design: Principles and Practices, John F. Wakerly.

Page numbers are the printed page numbers of the book, with the chapter, because
this copy repeats some page numbers between chapters 6 and 7. They come from the
book's text and can be off by one: open the book at these pages and check each
record before you run this.

Run:  python verify_digital_wakerly.py
Only these records are touched. 'Basic Logic Gates and Truth Tables' and
'NAND and NOR as Universal Gates' stay 'unverified' because they were NOT found
in the book text; verify them with another source later.
"""

from knowledge_db import get_connection

BOOK = "Digital Design: Principles and Practices (John F. Wakerly)"

CHECKED = {
    "Binary, Octal and Hexadecimal Number Systems and Conversions": "Chapter 2, pp. 22-27",
    "Signed-Magnitude, Ones'-Complement and Two's-Complement Numbers": "Chapter 2, pp. 31-35",
    "Two's-Complement Addition, Subtraction and Overflow": "Chapter 2, pp. 35-39",
    "Binary-Coded Decimal (BCD)": "Chapter 2, pp. 44-46",
    "Gray Code": "Chapter 2, pp. 47-49",
    "Parity Bit, Hamming Distance and Error-Detecting Codes": "Chapter 2, pp. 54-56",
    "Boolean (Switching) Algebra, Theorems and De Morgan's Theorems": "Chapter 4, pp. 193-202",
    "Minterms, Maxterms, Canonical Sum and Canonical Product": "Chapter 4, pp. 205-209",
    "Karnaugh Map Minimization, Prime Implicants and Don't Cares": "Chapter 4, pp. 219-231",
    "Static Hazards and Glitches in Combinational Circuits": "Chapter 4, pp. 242-246",
    "DC Noise Margin and Fanout of Logic Gates": "Chapter 3, pp. 92, 97, 105-106",
    "Binary Decoder": "Chapter 5, pp. 313-315",
    "Encoder and Priority Encoder": "Chapter 5, pp. 336-339",
    "Multiplexer (MUX)": "Chapter 5, pp. 358-359",
    "XOR Gate and Parity Generator and Checker Circuits": "Chapter 5, pp. 371-373",
    "Digital Comparator": "Chapter 5, pp. 379-380",
    "Half Adder, Full Adder and Ripple Adder": "Chapter 5, pp. 391-393",
    "S-R Latch and D Latch": "Chapter 7, pp. 437-442",
    "Edge-Triggered D Flip-Flop, Setup Time and Hold Time": "Chapter 7, pp. 442-444",
    "J-K and T Flip-Flops and Characteristic Equations": "Chapter 7, pp. 450, 454-455; Chapter 8, p. 596",
    "Mealy and Moore State Machines": "Chapter 7, pp. 452-454",
    "Ripple (Asynchronous) and Synchronous Counters": "Chapter 8, pp. 595-598",
    "Shift Registers": "Chapter 8, pp. 614-616",
    "Metastability and Synchronizer Failure": "Chapter 7, pp. 438, 443; Chapter 8, p. 667",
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
