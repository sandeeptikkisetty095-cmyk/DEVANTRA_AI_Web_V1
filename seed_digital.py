
from knowledge_db import initialize_database, get_connection

SOURCE_TITLE = "Digital Electronics - Foundational Reference Notes"
SOURCE_URL = "https://www.allaboutcircuits.com/textbook/digital/"
SOURCE_PAGE = "Topic reference"

RECORDS = [
    {
        "subtopic": "Number Systems",
        "title": "Introduction to Number Systems",
        "content": "A number system represents numerical values using a set of symbols and a base called the radix. Common digital systems are decimal (base 10), binary (base 2), octal (base 8), and hexadecimal (base 16).",
        "keywords": "number system, radix, base, decimal, binary, octal, hexadecimal"
    },
    {
        "subtopic": "Number Systems",
        "title": "Binary Number System",
        "content": "The binary number system has radix 2 and uses only two digits, 0 and 1. Each binary position represents a power of 2, starting from 2^0 at the rightmost position.",
        "keywords": "binary, base 2, bits, powers of 2"
    },
    {
        "subtopic": "Number Systems",
        "title": "Decimal Number System",
        "content": "The decimal number system has radix 10 and uses digits from 0 to 9. Each position represents a power of 10.",
        "keywords": "decimal, base 10, digits"
    },
    {
        "subtopic": "Number Systems",
        "title": "Octal Number System",
        "content": "The octal number system has radix 8 and uses digits from 0 to 7. Each octal digit corresponds to a group of three binary bits.",
        "keywords": "octal, base 8, binary conversion"
    },
    {
        "subtopic": "Number Systems",
        "title": "Hexadecimal Number System",
        "content": "The hexadecimal number system has radix 16 and uses digits 0 to 9 and letters A to F. Each hexadecimal digit corresponds to four binary bits.",
        "keywords": "hexadecimal, base 16, hex, binary conversion"
    },
    {
        "subtopic": "Number Conversions",
        "title": "Binary to Decimal Conversion",
        "content": "To convert an unsigned binary integer to decimal, multiply each bit by its corresponding power of 2 and add the results. For example, (1011)2 = 1x8 + 0x4 + 1x2 + 1x1 = (11)10.",
        "keywords": "binary to decimal, conversion, positional weights"
    },
    {
        "subtopic": "Number Conversions",
        "title": "Decimal to Binary Conversion",
        "content": "To convert a positive decimal integer to binary, repeatedly divide the number by 2 and record each remainder. Read the remainders from bottom to top to obtain the binary representation.",
        "keywords": "decimal to binary, repeated division, remainder"
    },
    {
        "subtopic": "Binary Arithmetic",
        "title": "Binary Addition",
        "content": "Binary addition follows four basic rules: 0+0=0, 0+1=1, 1+0=1, and 1+1=10. In the last case, write 0 and carry 1 to the next position.",
        "keywords": "binary addition, carry, arithmetic"
    },
    {
        "subtopic": "Binary Arithmetic",
        "title": "Binary Subtraction",
        "content": "Binary subtraction follows the rules 0-0=0, 1-0=1, 1-1=0, and 0-1 requires borrowing. When borrowing from the next position, the current position becomes 10 in binary.",
        "keywords": "binary subtraction, borrow, arithmetic"
    },
    {
        "subtopic": "Logic Gates",
        "title": "AND Gate",
        "content": "An AND gate produces output 1 only when all its inputs are 1. For two inputs A and B, the Boolean expression is Y = A.B.",
        "keywords": "AND gate, logic gate, Boolean expression, truth table"
    },
    {
        "subtopic": "Logic Gates",
        "title": "OR Gate",
        "content": "An OR gate produces output 1 when at least one input is 1. For two inputs A and B, the Boolean expression is Y = A+B.",
        "keywords": "OR gate, logic gate, Boolean expression"
    },
    {
        "subtopic": "Logic Gates",
        "title": "NOT Gate",
        "content": "A NOT gate produces the complement of its input. For input A, the output is Y = NOT A, also written as A'.",
        "keywords": "NOT gate, inverter, complement"
    },
    {
        "subtopic": "Logic Gates",
        "title": "NAND and NOR Gates",
        "content": "A NAND gate is the complement of an AND gate, so its output is Y = NOT(A.B). A NOR gate is the complement of an OR gate, so its output is Y = NOT(A+B). NAND and NOR are universal gates because either type alone can implement any Boolean function.",
        "keywords": "NAND, NOR, universal gates, logic gates"
    },
    {
        "subtopic": "Logic Gates",
        "title": "XOR and XNOR Gates",
        "content": "An XOR gate produces output 1 when its two inputs are different. Its expression is Y = A'B + AB'. An XNOR gate produces output 1 when its two inputs are equal. Its expression is Y = AB + A'B'.",
        "keywords": "XOR, XNOR, exclusive OR, exclusive NOR"
    },
    {
        "subtopic": "Boolean Algebra",
        "title": "Boolean Algebra Basic Laws",
        "content": "Important Boolean algebra laws include identity: A+0=A and A.1=A; null: A+1=1 and A.0=0; idempotent: A+A=A and A.A=A; complement: A+A'=1 and A.A'=0; and involution: (A')'=A.",
        "keywords": "Boolean algebra, identity law, null law, idempotent law, complement law"
    },
    {
        "subtopic": "Boolean Algebra",
        "title": "De Morgan's Theorems",
        "content": "De Morgan's first theorem states that the complement of a sum equals the product of the complements: (A+B)' = A'.B'. The second theorem states that the complement of a product equals the sum of the complements: (A.B)' = A'+B'.",
        "keywords": "De Morgan theorem, Boolean algebra, complement, logic"
    },
    {
        "subtopic": "K-Maps",
        "title": "Introduction to Karnaugh Maps",
        "content": "A Karnaugh map (K-map) is a graphical method for simplifying Boolean expressions. Adjacent cells differ in exactly one variable. Groups are formed in sizes that are powers of two, such as 1, 2, 4, 8, or 16 cells.",
        "keywords": "K-map, Karnaugh map, Boolean simplification, grouping"
    },
    {
        "subtopic": "Combinational Circuits",
        "title": "Half Adder",
        "content": "A half adder adds two one-bit binary inputs A and B. Its sum output is S = A XOR B and its carry output is C = A.B. It has no carry input.",
        "keywords": "half adder, sum, carry, combinational circuit"
    },
    {
        "subtopic": "Combinational Circuits",
        "title": "Full Adder",
        "content": "A full adder adds three one-bit inputs A, B, and Cin. Its sum is S = A XOR B XOR Cin. Its carry output is Cout = AB + ACin + BCin.",
        "keywords": "full adder, sum, carry input, carry output"
    },
    {
        "subtopic": "Sequential Circuits",
        "title": "Introduction to Flip-Flops",
        "content": "A flip-flop is a bistable sequential logic circuit that stores one bit of information. Common types include SR, JK, D, and T flip-flops. Their outputs depend on stored state and, where applicable, clock-triggered input conditions.",
        "keywords": "flip-flop, SR, JK, D, T, sequential circuit, memory"
    }
]


def seed_database():
    initialize_database()

    with get_connection() as db:
        for record in RECORDS:
            db.execute("""
                INSERT INTO knowledge_chunks (
                    subject, branch, topic, subtopic, title, content,
                    keywords, source_title, source_url, source_page,
                    verification_status, version
                )
                SELECT
                    :subject, :branch, :topic, :subtopic, :title, :content,
                    :keywords, :source_title, :source_url, :source_page,
                    :verification_status, :version
                WHERE NOT EXISTS (
                    SELECT 1 FROM knowledge_chunks
                    WHERE title = :title
                      AND source_title = :source_title
                      AND source_page = :source_page
                )
            """, {
                **record,
                "subject": "Digital Electronics",
                "branch": "ECE",
                "topic": "Digital Electronics",
                "source_title": SOURCE_TITLE,
                "source_url": SOURCE_URL,
                "source_page": SOURCE_PAGE,
                "verification_status": "unverified",
                "version": "1.0"
            })

    with get_connection() as db:
        count = db.execute("""
            SELECT COUNT(*) FROM knowledge_chunks
            WHERE subject = 'Digital Electronics'
        """).fetchone()[0]

    print("Digital Electronics seed completed.")
    print("Total Digital Electronics records:", count)
    print("New records in this seed:", len(RECORDS))


if __name__ == "__main__":
    seed_database()
