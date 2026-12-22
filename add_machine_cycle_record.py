from knowledge_db import get_connection

db = get_connection()

content = """
The original Intel 8051 uses an internal clock generator to control
CPU operations. The oscillator provides the timing reference.

MACHINE CYCLE:

One machine cycle consists of six states:
S1, S2, S3, S4, S5 and S6.

Each state lasts for two oscillator periods.
Therefore, one machine cycle contains 12 oscillator periods.

Each state is divided into two phases:
Phase 1 (P1) and Phase 2 (P2).

MACHINE CYCLE TIME:

Machine cycle time = 12 / Oscillator frequency.

The frequency must be expressed in Hz to obtain time in seconds.

Example:
If oscillator frequency = 12 MHz,

Machine cycle time = 12 / (12 x 10^6)
                   = 1 microsecond.

If oscillator frequency = 6 MHz,

Machine cycle time = 2 microseconds.

INSTRUCTION EXECUTION TIME:

Different 8051 instructions require different numbers of machine cycles.

Instruction execution time =
Number of machine cycles x Machine cycle time.

Examples for the original standard 8051:

INC A:
Requires 1 machine cycle.
At 12 MHz, execution time is 1 microsecond.

ADD A,#data:
Requires 1 machine cycle.
At 12 MHz, execution time is 1 microsecond.

INC DPTR:
Requires 2 machine cycles.
At 12 MHz, execution time is 2 microseconds.

MOVX:
Requires 2 machine cycles.
At 12 MHz, execution time is 2 microseconds.

MUL AB:
Requires 4 machine cycles.
At 12 MHz, execution time is 4 microseconds.

DIV AB:
Requires 4 machine cycles.
At 12 MHz, execution time is 4 microseconds.

IMPORTANT POINTS:

1. Not all instructions execute in one machine cycle.
2. The oscillator frequency determines the machine cycle duration.
3. The instruction determines how many machine cycles are needed.
4. MOVX requires two machine cycles for external Data Memory access.
5. MUL AB and DIV AB require four machine cycles in the original 8051.
6. Faster 8051-compatible derivatives may use different clock timing.
   Always check the specific microcontroller datasheet.

The machine cycle concept is important for instruction timing,
timer calculations, delay generation and real-time control applications.
"""

existing = db.execute(
    "SELECT id FROM knowledge_chunks WHERE title = ?",
    ("8051 Machine Cycles and Instruction Timing",)
).fetchone()

if existing:
    print("Record already exists:", existing["id"])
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
        "Machine Cycles and Timing",
        "8051 Machine Cycles and Instruction Timing",
        content,
        "8051, machine cycle, instruction timing, oscillator frequency, "
        "clock period, states, phases, INC, DPTR, MOVX, MUL, DIV",
        "Intel MCS-51 Microcontroller Family User's Manual",
        "https://web.mit.edu/6.115/www/document/8051.pdf",
        "Chapter 1, pages 1-17 to 1-19; Chapter 2 instruction timing tables",
        "verified"
    ))

    db.commit()
    print("8051 Machine Cycles record added successfully.")

db.close()