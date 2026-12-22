from knowledge_db import get_connection

db = get_connection()

content = """
The Program Status Word (PSW) is an 8-bit, bit-addressable special function register (SFR) located at address D0H in the original 8051. It contains status flags and register bank selection bits.

PSW bit descriptions:

CY (PSW.7): Carry flag. Indicates carry or borrow conditions in arithmetic operations.

AC (PSW.6): Auxiliary Carry flag. Used mainly in BCD arithmetic.

F0 (PSW.5): User-definable general-purpose flag.

RS1 (PSW.4) and RS0 (PSW.3): Register bank selection bits. They select one of the four register banks.

OV (PSW.2): Overflow flag. Indicates signed arithmetic overflow.

PSW.1: User-definable status flag. Intel leaves its symbol blank in the bit table. It is sometimes called F1 in learning materials. It is not an unused bit.

P (PSW.0): Parity flag. Hardware sets P to 1 when the accumulator contains an odd number of 1 bits and clears it when the number is even.

The PSW is used to monitor arithmetic results, maintain status flags and control register bank selection.
"""

result = db.execute("""
UPDATE knowledge_chunks
SET content = ?,
    keywords = ?,
    verification_status = ?
WHERE id = ?
""", (
    content,
    "8051, PSW, program status word, CY, AC, F0, F1, RS1, RS0, OV, parity, P, user flag, register bank",
    "verified",
    10
))

db.commit()

print("Rows updated:", result.rowcount)
print("PSW record correction completed.")

db.close()
