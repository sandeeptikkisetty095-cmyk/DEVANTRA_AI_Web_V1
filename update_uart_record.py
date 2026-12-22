
from knowledge_db import get_connection

db = get_connection()

content = """
The original Intel 8051 contains a full-duplex UART serial
communication interface. Full-duplex means that data can be
transmitted and received simultaneously.

SERIAL COMMUNICATION PINS:

TXD (P3.1): Serial data transmission output.
RXD (P3.0): Serial data reception input.

UART REGISTERS:

SCON - Serial Control Register, address 98H.
SBUF - Serial Data Buffer Register, address 99H.
PCON - Power Control Register, address 87H.

SCON REGISTER BITS:

SM0 (SCON.7): Serial communication mode selection bit.
SM1 (SCON.6): Serial communication mode selection bit.
SM2 (SCON.5): Multiprocessor communication control.
REN (SCON.4): Enables serial reception when set.
TB8 (SCON.3): Ninth transmitted data bit in Modes 2 and 3.
RB8 (SCON.2): Ninth received data bit in Modes 2 and 3;
in Mode 1 it can hold the received stop bit when SM2 = 0.
TI (SCON.1): Transmit interrupt flag.
RI (SCON.0): Receive interrupt flag.

TI and RI are set by hardware and must be cleared by software.

SERIAL COMMUNICATION MODES:

Mode 0:
8-bit shift-register operation with fixed baud rate.
Baud rate = Oscillator frequency / 12.

Mode 1:
8-bit UART with one start bit and one stop bit.
Baud rate is variable and can be generated using Timer 1.

Mode 2:
9-bit UART with fixed baud rate.
Baud rate = Oscillator frequency / 64 when SMOD = 0.
Baud rate = Oscillator frequency / 32 when SMOD = 1.

Mode 3:
9-bit UART with variable baud rate.
Timer 1 can generate its baud rate.

Timer 1 is used to generate variable baud rates for
serial Modes 1 and 3 in the original 8051.

TIMER 1 MODE 2 BAUD-RATE GENERATION:

Timer 1 is commonly configured in Mode 2 (8-bit auto-reload)
to generate the baud rate for serial communication Modes 1 and 3.

The Timer 1 interrupt should be disabled when Timer 1 is used
as the baud-rate generator.

Original baud-rate formula:

Baud Rate = (K x Oscillator Frequency) /
            (32 x 12 x (256 - TH1))

SMOD and K relationship:

SMOD = 0, K = 1.
SMOD = 1, K = 2.

SMOD is bit 7 of the PCON register.

Rearranged formula for calculating TH1:

TH1 = 256 - (K x Oscillator Frequency) /
      (384 x Required Baud Rate)

IMPORTANT:
TH1 must be an integer. Rounding may cause baud-rate error.
Always verify the calculated baud rate using the original formula.

WORKED EXAMPLE:

Given:
Oscillator frequency = 11.0592 MHz = 11059200 Hz.
Required baud rate = 9600.
Timer 1 operating mode = Mode 2.

Case 1: SMOD = 0.

K = 1.

TH1 = 256 - (1 x 11059200) / (384 x 9600)

TH1 = 256 - 11059200 / 3686400

TH1 = 256 - 3

TH1 = 253 decimal = FDH.

Verification:

Baud Rate = (1 x 11059200) / (384 x (256 - 253))

Baud Rate = 11059200 / (384 x 3)

Baud Rate = 9600 baud.

Case 2: SMOD = 1.

K = 2.

TH1 = 256 - (2 x 11059200) / (384 x 9600)

TH1 = 256 - 22118400 / 3686400

TH1 = 256 - 6

TH1 = 250 decimal = FAH.

Verification:

Baud Rate = (2 x 11059200) / (384 x (256 - 250))

Baud Rate = 22118400 / (384 x 6)

Baud Rate = 9600 baud.

COMPARISON:

SMOD = 0:
K = 1, TH1 = 253 = FDH, baud rate = 9600.

SMOD = 1:
K = 2, TH1 = 250 = FAH, baud rate = 9600.

With SMOD = 1 and TH1 = FDH, the baud rate becomes 19200.

UART INITIALIZATION EXAMPLE:

; Example: 9600 baud, 11.0592 MHz crystal, SMOD = 1

ORG 0000H
LJMP MAIN

ORG 0030H

MAIN:
    ORL PCON,#80H
    MOV TMOD,#20H
    MOV TH1,#0FAH
    MOV TL1,#0FAH
    MOV SCON,#50H
    CLR ET1
    SETB TR1

    MOV A,#'A'
    MOV SBUF,A

WAIT:
    JNB TI,WAIT
    CLR TI

HERE:
    SJMP HERE

END

PROGRAM EXPLANATION:

ORL PCON,#80H sets SMOD to 1.
MOV TMOD,#20H selects Timer 1 Mode 2.
MOV TH1,#0FAH loads the reload value.
MOV TL1,#0FAH loads the initial timer count.
MOV SCON,#50H selects UART Mode 1 and enables reception.
CLR ET1 disables the Timer 1 interrupt.
SETB TR1 starts Timer 1.
MOV A,#'A' loads the ASCII character A.
MOV SBUF,A starts serial transmission.
JNB TI,WAIT waits for transmission completion.
CLR TI clears the transmit flag.
SJMP HERE keeps the program in an infinite loop.

The original 8051 has no Timer 2. Timer 2 baud-rate generation
is available in the 8052 and certain later derivatives.

These details apply to the original standard 8051.
Check the specific device datasheet when using derivatives.
"""

result = db.execute("""
UPDATE knowledge_chunks
SET content = ?,
    keywords = ?,
    source_title = ?,
    source_url = ?,
    source_page = ?,
    verification_status = ?
WHERE id = 6
""", (
    content,
    "8051, UART, serial communication, full duplex, "
    "TXD, RXD, SCON, SBUF, PCON, SMOD, TI, RI, REN, "
    "serial modes, Timer 1, Mode 2, baud rate, "
    "TH1, FDH, FAH, 9600 baud, 19200 baud",
    "Intel MCS-51 Microcontroller Family User's Manual, February 1994",
    "https://bitsavers.trailing-edge.com/components/intel/8051/MCS-51_Users_Manual_Feb94.pdf",
    "Chapter 2, pages 2-19 to 2-20; Chapter 3, pages 3-13 to 3-15",
    "verified"
))

db.commit()

print("UART record updated:", result.rowcount)
print("8051 UART and baud-rate information saved.")

db.close()
