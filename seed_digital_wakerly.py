"""
Adds DRAFT knowledge records for Digital Electronics.

All records are added as 'unverified'. DEVANTRA only uses 'verified' records,
so nothing changes in the app until you mark a record verified.
Use verify_digital_wakerly.py to verify the records that were checked against
Wakerly, Digital Design: Principles and Practices.

Run once:   python seed_digital_wakerly.py
Safe to run again: existing drafts are refreshed; verified records are never changed.
"""

from knowledge_db import get_connection, initialize_database

SUBJECT = "Digital Electronics"
BRANCH = "ECE"

NUM = "Number Systems and Codes"
BOOL = "Boolean Algebra and Logic Design"
LOGIC = "Logic Gates and Logic Levels"
COMB = "Combinational Circuits"
SEQ = "Sequential Circuits"

RECORDS = [

    # ------------------------------------------------------------------
    # NUMBER SYSTEMS AND CODES
    # ------------------------------------------------------------------
    {
        "topic": NUM,
        "subtopic": "Binary, Octal and Hexadecimal Numbers",
        "title": "Binary, Octal and Hexadecimal Number Systems and Conversions",
        "keywords": "number system, number systems, binary, octal, hexadecimal, hex, radix, base, conversion, conversions, binary to octal, binary to hexadecimal, decimal to binary, MSB, LSB, positional number system",
        "content": """
A positional number system has a radix (base) r. Each digit is multiplied by a power of r that depends on its position. Binary uses radix 2, octal radix 8, decimal radix 10 and hexadecimal radix 16.

1. Digits used:
- Binary: 0 and 1.
- Octal: 0 to 7.
- Hexadecimal: 0 to 9 and A to F (A = 10, B = 11, C = 12, D = 13, E = 14, F = 15).

2. The leftmost bit of a binary number is the most significant bit (MSB); the rightmost is the least significant bit (LSB).

3. Binary to octal: starting at the binary point, group the bits in threes and replace each group by one octal digit. Binary to hexadecimal: group the bits in fours. Add zeros at the left (and at the right of the binary point) to complete a group.
Example: 1000 1100 1110 (binary) = 8CE (hexadecimal); 100 011 001 110 (binary) = 4316 (octal).

4. Octal or hexadecimal to binary: replace each digit by its 3-bit or 4-bit group.

5. Octal and hexadecimal are convenient because their radices are powers of 2 (8 = 2^3, 16 = 2^4). Hexadecimal is used far more today, because digital systems process 8-bit bytes and one byte is exactly two hexadecimal digits.

6. Binary to decimal: add the weights of the 1 bits. Example: 10011 (binary) = 16 + 2 + 1 = 19.

7. Decimal to another radix r (integer part): divide the number repeatedly by r. The successive remainders give the digits from right to left (LSB first).
""",
    },
    {
        "topic": NUM,
        "subtopic": "Negative Number Representations",
        "title": "Signed-Magnitude, Ones'-Complement and Two's-Complement Numbers",
        "keywords": "signed magnitude, sign magnitude, ones complement, one's complement, twos complement, two's complement, negative number, negative numbers, sign bit, signed number, signed numbers, radix complement, range of numbers",
        "content": """
Digital systems must represent negative numbers using only bits. Three common methods for n-bit numbers:

1. Signed-magnitude: the MSB is the sign bit and the remaining bits give the magnitude. The range is -(2^(n-1) - 1) to +(2^(n-1) - 1). There are two representations of zero (+0 and -0). Adders are complex because the circuit must compare signs and magnitudes.

2. Ones'-complement: a negative number is formed by complementing every bit of the positive number. There are also two representations of zero (all 0s and all 1s).

3. Two's-complement: the most common method in digital systems.
- The MSB is the sign bit; a number is negative if and only if its MSB is 1.
- The weight of the MSB is -2^(n-1) instead of +2^(n-1).
- Range: -2^(n-1) to +(2^(n-1) - 1). For 8 bits this is -128 to +127.
- Zero has only one representation (all 0s), and it is considered positive.
- A carry out of the MSB position is ignored in two's-complement operations.

Two's-complement adders are much simpler than signed-magnitude adders, which is why almost all computers use two's-complement.
""",
    },
    {
        "topic": NUM,
        "subtopic": "Two's-Complement Addition and Overflow",
        "title": "Two's-Complement Addition, Subtraction and Overflow",
        "keywords": "overflow, two's complement addition, twos complement addition, two's complement subtraction, subtraction, signed addition, overflow detection, carry, binary addition, binary subtraction",
        "content": """
Two's-complement numbers are added with ordinary binary addition, and the carry out of the MSB is ignored. Subtraction is done by adding the two's complement (negative) of the number being subtracted, so one adder handles both operations.

Overflow:
1. Overflow occurs when the result of an addition is outside the range of the number system (for 8 bits, outside -128 to +127).
2. Addition of two numbers with different signs can never overflow.
3. Addition of two numbers with the same sign can overflow.
4. Simple rule: an addition overflows if the signs of the two addends are the same and the sign of the sum is different from the sign of the addends.
5. The same rule can be stated using carries: overflow occurs when the carry into the sign (MSB) position is different from the carry out of the sign position.

Do not confuse overflow with carry: in unsigned arithmetic a carry out of the MSB indicates an error, while in two's-complement arithmetic that carry is simply ignored and overflow is detected with the rule above.
""",
    },
    {
        "topic": NUM,
        "subtopic": "BCD",
        "title": "Binary-Coded Decimal (BCD)",
        "keywords": "BCD, binary coded decimal, binary-coded decimal, decimal code, decimal codes, packed BCD, 8421 code, unused code words",
        "content": """
Binary-coded decimal (BCD) represents each decimal digit by its own 4-bit binary code.

1. The code words 0000 to 1001 represent the digits 0 to 9.
2. The code words 1010 to 1111 are not used (invalid in BCD).
3. Converting between BCD and decimal is a direct substitution of four bits for each decimal digit. Example: decimal 59 = 0101 1001 in BCD.
4. Packed BCD puts two BCD digits in one 8-bit byte, so one byte holds 0 to 99, compared with 0 to 255 for an unsigned 8-bit binary number.
5. Advantage: easy conversion to and from decimal displays. Disadvantage: it is less compact than pure binary, because 6 of the 16 four-bit combinations are wasted.
""",
    },
    {
        "topic": NUM,
        "subtopic": "Gray Code",
        "title": "Gray Code",
        "keywords": "gray code, reflected code, reflected binary code, unit distance code, shaft encoder, position encoder, gray code construction",
        "content": """
Gray code is a binary code in which only one bit changes between any two successive code words.

1. Use: electromechanical position sensors such as the encoding disk of a shaft encoder. With ordinary binary, several bits change at the same time at some borders (for example from 011 to 100). Because the contacts are not perfectly aligned, a wrong value can be read. With Gray code only one bit changes at each border, so a borderline reading gives the value on one side or the other of the border.

2. Construction (reflected code):
- A 1-bit Gray code has two code words: 0 and 1.
- The first 2^n code words of an (n+1)-bit Gray code are the n-bit Gray code words in order with a leading 0 added.
- The last 2^n code words are the same n-bit words in reverse order with a leading 1 added.

3. 2-bit Gray code: 00, 01, 11, 10. 3-bit Gray code: 000, 001, 011, 010, 110, 111, 101, 100.

4. The same one-bit-change ordering is used for the row and column labels of a Karnaugh map.
""",
    },
    {
        "topic": NUM,
        "subtopic": "Parity and Error Detection",
        "title": "Parity Bit, Hamming Distance and Error-Detecting Codes",
        "keywords": "parity, parity bit, even parity, odd parity, error detection, error detecting code, hamming distance, distance, single error, parity code, error-detecting",
        "content": """
Hamming distance: the distance between two n-bit strings is the number of bit positions in which they differ. For example, 001 and 100 have distance 2.

Error detection:
1. To detect all single-bit errors, the code words must have a minimum distance of 2, so that no code word is next to another code word.
2. A parity bit is one extra bit added to the information bits to give a minimum-distance-2 code.
- Even-parity code: the parity bit is chosen so that the total number of 1s in the code word is even (the bit is 0 if the information bits already have an even number of 1s, otherwise 1).
- Odd-parity code: the total number of 1s is odd.
3. Example (3 information bits, even parity): 101 becomes 1010; 111 becomes 1111.
4. A 1-bit parity code detects any error in an odd number of bits, but it does not detect 2-bit errors, because changing two bits leaves the parity unchanged.
5. A parity code can only detect errors; it cannot say which bit is wrong, so it cannot correct them.
""",
    },

    # ------------------------------------------------------------------
    # BOOLEAN ALGEBRA AND LOGIC DESIGN
    # ------------------------------------------------------------------
    {
        "topic": BOOL,
        "subtopic": "Switching Algebra",
        "title": "Boolean (Switching) Algebra, Theorems and De Morgan's Theorems",
        "keywords": "boolean algebra, switching algebra, boolean theorems, de morgan, demorgan, de morgan's theorem, de morgan's theorems, duality, principle of duality, consensus theorem, absorption, axioms, logic simplification",
        "content": """
Switching algebra (Boolean algebra) deals with variables that take only the values 0 and 1. AND is written with a dot (X . Y), OR with a plus sign (X + Y) and NOT with a prime (X'). Multiplication (AND) has precedence over addition (OR).

Axioms (each has a dual):
- 0 . 0 = 0 and 1 + 1 = 1
- 1 . 1 = 1 and 0 + 0 = 0
- 0 . 1 = 1 . 0 = 0 and 1 + 0 = 0 + 1 = 1
These five pairs completely define the algebra; every other result can be proved from them.

Principle of duality: any identity remains true if 0 and 1 are swapped and AND and OR are swapped throughout.

Useful theorems:
- X + 0 = X and X . 1 = X
- X + 1 = 1 and X . 0 = 0
- X + X = X and X . X = X
- X + X' = 1 and X . X' = 0
- X + X . Y = X and X . (X + Y) = X (absorption or covering)
- Consensus: X . Y + X' . Z + Y . Z = X . Y + X' . Z

De Morgan's theorems:
- (X . Y)' = X' + Y' : a complemented AND equals an OR of the complemented inputs.
- (X + Y)' = X' . Y' : a complemented OR equals an AND of the complemented inputs.
They hold for any number of variables and are used to convert between AND-OR and NAND or NOR forms.
""",
    },
    {
        "topic": BOOL,
        "subtopic": "Canonical Forms",
        "title": "Minterms, Maxterms, Canonical Sum and Canonical Product",
        "keywords": "minterm, minterms, maxterm, maxterms, canonical sum, canonical product, canonical form, sum of products, product of sums, SOP, POS, standard form, on-set, off-set, truth table",
        "content": """
For an n-variable function the truth table has 2^n rows, numbered 0 to 2^n - 1.

1. Minterm i: the product (AND) of all n variables that is 1 only for row i of the truth table. A variable appears complemented if its bit in the binary form of i is 0, and uncomplemented if the bit is 1. Example: row 5 (101) gives the minterm X . Y' . Z.

2. Maxterm i: the sum (OR) of all n variables that is 0 only for row i. A variable appears complemented if its bit is 1. Example: maxterm 5 (101) is X' + Y + Z'.

3. Canonical sum (sum of minterms): the OR of the minterms for the rows where the function is 1. This list is the on-set, written with the sigma symbol, for example sum of m(1, 2, 5).

4. Canonical product (product of maxterms): the AND of the maxterms for the rows where the function is 0. This list is the off-set, written with the pi symbol, for example product of M(1, 2, 5).

5. To change between a minterm list and a maxterm list, take the set complement of the list numbers within 0 to 2^n - 1.

Any logic function can be written as a canonical sum and as a canonical product. Both are unique for a given function but are usually not minimal.
""",
    },
    {
        "topic": BOOL,
        "subtopic": "Karnaugh Map Minimization",
        "title": "Karnaugh Map Minimization, Prime Implicants and Don't Cares",
        "keywords": "karnaugh map, k-map, kmap, k map, minimization, minimal sum, prime implicant, prime implicants, essential prime implicant, don't care, dont care, don't cares, grouping, logic simplification, adjacent cells",
        "content": """
A Karnaugh map (K-map) is a graphical form of a truth table. A map for an n-variable function has 2^n cells, one for each minterm.

1. Cell numbering: the row and column labels are in Gray-code order (00, 01, 11, 10), so each cell differs from each adjacent neighbour in exactly one variable. Cells on opposite edges of the map are also adjacent.

2. Method for a minimal sum of products:
- Mark the cells where the function is 1 (and the don't-care cells).
- Combine adjacent 1-cells into the largest possible rectangles of 2, 4, 8 ... cells. Each rectangle is one product term, and a bigger rectangle gives a term with fewer variables.
- A prime implicant is a largest possible group (it cannot be combined with another group to make a bigger one).
- An essential prime implicant covers at least one 1-cell that is covered by no other prime implicant (a distinguished 1-cell). Every essential prime implicant must be included in the minimal sum.
- Then choose the fewest remaining prime implicants needed to cover all other 1-cells.
- A minimal sum is always a sum of prime implicants.

3. Don't-care input combinations: for some inputs the output does not matter (the inputs never occur, or the output is not used). They are listed in the d-set and can be treated as 1 or 0, whichever gives larger groups. Example: for a BCD input, minterms 10 to 15 never occur and are don't-cares.
""",
    },
    {
        "topic": BOOL,
        "subtopic": "Static Hazards",
        "title": "Static Hazards and Glitches in Combinational Circuits",
        "keywords": "hazard, hazards, static hazard, static-1 hazard, static 1 hazard, static-0 hazard, glitch, glitches, consensus term, hazard free, hazard-free",
        "content": """
A glitch is a short unwanted pulse at the output of a combinational circuit. A hazard is the possibility that a circuit's output produces a glitch.

1. Static-1 hazard: the possibility of a 0 glitch at an output that should stay at a steady 1 when one input changes. It happens in an AND-OR circuit when two input combinations that differ in one variable are covered by different product terms, and one term turns off before the other turns on.

2. Static-0 hazard: the possibility of a 1 glitch when the output should stay at a steady 0.

3. Removing a static-1 hazard: add an extra product term (AND gate) that covers the hazardous pair of input combinations. The extra term is the consensus of the two original terms. On a K-map this means adding a group that overlaps both groups.

4. A properly designed two-level product-of-sums (OR-AND) circuit has no static-1 hazards, but it may have static-0 hazards.

5. Hazards matter when the output feeds an asynchronous input such as a latch or flip-flop clock or reset, where a glitch can cause a wrong state change.
""",
    },

    # ------------------------------------------------------------------
    # LOGIC LEVELS
    # ------------------------------------------------------------------
    {
        "topic": LOGIC,
        "subtopic": "Noise Margin and Fanout",
        "title": "DC Noise Margin and Fanout of Logic Gates",
        "keywords": "noise margin, dc noise margin, fanout, fan-out, fan out, logic levels, VIL, VIH, VOL, VOH, logic family, logic families, CMOS, HC series",
        "content": """
Logic families specify voltage levels for inputs and outputs:
- VOLmax: the highest voltage an output produces in the LOW state.
- VILmax: the highest voltage an input still reads reliably as LOW.
- VOHmin: the lowest voltage an output produces in the HIGH state.
- VIHmin: the lowest voltage an input still reads reliably as HIGH.

DC noise margin is how much noise it takes to corrupt a worst-case output voltage into a value that the input may not recognize.
- LOW-state noise margin = VILmax - VOLmax.
- HIGH-state noise margin = VOHmin - VIHmin.
Both margins must be nonnegative for devices to work together. Example from the book: for HC-series CMOS, VILmax = 1.35 V and VOLmax = 0.1 V, so the LOW-state noise margin is 1.25 V.

Fanout is the number and type of inputs that can be connected to a given output. The HIGH-state fanout and LOW-state fanout can differ, and the overall fanout of a gate is the minimum of the two. The HC-series output driving HC-series inputs has a fanout of 20 in the book's example.

Good noise margins matter most when devices from different families are used in one circuit.
""",
    },

    # ------------------------------------------------------------------
    # COMBINATIONAL CIRCUITS
    # ------------------------------------------------------------------
    {
        "topic": COMB,
        "subtopic": "Decoders",
        "title": "Binary Decoder",
        "keywords": "decoder, decoders, binary decoder, 2 to 4 decoder, 3 to 8 decoder, n to 2n decoder, enable input, one hot, one-out-of, address decoder",
        "content": """
A binary decoder has an n-bit binary input code and 2^n outputs, and activates exactly one output for each input combination (a 1-out-of-2^n output code). It is called an n-to-2^n decoder.

1. 2-to-4 decoder: inputs I1, I0 represent an integer from 0 to 3. Output Yi is 1 if and only if the input code is the binary form of i and the enable input EN is asserted; otherwise it is 0. With EN = 0 all outputs are inactive.

2. Examples: 2-to-4 (2 inputs, 4 outputs), 3-to-8 (3 inputs, 8 outputs), 4-to-16 (4 inputs, 16 outputs).

3. Each output of a decoder is one minterm of the input variables, so a decoder with an OR gate can implement any function written as a sum of minterms.

4. Uses: memory and I/O address decoding, selecting one device among many, driving displays.
""",
    },
    {
        "topic": COMB,
        "subtopic": "Encoders",
        "title": "Encoder and Priority Encoder",
        "keywords": "encoder, encoders, priority encoder, 8 to 3 encoder, binary encoder, priority, 74x148",
        "content": """
An encoder is a device whose output code has fewer bits than its input code. It does the opposite job of a decoder.

1. Binary encoder: a 2^n-to-n encoder. Its input is a 1-out-of-2^n code (exactly one input should be 1) and its output is the n-bit binary number of that input. Example: an 8-to-3 encoder.

2. Problem: if two or more inputs are 1 at the same time, a simple encoder gives a wrong output. For example, if inputs I2 and I4 of an 8-to-3 encoder are both 1, the output is 110 (the number 6), which is neither 2 nor 4.

3. Priority encoder: the inputs are given priorities. When several inputs are asserted, the output is the number of the highest-priority input. A priority encoder also normally provides an output showing that at least one input is active.

4. Uses: encoding the highest-priority interrupt request, keyboard encoding.
""",
    },
    {
        "topic": COMB,
        "subtopic": "Multiplexers",
        "title": "Multiplexer (MUX)",
        "keywords": "multiplexer, multiplexers, mux, data selector, 4 to 1 multiplexer, 8 to 1 multiplexer, select inputs, 74x151, selector",
        "content": """
A multiplexer (mux) is a digital switch: it connects data from one of n sources to its output.

1. A multiplexer with n data sources needs s select inputs, where s = log2(n). So a 2-to-1 mux has 1 select line, a 4-to-1 mux has 2, an 8-to-1 mux has 3 and a 16-to-1 mux has 4.

2. An enable input EN lets the multiplexer operate. In the book's model, when EN = 0 all the outputs are 0.

3. Commercial multiplexers are limited by package pins and are usually sold in 16-pin packages. Example: the 74x151 selects among eight 1-bit inputs, using select inputs C, B and A (C is the most significant).

4. Application: selecting one of several registers as the source of data for an ALU. Example: a 3-bit field in an instruction drives the select inputs of an 8-input, 16-bit multiplexer whose data inputs are the eight registers.
""",
    },
    {
        "topic": COMB,
        "subtopic": "XOR and Parity Circuits",
        "title": "XOR Gate and Parity Generator and Checker Circuits",
        "keywords": "XOR, exclusive or, exclusive-or, XNOR, parity generator, parity checker, parity circuit, odd parity circuit, even parity circuit, 74x280",
        "content": """
The EXCLUSIVE OR (XOR) function is written with the symbol (+) in a circle. For two inputs, the output is 1 when exactly one input is 1: X xor Y = X . Y' + X' . Y. XNOR is the complement of XOR.

1. XOR is not one of the basic functions of switching algebra, but discrete XOR gates are used often. For example, a 74x86 package has four XOR gates.

2. Any two signals (inputs or output) of an XOR or XNOR gate can be complemented without changing the logic function.

3. Parity circuits: n XOR gates in a cascade form a circuit with n + 1 inputs and one output. This is an odd-parity circuit, because its output is 1 if an odd number of its inputs are 1. Arranging the gates as a tree makes the circuit faster. Inverting the output gives an even-parity circuit, whose output is 1 if an even number of inputs are 1.

4. Uses: generating a parity bit at the transmitter and checking parity at the receiver. Example: a 9-bit parity generator such as the 74x280.
""",
    },
    {
        "topic": COMB,
        "subtopic": "Comparators",
        "title": "Digital Comparator",
        "keywords": "comparator, comparators, equality comparator, magnitude comparator, compare, binary comparator, device select, equal",
        "content": """
A comparator is a circuit that compares two binary words and indicates whether they are equal.

1. Equality comparison is used often in computer systems and device interfaces. Example: a device is enabled when its "device select" word equals a fixed "device ID".

2. For each bit position, an XOR (or XNOR) gate shows whether the two bits differ (or match). For two n-bit words A and B, the words are equal when all n bit pairs match, that is, when all the XNOR outputs are 1 (all the XOR outputs are 0).

3. Comparators can be built as an iterative circuit, with identical stages one per bit, each passing the result on to the next.
""",
    },
    {
        "topic": COMB,
        "subtopic": "Adders",
        "title": "Half Adder, Full Adder and Ripple Adder",
        "keywords": "adder, adders, half adder, full adder, ripple adder, ripple carry adder, carry, sum, binary adder, carry look ahead",
        "content": """
Half adder: adds two 1-bit operands X and Y and produces a 2-bit result, the half sum HS and the carry out CO.
- HS = X xor Y = X . Y' + X' . Y
- CO = X . Y

Full adder: adds X, Y and a carry input CIN, and produces a sum S and a carry output COUT.
- S = X xor Y xor CIN
- COUT = X . Y + X . CIN + Y . CIN
Because it has a carry input, a full adder can be chained to add numbers of more than one bit.

Ripple adder: an n-bit adder made from n full adders. The carry input of the least significant stage is normally 0, and the COUT of each full adder connects to the CIN of the next more significant full adder.

Speed: a ripple adder is slow, because in the worst case a carry must travel from the least significant stage to the most significant one (for example when one addend is 11...11 and the other is 00...01). The delay grows with the number of bits.
""",
    },

    # ------------------------------------------------------------------
    # SEQUENTIAL CIRCUITS
    # ------------------------------------------------------------------
    {
        "topic": SEQ,
        "subtopic": "Latches",
        "title": "S-R Latch and D Latch",
        "keywords": "latch, latches, SR latch, S-R latch, set reset latch, D latch, transparent latch, bistable, storage element, level sensitive, memory element, sequential circuit",
        "content": """
Latches and flip-flops are the basic building blocks of sequential circuits. A latch and a flip-flop behave differently and must not be confused (for example the 74x373 is a latch and the 74x374 is a flip-flop).

S-R (set-reset) latch:
1. A NOR-based S-R latch has inputs S and R and outputs Q and QN. QN is normally the complement of Q.
2. S = 1, R = 0 sets the latch (Q = 1); S = 0, R = 1 resets it (Q = 0); S = R = 0 keeps the previous state.
3. Characteristic equation: Q* = S + R' . Q, where Q* is the next value of Q.
4. S = R = 1 is avoided: both outputs are forced to the same value (0 in the NOR version), so QN is no longer the complement of Q.
5. A pulse shorter than the minimum pulse width on S or R can leave the latch in a metastable state.

D latch:
1. It has a data input D and a control input C (also called ENABLE, CLK or G).
2. When C is asserted the latch is open: Q follows D, so the latch is transparent.
3. When C is negated the latch closes: Q keeps its last value and ignores D.
4. Characteristic equation: Q* = D (while open).
5. The D latch removes the S = R = 1 problem of the S-R latch.
""",
    },
    {
        "topic": SEQ,
        "subtopic": "D Flip-Flop and Timing",
        "title": "Edge-Triggered D Flip-Flop, Setup Time and Hold Time",
        "keywords": "D flip-flop, flip-flop, flip flop, edge triggered, edge-triggered, master slave, master-slave, setup time, hold time, clock edge, positive edge, rising edge, timing",
        "content": """
A positive-edge-triggered D flip-flop samples its D input and changes its Q and QN outputs only at the rising edge of the clock (CLK).

1. Structure: it combines two D latches in a master-slave arrangement. The first (master) latch is open and follows D while CLK = 0. When CLK goes to 1 the master closes, and its output is passed to the second (slave) latch, which then sets Q.

2. Behaviour: Q takes the value D had just before the rising edge, and holds it until the next rising edge. Characteristic equation: Q* = D.

3. Setup and hold times: the D input must not change in a small window around the clock edge.
- Setup time (t_setup): the D input must be stable for at least this time before the active clock edge.
- Hold time (t_hold): the D input must stay stable for at least this time after the clock edge.

4. If setup and hold times are violated, the output is unpredictable. It may go to a stable 0 or 1, or it may oscillate or become metastable (halfway between 0 and 1).

5. Many flip-flops also have asynchronous preset (PR) and clear (CLR) inputs.
""",
    },
    {
        "topic": SEQ,
        "subtopic": "JK and T Flip-Flops",
        "title": "J-K and T Flip-Flops and Characteristic Equations",
        "keywords": "JK flip-flop, J-K flip-flop, J K flip flop, T flip-flop, toggle flip-flop, characteristic equation, characteristic equations, next state, toggle, Q*, race around",
        "content": """
A characteristic equation gives the next state Q* (the next value of Q) of a latch or flip-flop as a function of its current state and inputs. It describes the function only, not the detailed timing (latching or edge-triggered).

Characteristic equations:
- S-R latch: Q* = S + R' . Q
- D latch and D flip-flop: Q* = D
- J-K flip-flop: Q* = J . Q' + K' . Q
- T flip-flop (changes state on every clock edge): Q* = Q'
- T flip-flop with enable: Q* = EN . Q' + EN' . Q

J-K flip-flop behaviour, from its characteristic equation:
- J = 0, K = 0: no change (Q* = Q)
- J = 1, K = 0: set (Q* = 1)
- J = 0, K = 1: reset (Q* = 0)
- J = 1, K = 1: toggle (Q* = Q')

T flip-flop: toggles (changes state) on every active clock edge. If T is used as an enable input, the flip-flop toggles only when T = 1. T flip-flops are the natural element for counters.
""",
    },
    {
        "topic": SEQ,
        "subtopic": "Mealy and Moore Machines",
        "title": "Mealy and Moore State Machines",
        "keywords": "mealy, moore, mealy machine, moore machine, state machine, finite state machine, FSM, state diagram, state table, next state logic, output logic, sequential circuit analysis",
        "content": """
A clocked synchronous state machine has a state memory (flip-flops driven by a common clock), next-state logic F and output logic G.

1. Next state = F(current state, inputs). This is the same for both models.

2. Mealy machine: the outputs depend on both the current state and the inputs: Output = G(current state, input). Because the output depends on the input, it can change as soon as the input changes.

3. Moore machine: the outputs depend on the current state alone: Output = G(current state). The outputs change only when the state changes (at a clock edge).

4. The only difference between the two models is how the outputs are generated.

5. Analysis uses a state/output table or a state diagram. In a state diagram for a Moore machine the output is written inside the state; for a Mealy machine it is written on the transition (input/output).

6. A Mealy machine's outputs can be pipelined, by passing them through extra flip-flops, which is good for timing.
""",
    },
    {
        "topic": SEQ,
        "subtopic": "Counters",
        "title": "Ripple (Asynchronous) and Synchronous Counters",
        "keywords": "counter, counters, ripple counter, asynchronous counter, synchronous counter, binary counter, modulo counter, T flip-flop counter, up counter, counting",
        "content": """
A binary counter counts through the states 0, 1, 2, ..., 2^n - 1 and then returns to 0. Each state is the corresponding n-bit binary integer.

Ripple (asynchronous) counter:
1. An n-bit binary ripple counter needs just n T flip-flops and no other components.
2. Each flip-flop toggles when the previous (less significant) bit changes from 1 to 0, so that bit acts as the clock of the next flip-flop.
3. It is called a ripple counter because the carry information ripples from the least significant to the most significant bit, one bit at a time. The delays add up, so it is slow and the outputs do not all change at the same time.

Synchronous counter:
1. All flip-flops share the same clock and change together.
2. Each bit toggles only if the count enable (CNTEN) is asserted and all lower-order bits are 1, so each flip-flop has an enable input fed by AND gates.
3. In the simple form, the enable signals pass through a chain of AND gates (a synchronous serial counter), and if the clock period is too short the change in the LSB may not reach the MSB in time.
4. This is avoided by driving each enable input with its own AND gate that looks at all lower bits at once.

Comparison: a synchronous counter is faster and free of ripple delay, while a ripple counter needs less hardware.
""",
    },
    {
        "topic": SEQ,
        "subtopic": "Shift Registers",
        "title": "Shift Registers",
        "keywords": "shift register, shift registers, SISO, SIPO, PISO, PIPO, serial in serial out, serial in parallel out, parallel in serial out, parallel in parallel out, serial to parallel, parallel to serial",
        "content": """
A shift register is an n-bit register with a provision for shifting its stored data by one bit position at each tick of the clock.

Types:
1. Serial-in, serial-out (SISO): a new bit is applied at the serial input (SERIN) at each clock tick. It appears at the serial output (SEROUT) after n clock ticks and is lost one tick later. An n-bit register can therefore delay a signal by n clock ticks.
2. Serial-in, parallel-out (SIPO): the bits shifted in can all be read at once on the parallel outputs. Used to convert serial data to parallel.
3. Parallel-in, serial-out (PISO): a load/shift control lets all bits be loaded at once, and they are then shifted out one at a time. Used to convert parallel data to serial.
4. Parallel-in, parallel-out (PIPO): data can be loaded in parallel and read in parallel.

Applications: serial-to-parallel and parallel-to-serial conversion, time delay, and building counters.
""",
    },
    {
        "topic": SEQ,
        "subtopic": "Metastability",
        "title": "Metastability and Synchronizer Failure",
        "keywords": "metastability, metastable, metastable state, synchronizer, synchronizer failure, asynchronous input, clock domain, setup hold violation, mean time between failures",
        "content": """
Metastability is a state of a latch or flip-flop in which the output is neither a valid 0 nor a valid 1, but at some voltage in between, and stays there for a random length of time before settling to 0 or 1.

1. Cause: the setup or hold time is violated (the D input changes inside the window around the clock edge), or a latch receives a pulse that is shorter than its minimum pulse width. Asynchronous inputs, which are not tied to the system clock, can cause this.

2. The flip-flop will eventually return to a stable state on its own, but the time it takes is not known in advance and the final state (0 or 1) is unpredictable.

3. Synchronizer failure occurs if a system uses a synchronizer's output while it is still in the metastable state.

4. Remedy: make the system wait long enough before using the synchronizer's output, so that the mean time between synchronizer failures is very large (several orders of magnitude longer than the expected life of the product). Metastability cannot be removed completely; it can only be made very unlikely.
""",
    },

    # ------------------------------------------------------------------
    # DRAFTS NOT CHECKED AGAINST WAKERLY (stay unverified)
    # ------------------------------------------------------------------
    {
        "topic": LOGIC,
        "subtopic": "Basic Gates",
        "title": "Basic Logic Gates and Truth Tables",
        "keywords": "logic gate, logic gates, AND gate, OR gate, NOT gate, inverter, NAND gate, NOR gate, XOR gate, XNOR gate, truth table, gates, basic gates",
        "content": """
A logic gate is a circuit that produces an output that is a Boolean function of its inputs.

1. NOT (inverter): Y = A'. The output is the complement of the input.
2. AND: Y = A . B. The output is 1 only when all inputs are 1.
3. OR: Y = A + B. The output is 1 when at least one input is 1.
4. NAND: Y = (A . B)'. The output is 0 only when all inputs are 1.
5. NOR: Y = (A + B)'. The output is 1 only when all inputs are 0.
6. XOR: Y = A xor B. For two inputs the output is 1 when the inputs differ.
7. XNOR: Y = (A xor B)'. For two inputs the output is 1 when the inputs are equal.

Truth table of two-input gates (A B: AND OR NAND NOR XOR XNOR):
- 0 0: 0 0 1 1 0 1
- 0 1: 0 1 1 0 1 0
- 1 0: 0 1 1 0 1 0
- 1 1: 1 1 0 0 0 1
""",
    },
    {
        "topic": LOGIC,
        "subtopic": "Universal Gates",
        "title": "NAND and NOR as Universal Gates",
        "keywords": "universal gate, universal gates, NAND universal, NOR universal, NAND only, NOR only, implement using NAND, implement using NOR, NAND implementation, NOR implementation",
        "content": """
NAND and NOR gates are called universal gates, because any logic function can be built using only NAND gates or only NOR gates.

Using only NAND gates:
- NOT: connect both inputs together: A' = (A . A)'.
- AND: a NAND followed by a NAND used as an inverter: A . B = ((A . B)')'.
- OR: invert each input with a NAND, then NAND them: A + B = (A' . B')'.

Using only NOR gates:
- NOT: connect both inputs together: A' = (A + A)'.
- OR: a NOR followed by a NOR used as an inverter: A + B = ((A + B)')'.
- AND: invert each input with a NOR, then NOR them: A . B = (A' + B')'.

A two-level AND-OR (sum-of-products) circuit can be turned into a two-level NAND-NAND circuit by replacing every gate with a NAND gate. A two-level OR-AND (product-of-sums) circuit becomes NOR-NOR in the same way.

NAND and NOR gates are also generally faster and smaller than AND and OR gates in most technologies.
""",
    },
]


def main():
    initialize_database()
    db = get_connection()
    added = 0
    updated = 0
    skipped = 0

    for record in RECORDS:
        exists = db.execute(
            "SELECT 1 FROM knowledge_chunks WHERE title = ?",
            (record["title"],)
        ).fetchone()

        if exists:
            # Refresh the text of drafts, but never touch a verified record.
            cur = db.execute(
                "UPDATE knowledge_chunks SET subject = ?, branch = ?, topic = ?, subtopic = ?, content = ?, keywords = ? "
                "WHERE title = ? AND verification_status != 'verified'",
                (SUBJECT, BRANCH, record["topic"], record["subtopic"], record["content"].strip(),
                 record["keywords"], record["title"]),
            )
            if cur.rowcount:
                updated += 1
            else:
                skipped += 1
            continue

        db.execute(
            """
            INSERT INTO knowledge_chunks
            (subject, branch, topic, subtopic, title, content, keywords,
             source_title, source_url, source_page, verification_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                SUBJECT,
                BRANCH,
                record["topic"],
                record["subtopic"],
                record["title"],
                record["content"].strip(),
                record["keywords"],
                None,
                None,
                None,
                "unverified",
            ),
        )
        added += 1

    db.commit()
    db.close()

    print(f"Added {added} new records, refreshed {updated} drafts, left {skipped} verified records unchanged.")
    print("All new records are 'unverified'. Run verify_digital_wakerly.py to verify the book-checked ones.")


if __name__ == "__main__":
    main()
