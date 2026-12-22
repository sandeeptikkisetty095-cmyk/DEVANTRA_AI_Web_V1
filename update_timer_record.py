
from knowledge_db import get_connection

db = get_connection()

content = """
The original 8051 contains two independent 16-bit timer/counters:
Timer 0 and Timer 1. They are used to measure time intervals,
count external events, measure pulse widths and generate interrupts.

TIMER REGISTERS:

Timer 0 uses TH0 (high byte) and TL0 (low byte).
Timer 1 uses TH1 (high byte) and TL1 (low byte).

TIMER MODE AND COUNTER MODE:

Timer Mode:
When C/T = 0 in TMOD, the timer receives the internal clock.
In the original 12-clock 8051, it increments once per machine cycle.

Counter Mode:
When C/T = 1, the counter counts external high-to-low transitions
at the T0 or T1 input pin.

TMOD REGISTER:

TMOD controls timer modes and operation.

Upper four bits (7-4) control Timer 1.
Lower four bits (3-0) control Timer 0.

Each group contains:

GATE: Enables external INT pin control when set.
C/T: Selects Timer mode (0) or Counter mode (1).
M1 and M0: Select the operating mode.

TCON REGISTER:

TF1 (TCON.7): Timer 1 overflow flag.
TR1 (TCON.6): Timer 1 run control bit.
TF0 (TCON.5): Timer 0 overflow flag.
TR0 (TCON.4): Timer 0 run control bit.

The TR bits start or stop their respective timers.
The TF flags indicate that a timer has overflowed.

FOUR OPERATING MODES:

MODE 0 - 13-BIT TIMER/COUNTER:
Uses THx and the lower five bits of TLx to form a 13-bit count.
It is compatible with the earlier MCS-48 timer design.

MODE 1 - 16-BIT TIMER/COUNTER:
Uses THx and TLx together as a 16-bit counter.
It counts from 0000H through FFFFH.
On overflow, the TF flag is set.

MODE 2 - 8-BIT AUTO-RELOAD:
TLx is the 8-bit counting register.
THx stores the reload value.
When TLx overflows, THx is automatically copied into TLx.
This is useful for repeated timing intervals and serial baud-rate generation.

MODE 3 - SPLIT TIMER MODE:
Timer 0 is divided into two independent 8-bit timers.
TL0 operates as an 8-bit timer/counter.
TH0 operates as an 8-bit timer using Timer 1 control bits.
Timer 1 stops its counting operation in this mode.

TIMER DELAY CALCULATION:

For the original 12-clock 8051:

Timer tick frequency = Oscillator frequency / 12.

Timer tick time = 12 / Oscillator frequency.

Example:
For a 12 MHz oscillator:

Timer tick time = 12 / 12,000,000
                = 1 microsecond.

For a 1 millisecond delay:
Required counts = 1000.

In Mode 1:
Initial count = 65536 - 1000
              = 64536
              = FC18H.

Load:
TH0 = FCH
TL0 = 18H

The timer overflows after 1000 timer increments.

IMPORTANT:
The timing above applies to the original standard 12-clock 8051.
Modern 8051-compatible microcontrollers may use different clock
dividers, so their datasheets must be checked.

Timer/counter knowledge is important for delay generation,
event counting, frequency measurement, baud-rate generation
and real-time embedded applications.
"""

result = db.execute("""
UPDATE knowledge_chunks
SET content = ?,
    keywords = ?,
    source_title = ?,
    source_url = ?,
    source_page = ?,
    verification_status = ?
WHERE id = 5
""", (
    content,
    "8051, Timer 0, Timer 1, timers, counters, TMOD, TCON, "
    "TH0, TL0, TH1, TL1, TF0, TF1, TR0, TR1, mode 0, "
    "mode 1, mode 2, mode 3, overflow, delay calculation",
    "Intel MCS-51 Family of Single Chip Microcomputers User's Manual, January 1981",
    "https://bitsavers.trailing-edge.com/components/intel/8051/MCS-51_Users_Manual_Jan81.pdf",
    "Chapter 2, pages 2-11 to 2-13",
    "verified"
))

db.commit()
print("Timer record updated:", result.rowcount)
print("8051 Timer 0 and Timer 1 information saved.")

db.close()
