
from knowledge_db import get_connection

db = get_connection()

content = """
The original 8051 instruction set contains 51 basic operations,
classified into five functional groups. Different addressing modes
produce 111 instruction forms.

1. ARITHMETIC OPERATIONS:

These instructions perform arithmetic calculations.

ADD - Adds source data to the Accumulator.
ADDC - Adds source data and Carry to the Accumulator.
SUBB - Subtracts source data and Carry.
INC - Increments a value by one.
DEC - Decrements a value by one.
MUL AB - Multiplies A and B; 16-bit result is stored in B:A.
DIV AB - Divides A by B; quotient goes to A and remainder to B.
DA A - Decimal adjustment for BCD addition.

Example:
MOV A,#25H
ADD A,#15H

Result: A = 3AH.

2. LOGICAL OPERATIONS FOR BYTE VARIABLES:

These instructions perform bitwise logical and rotation operations.

ANL - Logical AND.
ORL - Logical OR.
XRL - Exclusive OR.
CLR A - Clears the Accumulator.
CPL A - Complements the Accumulator.
RL A - Rotates Accumulator left.
RR A - Rotates Accumulator right.
RLC A - Rotates left through Carry.
RRC A - Rotates right through Carry.
SWAP A - Exchanges upper and lower nibbles.

Example:
MOV A,#5AH
ANL A,#0FH

Result: A = 0AH.

3. DATA TRANSFER INSTRUCTIONS:

These instructions transfer data between registers and memory.

MOV - Transfers data between registers, RAM and SFRs.
MOVX - Transfers data between Accumulator and external Data Memory.
MOVC - Reads data from Program Memory.
PUSH - Saves a byte on the stack.
POP - Retrieves a byte from the stack.
XCH - Exchanges data with the Accumulator.
XCHD - Exchanges the lower nibble with indirectly addressed RAM.

Example:
MOV A,#55H
MOV 30H,A

This stores 55H in internal RAM address 30H.

4. BOOLEAN VARIABLE MANIPULATION:

These instructions operate on individual bits.

SETB - Sets a bit to 1.
CLR bit - Clears a bit to 0.
CPL bit - Complements a bit.
MOV C,bit - Copies a bit into Carry.
MOV bit,C - Copies Carry into a bit.
ANL C,bit - Performs AND with Carry.
ORL C,bit - Performs OR with Carry.

Example:
SETB P1.0
CLR P1.1

This sets Port 1 bit 0 and clears Port 1 bit 1.

5. PROGRAM BRANCHING AND MACHINE CONTROL:

These instructions change program execution flow.

Unconditional jumps:
SJMP - Short relative jump.
AJMP - Absolute jump within the same 2 KB program page.
LJMP - Long jump anywhere in Program Memory.
JMP @A+DPTR - Computed jump using A and DPTR.

Conditional jumps:
JZ - Jump if Accumulator is zero.
JNZ - Jump if Accumulator is not zero.
JC - Jump if Carry is set.
JNC - Jump if Carry is clear.
JB - Jump if a bit is set.
JNB - Jump if a bit is not set.
JBC - Jump if a bit is set, then clear it.
CJNE - Compare and jump if not equal.
DJNZ - Decrement and jump if not zero.

Subroutine and control instructions:
ACALL - Absolute subroutine call.
LCALL - Long subroutine call.
RET - Return from subroutine.
RETI - Return from interrupt service routine.
NOP - No operation.

Example:
MOV R7,#05H
LOOP:
DJNZ R7,LOOP

This decrements R7 and repeats until it becomes zero.

The five groups form the basic instruction set used for
8051 arithmetic, logic, data movement, bit operations
and program control.
"""

existing = db.execute(
    "SELECT id FROM knowledge_chunks WHERE title = ?",
    ("8051 Instruction Set",)
).fetchone()

if existing:
    print("Instruction Set record already exists:", existing["id"])
else:
    db.execute("""
    INSERT INTO knowledge_chunks
    (subject, branch, topic, subtopic, title, content, keywords,
     source_title, source_url, source_page, verification_status)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        "Microcontrollers",
        "ECE",
        "8051 Microcontroller",
        "Instruction Set",
        "8051 Instruction Set",
        content,
        "8051, instruction set, arithmetic, logical, data transfer, "
        "Boolean, branching, ADD, ADDC, SUBB, MUL, DIV, MOV, MOVX, "
        "MOVC, ANL, ORL, XRL, SETB, CLR, SJMP, LJMP, DJNZ, RET",
        "Intel MCS-51 Microcontroller Family User's Manual",
        "https://web.mit.edu/6.115/www/document/8051.pdf",
        "Instruction Set Overview and instruction summary tables",
        "verified"
    ))

    db.commit()
    print("8051 Instruction Set record added successfully.")

db.close()
