"""
Marks the VLSI Design records that were checked against the book as 'verified'.

Book: CMOS VLSI Design: A Circuits and Systems Perspective, 4th edition,
Neil H. E. Weste and David Money Harris.

Page numbers are the printed page numbers of the book. They come from the book's
text and can be off by one: open the book at these pages and check each record
before you run this.

The text file the records were checked against does NOT contain the equations
(they are pictures in the PDF). So please compare these formulas yourself with the
printed book before you rely on them:
  - Long-channel I-V equations (Eq. 2.10, page 67)
  - Logical effort values of NAND and NOR gates (Table 4.2, page 156)
  - Minimum path delay D = N F^(1/N) + P (Eq. 4.40, page 165)
  - Switching power P = alpha C VDD^2 f (Eq. 5.10, page 185)

Run:  python verify_vlsi_weste.py
"""

from knowledge_db import get_connection

BOOK = ("CMOS VLSI Design: A Circuits and Systems Perspective, 4th edition "
        "(Neil H. E. Weste and David Money Harris)")

CHECKED = {
    "nMOS and pMOS Transistor Operation and Regions of Operation": "pp. 7-8, 63-64, 88",
    "CMOS Inverter Operation": "p. 9",
    "CMOS NAND, NOR and Compound Gates (Pull-Up and Pull-Down Networks)": "pp. 9-13",
    "Pass Transistors, Transmission Gates and Tristate Buffers": "pp. 12-14",
    "Long-Channel MOS I-V Characteristics": "pp. 64-67",
    "Nonideal MOS Effects: Body Effect, DIBL, Short-Channel Effect and Leakage": "pp. 74-77",
    "CMOS Inverter DC Transfer Characteristics and Beta Ratio": "pp. 87-91",
    "Noise Margins (NML and NMH) of a CMOS Gate": "pp. 91-92",
    "CMOS Fabrication Process: n-well, Photolithography and Layers": "pp. 19-24",
    "Lambda-Based Layout Design Rules": "pp. 24-25, 113-117",
    "Moore's Law and Device Scaling (Constant-Field, Constant-Voltage, Lateral)": "pp. 3-4, 254-256",
    "Logical Effort, Electrical Effort and Parasitic Delay of a Gate": "pp. 155-158",
    "Logical Effort of Paths and Optimal Number of Stages": "pp. 163-168",
    "Dynamic (Switching) Power Dissipation in CMOS": "pp. 185-186",
    "Static Power and Leakage Current in CMOS": "pp. 194-195",
    "Pseudo-nMOS and Dynamic (Domino) Logic": "pp. 335-343",
    "Latches, Flip-Flops and Two-Phase Sequencing in CMOS": "pp. 376-377, 391",
    "Synchronizers and Metastability in CMOS Circuits": "pp. 411-412",
    "CMOS Adders: Full Adder, Ripple-Carry, Carry-Lookahead, Carry-Skip and Carry-Select": "pp. 431, 436, 443",
    "SRAM: 6-Transistor Cell and Array Structure": "pp. 498-501, 522",
    "DRAM Cell and Comparison with SRAM": "p. 522",
    "ROM and Programmable Logic Array (PLA)": "pp. 527, 537",
    "Stuck-At Fault Model and Scan Design for Testability": "pp. 676-677, 681-682",
    "Structured Design Strategies: Hierarchy, Regularity, Modularity and Locality": "pp. 620-626",
}


def main():
    db = get_connection()
    done = 0
    for title, pages in CHECKED.items():
        cur = db.execute(
            """
            UPDATE knowledge_chunks
            SET verification_status = 'verified', source_title = ?, source_page = ?
            WHERE title = ?
            """,
            (BOOK, pages, title),
        )
        if cur.rowcount:
            done += 1
            print(f"verified: {title}  ({pages})")
        else:
            print(f"NOT FOUND: {title}")
    db.commit()
    db.close()
    print(f"\n{done} of {len(CHECKED)} records marked verified.")


if __name__ == "__main__":
    main()
