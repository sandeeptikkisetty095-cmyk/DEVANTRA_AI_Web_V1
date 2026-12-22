from knowledge_db import get_connection

db = get_connection()

content = """
The 8051 uses different addressing modes to access data and operands.

1. Immediate Addressing:
A constant value is included directly in the instruction using #.
Example: MOV A,#55H
This loads 55H into the Accumulator.

2. Register Addressing:
The operand is stored in one of the selected register bank registers R0 to R7.
Example: MOV A,R2
This copies the contents of R2 into the Accumulator.

3. Direct Addressing:
The instruction specifies an 8-bit address of internal RAM or a Special Function Register (SFR).
Example: MOV A,30H
This copies data from RAM address 30H into the Accumulator.
Example: MOV A,P1
This reads Port 1 into the Accumulator.

4. Register-Indirect Addressing:
A register contains the address of the data. R0 or R1 can point to internal RAM.
The @ symbol indicates indirect addressing.
Example:
MOV R0,#30H
MOV A,@R0
The Accumulator receives the contents of RAM address 30H.

5. Indexed Addressing:
This mode reads lookup-table data from Program Memory. The effective address is formed by adding the Accumulator to DPTR or PC.
Examples:
MOVC A,@A+DPTR
MOVC A,@A+PC

Bit Addressing:
The 8051 can access individual bits in bit-addressable RAM and SFR locations.
Example: SETB P1.0 sets Port 1 bit 0.
Example: CLR P1.0 clears Port 1 bit 0.

Register-specific instructions:
Some instructions operate on a particular register directly without specifying its address separately.

These addressing modes help the 8051 access constants, registers, internal RAM, SFRs, individual bits and Program Memory lookup tables.
"""

db.execute("""
INSERT INTO knowledge_chunks
(subject, branch, topic, subtopic, title, content, keywords,
 source_title, source_url, source_page, verification_status)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", (
    "Microcontrollers",
    "ECE",
    "8051 Microcontroller",
    "Addressing Modes",
    "8051 Addressing Modes",
    content,
    "8051, addressing modes, immediate, register, direct, indirect, indexed, bit addressing, MOV, MOVC, accumulator, DPTR, PC",
    "Intel MCS-51 Microcontroller Family User's Manual",
    "https://web.mit.edu/6.115/www/document/8051.pdf",
    "1-10",
    "verified"
))

db.commit()
print("8051 Addressing Modes record added successfully.")
db.close()
