from knowledge_db import get_connection

db = get_connection()

content = """
The 8051 stack is a Last-In, First-Out (LIFO) storage area located in internal RAM. It stores temporary data and return addresses during subroutine calls and interrupts.

The Stack Pointer (SP) is an 8-bit register. After reset, SP is initialized to 07H. Therefore, the first PUSH operation stores data at internal RAM address 08H.

The stack grows towards higher RAM addresses. During PUSH, SP is incremented first and then the data is stored at the address pointed to by SP. During POP, data is read from the current stack location and SP is decremented.

The CALL instruction (ACALL or LCALL) saves the return address on the stack. RET retrieves the return address and continues program execution. RETI is used to return from an interrupt service routine.

The original 8051 has 128 bytes of internal RAM. The stack must be placed in available RAM without overwriting register banks or other data.

Example:
MOV SP,#2FH
MOV A,#55H
PUSH ACC
CLR A
POP ACC

After PUSH, SP becomes 30H and the value 55H is stored at RAM location 30H. After POP, ACC becomes 55H and SP returns to 2FH.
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
    "Stack and Stack Pointer",
    "8051 Stack and Stack Pointer",
    content,
    "8051, stack, stack pointer, SP, PUSH, POP, CALL, RET, RETI, internal RAM, LIFO",
    "Intel MCS-51 Microcontroller Family User's Manual",
    "https://web.mit.edu/6.115/www/document/8051.pdf",
    "2-63 to 2-65; 113",
    "verified"
))

db.commit()
print("8051 Stack record added successfully.")

db.close()
