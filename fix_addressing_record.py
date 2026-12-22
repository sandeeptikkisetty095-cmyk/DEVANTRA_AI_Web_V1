from knowledge_db import get_connection

db = get_connection()

content = """
The original 8051 has five general addressing modes for byte operands.

1. Register Addressing:
The operand is located in a register R0 to R7 of the currently selected register bank.
Example: MOV A,R2
Copies the contents of R2 into the Accumulator.

2. Direct Addressing:
The instruction specifies the 8-bit address of an internal RAM location or a Special Function Register (SFR).
Example: MOV A,30H
Copies the contents of RAM address 30H into the Accumulator.
Example: MOV A,P1
Reads Port 1 into the Accumulator.

Direct Bit Addressing:
This allows individual bits in bit-addressable RAM and SFRs to be accessed.
Example: SETB P1.0 sets Port 1 bit 0.
Example: CLR P1.0 clears Port 1 bit 0.
Bit addressing is a form of direct addressing, not a separate sixth general byte-addressing mode.

3. Register-Indirect Addressing:
The address of the operand is held in R0 or R1. The @ symbol indicates indirect addressing.
Example:
MOV R0,#30H
MOV A,@R0
Copies the contents of RAM address 30H into the Accumulator.

4. Immediate Addressing:
A constant value is included directly in the instruction using #.
Example: MOV A,#55H
Loads hexadecimal 55H into the Accumulator.

5. Base-Register-Plus-Index-Register Indirect Addressing:
Used to read lookup-table data from Program Memory. The effective address is formed by adding the Accumulator to DPTR or PC.
Examples:
MOVC A,@A+DPTR
MOVC A,@A+PC
MOVC reads a byte from Program Memory.

Branch Destination Addressing Modes:
These are separate program-memory addressing modes used by branch instructions.

Relative Addressing:
Uses a signed 8-bit displacement relative to the next instruction.
Example: SJMP LOOP

Absolute Addressing:
Uses an 11-bit destination address within the same 2 KB program-memory page.
Example: AJMP LABEL

Long Addressing:
Uses a 16-bit destination address and can reach anywhere in the 64 KB Program Memory address space.
Example: LJMP START

The addressing modes allow the 8051 to access registers, internal RAM, SFRs, individual bits, constants, lookup tables and program destinations.
"""

db.execute("""
UPDATE knowledge_chunks
SET content = ?,
    keywords = ?,
    source_title = ?,
    source_url = ?,
    source_page = ?,
    verification_status = ?
WHERE id = 12
""", (
    content,
    "8051, addressing modes, register, direct, indirect, immediate, indexed, bit addressing, relative, absolute, long, MOV, MOVC, SJMP, AJMP, LJMP",
    "Intel MCS-51 Family of Single Chip Microcomputers User's Manual, January 1981",
    "https://ftpmirror.your.org/pub/misc/bitsavers/components/intel/8051/MCS-51_Users_Manual_Jan81.pdf",
    "Chapter 3, pages 3-2 to 3-4",
    "verified"
))

db.commit()
print("Addressing Modes record corrected:", db.execute(
    "SELECT changes()"
).fetchone()[0])

db.close()
