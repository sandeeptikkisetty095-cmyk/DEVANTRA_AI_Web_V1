from knowledge_db import get_connection

db = get_connection()

row = db.execute(
    "SELECT content FROM knowledge_chunks WHERE id = 5"
).fetchone()

if not row:
    raise SystemExit("Timer record 5 not found.")

content = row["content"]

replacements = {
    "Enables external INT pin control when set.":

    "When GATE = 1, the timer runs only when TRx = 1 "
    "and the corresponding INTx pin is HIGH. "
    "When GATE = 0, TRx alone controls the timer.",

    """When C/T = 1, the counter counts external high-to-low transitions
at the T0 or T1 input pin.""":

    """When C/T = 1, the counter detects falling edges (HIGH-to-LOW)
on the T0 or T1 input pin. The input is sampled once per machine cycle.
A HIGH sample followed by a LOW sample is counted as one event.""",

    """Timer 0 is divided into two independent 8-bit timers.
TL0 operates as an 8-bit timer/counter.
TH0 operates as an 8-bit timer using Timer 1 control bits.
Timer 1 stops its counting operation in this mode.""":

    """Timer 0 is split into two independent 8-bit units: TL0 and TH0.

TL0 operates as an 8-bit timer/counter using Timer 0 control bits:
TR0, TF0, GATE0 and C/T0.

TH0 operates as an 8-bit timer only. It uses Timer 1 control bits
TR1 and TF1 and can generate the Timer 1 interrupt.

Timer 1's normal counting operation is stopped in this mode.
It may still be used for serial baud-rate generation or other
applications that do not require its interrupt."""
}

for old, new in replacements.items():
    if old not in content:
        raise SystemExit("Expected text was not found. No changes saved.")
    content = content.replace(old, new, 1)

db.execute(
    "UPDATE knowledge_chunks SET content = ? WHERE id = 5",
    (content,)
)

db.commit()

print("Timer record corrections:", 3)
print("Record 5 updated successfully.")

db.close()
