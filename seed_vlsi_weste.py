"""
Adds DRAFT knowledge records for VLSI Design.

All records are added as 'unverified'. DEVANTRA only uses 'verified' records,
so nothing changes in the app until you mark a record verified.
Use verify_vlsi_weste.py to verify the records that were checked against
Weste and Harris, CMOS VLSI Design: A Circuits and Systems Perspective (4th edition).

Run once:   python seed_vlsi_weste.py
Safe to run again: existing drafts are refreshed; verified records are never changed.
"""

from knowledge_db import get_connection, initialize_database

SUBJECT = "VLSI Design"
BRANCH = "ECE"

MOS = "MOS Transistors and CMOS Logic"
THEORY = "MOS Transistor Theory"
TECH = "CMOS Technology and Scaling"
DELAYPOWER = "Delay and Power"
CIRCUITS = "Circuit Design"
MEMORY = "Memory and Array Subsystems"
TEST = "Testing and Design Methodology"

RECORDS = [

    # ------------------------------------------------------------------
    # MOS TRANSISTORS AND CMOS LOGIC
    # ------------------------------------------------------------------
    {
        "topic": MOS,
        "subtopic": "MOS Transistor Operation",
        "title": "nMOS and pMOS Transistor Operation and Regions of Operation",
        "keywords": "MOS transistor, MOSFET, nMOS, pMOS, transistor operation, regions of operation, cutoff, linear region, saturation region, threshold voltage, gate source drain body, channel, inversion",
        "content": """
A MOS transistor is a sandwich of a conducting gate, a thin insulating oxide (SiO2) and silicon. It has four terminals: gate, source, drain and body (substrate).

nMOS transistor:
1. The body is grounded, so the source and drain junctions (n-type regions in p-type silicon) are reverse-biased and no current flows when the gate is low. The transistor is OFF.
2. When the gate voltage is raised enough, the electric field attracts electrons to the Si-SiO2 interface. A thin region under the gate, the channel, is inverted to behave like n-type silicon, and a conducting path forms from source to drain. The transistor is ON.

pMOS transistor: the situation is reversed. The body is held at a positive voltage; the transistor is OFF when the gate is at a positive voltage, and it turns ON when the gate voltage is lowered by a threshold Vt, so that holes form a p-type channel. The threshold voltage Vtp of a pMOS transistor is negative.

Three modes of operation (nMOS):
- Cutoff: Vgs < Vt, the transistor is OFF.
- Linear (resistive) region: Vgs > Vt and Vds small; the transistor acts like a resistor and the current is proportional to Vds.
- Saturation: Vgs > Vt and Vds large; the transistor acts like a current source and the current becomes independent of Vds.

Summary: an nMOS transistor is a switch that is ON when its gate is 1; a pMOS transistor is a switch that is ON when its gate is 0.
""",
    },
    {
        "topic": MOS,
        "subtopic": "CMOS Inverter",
        "title": "CMOS Inverter Operation",
        "keywords": "CMOS inverter, inverter, NOT gate, pull-up, pull-down, complementary, static CMOS, VDD, GND",
        "content": """
A CMOS inverter (NOT gate) uses one nMOS and one pMOS transistor whose gates are connected together as the input A and whose drains are connected together as the output Y. The pMOS source connects to VDD and the nMOS source connects to GND.

1. Input A = 0: the nMOS is OFF and the pMOS is ON, so the output Y is pulled up to 1 (it is connected to VDD but not to GND).
2. Input A = 1: the nMOS is ON and the pMOS is OFF, so the output Y is pulled down to 0.

Truth table: A = 0 gives Y = 1; A = 1 gives Y = 0.

In steady state one transistor is always OFF, so there is no direct path from VDD to GND and almost no static current flows. This is why static CMOS gates have no contention current and very low static power, compared with nMOS logic.
""",
    },
    {
        "topic": MOS,
        "subtopic": "NAND, NOR and Compound Gates",
        "title": "CMOS NAND, NOR and Compound Gates (Pull-Up and Pull-Down Networks)",
        "keywords": "CMOS NAND, CMOS NOR, NAND gate, NOR gate, compound gate, AOI, OAI, pull-up network, pull-down network, series, parallel, static CMOS gate, fully restored",
        "content": """
A static CMOS gate has a pull-down network of nMOS transistors between the output and GND, and a complementary pull-up network of pMOS transistors between the output and VDD.

Rules for the networks:
- Transistors in series conduct (are ON) only if all of them are ON.
- Transistors in parallel conduct if any one of them is ON.
- The pull-up network is the dual (complement) of the pull-down network: where the nMOS are in series, the pMOS are in parallel, and the reverse.

2-input NAND gate: two nMOS in series between Y and GND, and two pMOS in parallel between Y and VDD. If either input is 0, at least one nMOS is OFF (breaking the path to GND) and at least one pMOS is ON (connecting Y to VDD), so Y = 1. Only when both inputs are 1 are both nMOS ON, and Y = 0.

2-input NOR gate: two nMOS in parallel (output pulled low when either input is high) and two pMOS in series (output pulled high only when both inputs are low).

Example: a 3-input NOR has three parallel nMOS and three series pMOS.

Compound gate: a more complex function in one stage, made from combinations of series and parallel switches, for example the AND-OR-INVERT gate AOI22 (Y = NOT(A.B + C.D)).

Because the nMOS only pass 0s and the pMOS only pass 1s, the output is always strongly driven, and the gate is called fully restored. The output is never crowbarred (both networks ON) or left floating (both OFF).
""",
    },
    {
        "topic": MOS,
        "subtopic": "Pass Transistors and Tristates",
        "title": "Pass Transistors, Transmission Gates and Tristate Buffers",
        "keywords": "pass transistor, transmission gate, tristate, tri-state, tristate buffer, strong 0, weak 1, degraded, high impedance, floating, double rail",
        "content": """
Signal strength measures how closely a signal approximates an ideal voltage source. The supply rails (VDD and GND) give the strongest 1s and 0s.

Pass transistor:
1. An nMOS transistor passes a strong 0 (it is almost a perfect switch for a 0) but passes a degraded or weak 1, whose level is somewhat less than VDD.
2. A pMOS transistor is the opposite: it passes a strong 1 but a weak 0.

Transmission gate: an nMOS and a pMOS transistor connected in parallel, with complementary gate signals. Together they pass both 0 and 1 well, so a transmission gate gives full-swing levels. The price is that both the control signal and its complement are needed (double rail logic).

Tristate buffer: it has an input A, an output Y and an enable EN.
- EN = 1: Y = A, like an ordinary buffer.
- EN = 0: Y is left floating (high impedance, shown as Z).
A transmission gate has the same truth table as a tristate buffer. Tristates are used to put several drivers on one shared bus or in multiplexers.
""",
    },

    # ------------------------------------------------------------------
    # MOS TRANSISTOR THEORY
    # ------------------------------------------------------------------
    {
        "topic": THEORY,
        "subtopic": "I-V Characteristics",
        "title": "Long-Channel MOS I-V Characteristics",
        "keywords": "I-V characteristics, IV characteristics, drain current, Ids, long channel, square law, linear region, saturation, beta, mobility, gate oxide capacitance, Cox, Vdsat, Ion, Ioff",
        "content": """
The long-channel (ideal) model gives the drain-source current Ids of an nMOS transistor in three regions. Let Vgt = Vgs - Vt.

1. Cutoff (Vgs < Vt): Ids = 0.
2. Linear (Vgs > Vt and Vds < Vdsat): Ids = beta (Vgt - Vds/2) Vds. For small Vds the current rises almost linearly with Vds, like a resistor.
3. Saturation (Vgs > Vt and Vds > Vdsat): Ids = (beta/2) Vgt^2, independent of Vds. This is called square-law behaviour.

Here Vdsat = Vgt = Vgs - Vt, and beta = mu . Cox . (W/L), where:
- mu is the carrier mobility (for electrons in an nMOS transistor, typically 500 to 700 cm^2/V.s at low fields, but much lower at the high fields in modern transistors),
- Cox is the gate oxide capacitance per unit area (Cox = eox / tox),
- W/L is the width-to-length ratio of the transistor.

A wider (larger W) or shorter (smaller L) transistor gives more current.

Two figures of merit:
- Ion (also called Idsat): the ON current with Vgs = Vds = VDD.
- Ioff: the OFF current with Vgs = 0 and Vds = VDD. The long-channel model says Ioff = 0, but real transistors have leakage.
""",
    },
    {
        "topic": THEORY,
        "subtopic": "Nonideal Effects",
        "title": "Nonideal MOS Effects: Body Effect, DIBL, Short-Channel Effect and Leakage",
        "keywords": "nonideal effects, body effect, DIBL, drain induced barrier lowering, short channel effect, channel length modulation, velocity saturation, mobility degradation, subthreshold leakage, gate leakage, junction leakage, threshold voltage",
        "content": """
Real transistors deviate from the ideal long-channel model.

Threshold voltage variations: the threshold voltage Vt is mainly set by oxide thickness and channel doping, but other things change it:
- Body effect: increasing the potential between source and body raises the threshold.
- Drain-induced barrier lowering (DIBL): increasing the drain voltage lowers the threshold.
- Short-channel effect: shorter channels have a lower threshold, so increasing the channel length raises it.

Other nonideal effects:
- Channel length modulation: a higher drain voltage enlarges the depletion region around the drain and effectively shortens the channel, so the saturation current is not perfectly independent of Vds.
- Mobility degradation: at the high fields in modern transistors the carrier mobility is much lower than its low-field value.
- Velocity saturation: carriers cannot go faster than a limit, so the current rises less than the square law predicts.

Leakage: several mechanisms cause current to flow even when a transistor is OFF, including subthreshold conduction, gate leakage through the thin oxide, and junction leakage. In nanometer processes with low threshold voltages and thin gate oxides, leakage becomes a large part of total power.
""",
    },
    {
        "topic": THEORY,
        "subtopic": "Inverter DC Transfer Characteristics",
        "title": "CMOS Inverter DC Transfer Characteristics and Beta Ratio",
        "keywords": "DC transfer characteristics, transfer curve, inverter threshold, switching threshold, Vinv, beta ratio, skewed inverter, HI-skew, LO-skew, VTC, voltage transfer characteristic",
        "content": """
The DC transfer characteristic of an inverter is the plot of the output voltage Vout against the input voltage Vin. To find it, we require that the nMOS and pMOS currents are equal: Idsn = |Idsp|.

1. Operating regions: as Vin rises from 0 to VDD, the nMOS and pMOS go through different regions (cutoff, linear, saturation). For a pMOS transistor Vtp is negative, and Vgsp = Vin - VDD, Vdsp = Vout - VDD. For simplicity we assume Vtp = -Vtn.
2. For equal beta (Bp = Bn), the inverter switching threshold Vinv is VDD/2. This maximizes the noise margins and lets a capacitive load charge and discharge in equal times. Because holes are less mobile than electrons, the pMOS transistor is usually made about 2 to 3 times as wide as the nMOS to get equal beta.
3. Beta ratio r = Bp/Bn. Inverters with different beta ratios are called skewed inverters:
- r > 1: HI-skewed inverter. The pMOS is stronger, so the switching threshold is higher than VDD/2.
- r < 1: LO-skewed inverter. The pMOS is weaker, so the switching threshold is lower.
- r = 1: normal (unskewed) inverter.
4. The transition region is sharp for a high-gain inverter; a steep curve gives a good noise margin.
""",
    },
    {
        "topic": THEORY,
        "subtopic": "Noise Margin",
        "title": "Noise Margins (NML and NMH) of a CMOS Gate",
        "keywords": "noise margin, noise margins, NML, NMH, low noise margin, high noise margin, VIL, VIH, VOL, VOH, noise immunity, logic levels, noise feedthrough",
        "content": """
Noise margin tells how much noise voltage can be present on a gate input without corrupting the output. It is specified by two parameters:

- LOW noise margin: NML = VIL - VOL, the difference between the maximum LOW input voltage recognized by the receiving gate (VIL) and the maximum LOW output voltage produced by the driving gate (VOL).
- HIGH noise margin: NMH = VOH - VIH, the difference between the minimum HIGH output voltage produced by the driving gate (VOH) and the minimum HIGH input voltage recognized by the receiving gate (VIH).

The book's example inverter has NML = 0.46 VDD and NMH = 0.13 VDD, so the two margins are not always equal.

If either NML or NMH is too small, the gate may be disturbed by noise that occurs on its inputs. The output is slightly degraded when the input is at its worst legal value; this is called noise feedthrough or propagated noise.

A symmetric inverter (equal beta, switching threshold VDD/2) gives balanced noise margins.
""",
    },

    # ------------------------------------------------------------------
    # CMOS TECHNOLOGY AND SCALING
    # ------------------------------------------------------------------
    {
        "topic": TECH,
        "subtopic": "Fabrication",
        "title": "CMOS Fabrication Process: n-well, Photolithography and Layers",
        "keywords": "CMOS fabrication, fabrication, n-well, p-substrate, photolithography, oxidation, ion implantation, diffusion, polysilicon, gate oxide, wafer, mask, masks, layout, substrate",
        "content": """
Transistors are fabricated on thin silicon wafers that act as the mechanical support and as the electrical common point called the substrate.

1. A chip is built layer by layer through a series of steps in which each layer is defined by photolithography (patterning with masks and photoresist).
2. A whole wafer full of chips is processed in each step, so the cost of a chip is proportional to its area, not to the number of transistors. As transistors shrink, each one becomes cheaper, faster and uses less energy.
3. Simple n-well process:
- Start with a bare p-type silicon wafer (p-substrate).
- Form an n-well, in which the pMOS transistors will be built, by adding enough Group V dopants into the substrate to change it from p-type to n-type in the well region. The regions that must not receive dopants are protected by a patterned oxide layer.
- Dopants can be added by diffusion (the wafer is heated in a furnace with a dopant gas; the well is wider than the hole in the oxide because of lateral diffusion) or by ion implantation (dopant ions are accelerated by an electric field into the substrate).
- A thin gate oxide is grown and polysilicon is deposited and patterned to form the gates.
- n+ and p+ regions are then implanted for the sources and drains, followed by contacts and metal wires.

4. The designer sees the layout as the top view of the masks; the cross-section shows the vertical structure of the layers.
""",
    },
    {
        "topic": TECH,
        "subtopic": "Design Rules",
        "title": "Lambda-Based Layout Design Rules",
        "keywords": "lambda, lambda rules, design rules, layout rules, scalable rules, MOSIS, SCMOS, minimum feature size, feature size, layout, stick diagram, scalable CMOS",
        "content": """
Layout (design) rules are a prescription for preparing the photomasks used in fabrication. They are defined in terms of feature widths, separations and overlaps. Their main aim is to build reliably functional circuits in as small an area as possible; the rules are always a compromise between performance and yield (the more conservative the rules, the more likely the circuit will work, but the larger the chip).

Lambda-based (scalable) rules:
1. Mead and Conway popularized scalable design rules based on a single parameter, lambda, that characterizes the resolution of the process.
2. Lambda is generally half of the minimum drawn transistor channel length. The channel length is set by the minimum width of a polysilicon wire.
3. Example: a 180 nm process has a minimum polysilicon width (transistor length) of 0.18 um, and uses lambda = 0.09 um.
4. Lambda-based rules round every dimension up to an integer multiple of lambda, so they are necessarily conservative and give up some density. Their big advantage is that scaling a layout to a new process is trivial: just give a new value of lambda.
5. MOSIS scalable CMOS rules (SCMOS, SUBM and DEEP) are simple, freely available and widely used for class projects; they become progressively more conservative to support smaller feature sizes.

In contrast, industrial (micron) rules give higher density but are not simply scalable.
""",
    },
    {
        "topic": TECH,
        "subtopic": "Moore's Law and Scaling",
        "title": "Moore's Law and Device Scaling (Constant-Field, Constant-Voltage, Lateral)",
        "keywords": "Moore's law, Moores law, scaling, device scaling, Dennard scaling, constant field scaling, constant voltage scaling, lateral scaling, gate shrink, technology scaling, feature size, power wall",
        "content": """
Moore's Law: Gordon Moore observed that the number of transistors that can be most economically manufactured on a chip grows exponentially. He first found the count doubling every 18 months; for Intel microprocessors since the 4004 it has doubled about every 26 months. The law is a self-fulfilling prophecy driven by scaling down the transistors.

Dennard's Scaling Law: as transistors shrink, they become faster, consume less power and are cheaper to manufacture. Clock frequencies hit the power wall around 2004 and have levelled off near 3 GHz.

Types of scaling by a factor S (lengths scaled by 1/S):
1. Constant-field (full or Dennard) scaling: all dimensions (length, width, oxide thickness), the device voltages, and the doping concentrations are scaled, so the electric fields stay the same.
2. Constant-voltage scaling: the devices shrink but the supply voltage is not reduced.
3. Lateral scaling: only the gate length is scaled. This is commonly called a gate shrink and can be applied easily to an existing mask set.

Effects of constant-field scaling (per gate): gate delay falls by 1/S, clock frequency rises by S, switching energy falls by 1/S^3 and power per gate falls by 1/S^2. The industry normally scales each process generation by about 0.7 in length (a 30% shrink), which halves the area (cost) of a transistor.
""",
    },

    # ------------------------------------------------------------------
    # DELAY AND POWER
    # ------------------------------------------------------------------
    {
        "topic": DELAYPOWER,
        "subtopic": "Logical Effort",
        "title": "Logical Effort, Electrical Effort and Parasitic Delay of a Gate",
        "keywords": "logical effort, electrical effort, parasitic delay, gate delay, linear delay model, stage effort, fanout, FO4, fanout of 4, fan-out of 4, delay model, d = gh + p",
        "content": """
The linear delay model expresses the normalized delay of a logic gate as d = f + p, where f is the stage effort and p is the parasitic delay. The stage effort is f = g h.

1. Logical effort g: the ratio of the input capacitance of the gate to the input capacitance of an inverter that can deliver the same output current. It shows how much worse a gate is than an inverter at producing output current. By definition an inverter has g = 1. More complex gates have higher g; it increases with the number of inputs.
- NAND gates are better than NOR gates (g of NAND2 = 4/3, NAND3 = 5/3; g of NOR2 = 5/3), because NAND has series nMOS, while NOR has the slower series pMOS transistors.
- XOR gates are costly, and ganged tristate multiplexers have g = 2 independent of the number of inputs.

2. Electrical effort h (fanout): h = Cout / Cin, the ratio of the external load capacitance to the input capacitance of the gate.

3. Parasitic delay p: delay due to the diffusion capacitance of the gate itself. For an inverter p = pinv, usually about 1. A NAND or NOR with n inputs has p = n (times pinv), and a tristate or multiplexer has p = 2n. To first order it is independent of the gate size.

Example: a fanout-of-4 (FO4) inverter has g = 1, h = 4 and p = 1, so d = 1 x 4 + 1 = 5 units of tau. With tau = 3 ps (65 nm process) the FO4 delay is 15 ps.
""",
    },
    {
        "topic": DELAYPOWER,
        "subtopic": "Path Effort",
        "title": "Logical Effort of Paths and Optimal Number of Stages",
        "keywords": "path effort, logical effort of paths, branching effort, optimal number of stages, best stage effort, minimum delay, path delay, F = GBH, buffer chain, sizing gates",
        "content": """
For a path of N stages, the path effort F is the product of the stage efforts.

1. Path logical effort G = product of the logical efforts g of the stages. Path electrical effort H = Cout(path) / Cin(path).
2. Branching: when the path branches, a branching effort b = (total capacitance seen by a stage) / (capacitance on the path itself) is needed. The path branching effort is B, the product of the b values. Then the path effort is F = G B H. (Example: a path with G = 1 and H = 18 but a two-way branch has F = 2 x GH = 36.)
3. The path delay is minimized when every stage bears the same effort, so each stage has the effort f = F^(1/N).
4. Minimum delay of an N-stage path: D = N F^(1/N) + P, where P is the sum of the parasitic delays. This is a key result: the minimum delay can be estimated from only the number of stages, the path effort and the parasitic delays, without choosing transistor sizes.
5. Best stage effort: ignoring parasitics, the best stage effort is e = 2.718. With parasitic delays (pinv = 1) it is about 3.59. The best number of stages follows from this. The delay curve is flat near the optimum: the delay is within 15% of the best if the number of stages is within 2/3 to 3/2 of the ideal.
6. Sizing: once the stage efforts are known, gate sizes are chosen backward from the output load. Making a gate bigger (except the first) only makes the path slower, because it loads the previous stage.
""",
    },
    {
        "topic": DELAYPOWER,
        "subtopic": "Dynamic Power",
        "title": "Dynamic (Switching) Power Dissipation in CMOS",
        "keywords": "dynamic power, switching power, power dissipation, activity factor, alpha C V squared f, CV2f, active power, standby power, sleep power, clock power, low power",
        "content": """
Dynamic power consists mostly of the switching power, which is the power used to charge and discharge node capacitances:

P_switching = alpha . C . VDD^2 . f

where:
- alpha is the activity factor, the probability that the node switches (makes a 0 to 1 transition) in a cycle,
- C is the effective capacitance, the sum of the gate, diffusion and wire capacitances on the node,
- VDD is the supply voltage,
- f is the clock frequency.

Because power depends on VDD squared, lowering the supply voltage is the most powerful way to reduce power. Lowering the activity factor (for example by stopping clocks, or activating only the memory bank needed), the capacitance or the frequency also reduces it.

Power modes:
- Active power: consumed while the chip is doing useful work; it is usually dominated by switching power.
- Standby power: consumed while the chip is idle. If clocks are stopped, standby power is set by leakage.
- Sleep power: the supplies to unneeded circuits are turned off to remove leakage. Sleep saves a lot, but the chip needs time and energy to wake up, so sleeping only pays if the chip idles for long enough.

In a typical microprocessor, roughly one third of the power is spent on the clock, one third on memories and one third on logic and wires.
""",
    },
    {
        "topic": DELAYPOWER,
        "subtopic": "Static Power",
        "title": "Static Power and Leakage Current in CMOS",
        "keywords": "static power, leakage power, leakage current, subthreshold leakage, gate leakage, junction leakage, BTBT, GIDL, stack effect, standby power, contention current, power gating",
        "content": """
Static power is consumed even when the chip is not switching.

1. Static CMOS gates have no contention current, since only one network conducts at a time. This is why CMOS replaced nMOS processes, in which the contention current limited the number of transistors on a chip.
2. Before the 90 nm node, leakage was a concern mainly in sleep mode because it was negligible compared with dynamic power. In nanometer processes with low threshold voltages and thin gate oxides, leakage can account for as much as a third of total active power.
3. Main leakage mechanisms: subthreshold leakage (current through an OFF transistor), gate leakage (tunnelling through the thin gate oxide) and junction leakage, including band-to-band tunnelling (BTBT) and gate-induced drain leakage (GIDL).
4. Stack effect: when two or more series transistors are OFF, the leakage is much lower. For typical values the stack effect reduces subthreshold leakage by a factor of about 10, and stacks of three or more OFF transistors leak even less.
5. Subthreshold leakage cannot be reduced without considering the other forms. For example, raising the halo doping or applying a reverse body bias to raise Vt increases BTBT, and applying a negative gate voltage to turn the transistor off harder increases GIDL.

Methods to cut leakage: use higher Vt devices off the critical path, power gating (sleep mode), and stacking.
""",
    },

    # ------------------------------------------------------------------
    # CIRCUIT DESIGN
    # ------------------------------------------------------------------
    {
        "topic": CIRCUITS,
        "subtopic": "Circuit Families",
        "title": "Pseudo-nMOS and Dynamic (Domino) Logic",
        "keywords": "pseudo-nMOS, pseudo nMOS, ratioed logic, dynamic logic, dynamic circuit, domino logic, domino, precharge, evaluate, evaluation, footed, unfooted, monotonicity, circuit families",
        "content": """
Static CMOS is the most common circuit family. Alternatives reduce the input capacitance or increase speed.

Pseudo-nMOS (ratioed circuit):
1. The pMOS pull-up network is replaced by a single always-ON pMOS (a weak load), which reduces the input capacitance.
2. Drawbacks: slow rising transitions, contention on falling transitions, static power dissipation and a nonzero VOL.

Dynamic circuits avoid these drawbacks by replacing the always-ON pMOS with a clocked pull-up transistor. Operation has two modes:
- Precharge (clock low): the output is pulled HIGH.
- Evaluate (clock high): the pull-down network may discharge the output to LOW, depending on the inputs.
If an input can be HIGH during precharge, contention occurs, so an extra clocked evaluation transistor (a foot) is added at the bottom of the nMOS stack (a footed gate; without it the gate is unfooted).

Domino logic: a dynamic gate followed by a static inverter (usually a HI-skew inverter), so that the output of one gate can drive the next. Domino gates are inherently noninverting.

Monotonicity requirement: while a dynamic gate is evaluating, its inputs must be monotonically rising; an input must not start HIGH and fall LOW. Dynamic circuits are fast but need careful clocking, consume significant dynamic power and are sensitive to noise during evaluation.
""",
    },
    {
        "topic": CIRCUITS,
        "subtopic": "Latches and Flip-Flops",
        "title": "Latches, Flip-Flops and Two-Phase Sequencing in CMOS",
        "keywords": "latch, flip-flop, flip flop, back to back latches, master slave, transparent, opaque, two phase, clock skew, hold time, setup time, sequencing, sequential circuit design, pulsed latch, time borrowing",
        "content": """
Sequencing elements hold state and divide the logic into clock cycles.

1. A latch is transparent when its clock is active (it passes D to Q) and opaque when its clock is inactive (it holds its value).
2. A flip-flop can be viewed as a pair of back-to-back latches using the clock and its complement (master-slave). It samples its input at the rising clock edge, so a token advances from one cycle to the next only on the clock edge, and a token that arrives early waits at the flip-flop until the next cycle.
3. If the two latches of a flip-flop are separated, the combinational logic of a full cycle can be divided into two phases (half-cycles), clocked by phi1 and phi2. At any time at least one of the clocks is low and the corresponding latch is opaque, which prevents a signal from racing around. The two clocks may be the clock and its complement, or nonoverlapping (t_nonoverlap > 0), which avoids hold-time problems.
4. Clock skew (the difference in clock arrival times at different flip-flops) increases the minimum cycle time and can cause hold-time failures. Example from the book: with tcd = 45 ps, thold = -10 ps and tccq = 75 ps, the maximum skew before hold-time failure is tcd - thold + tccq = 130 ps.
5. Pulsed latches can tolerate skew in proportion to their pulse width, and latch-based design allows time borrowing between phases.
""",
    },
    {
        "topic": CIRCUITS,
        "subtopic": "Synchronizers",
        "title": "Synchronizers and Metastability in CMOS Circuits",
        "keywords": "synchronizer, synchronizers, metastability, metastable, aperture, asynchronous input, clock domain crossing, mean time between failures, MTBF, resolution time",
        "content": """
A synchronizer is a circuit that takes an asynchronous input (not tied to the system clock) and produces an output that is synchronized to the clock.

1. If the input changes during the synchronizer's aperture (the time window around the sampling clock edge), the synchronizer has a nonzero probability of producing a metastable output.
2. When a latch or flip-flop samples an input that changes near the clock edge, the latch can enter a metastable state, where its output is between valid 0 and valid 1. It can stay in that state for an amount of time that is unbounded, although the probability of remaining metastable falls off exponentially with time.
3. A simple synchronizer samples the signal, waits until the probability of metastability is acceptably low, and then samples again (for example two flip-flops in series). Waiting longer gives a longer mean time between failures.
4. If a flip-flop output is used while it is still metastable, the system fails. The design goal is to make failures extremely unlikely, since metastability cannot be eliminated.
5. A flip-flop whose D input changes inside the aperture may become metastable, and the propagation delay through it can then increase by an unbounded amount.
""",
    },
    {
        "topic": CIRCUITS,
        "subtopic": "Adders",
        "title": "CMOS Adders: Full Adder, Ripple-Carry, Carry-Lookahead, Carry-Skip and Carry-Select",
        "keywords": "adder, adders, full adder, half adder, ripple carry adder, carry ripple adder, carry lookahead adder, carry skip adder, carry select adder, majority gate, carry propagate, datapath, addition",
        "content": """
Addition is the most important operation in datapath subsystems.

Half adder and full adder:
1. A half adder adds two bits A and B: S = A xor B, Cout = A.B.
2. A full adder adds A, B and a carry-in C: S = A xor B xor C, and Cout = A.B + A.C + B.C. Cout is called the majority function (MAJ), because it is 1 if at least two of the three inputs are 1. This carry gate is also called a majority gate.
3. Full adders are the most used, so large adders are built from them.

Carry-ripple (ripple-carry) adder:
- An N-bit adder made by cascading N full adders: the carry-out Ci of bit i is the carry-in of bit i + 1.
- The delay is set by the time for the carry to ripple through the N stages, so it grows linearly with N. It is small but slow for wide words.

Faster adders reduce the carry delay:
- Carry-lookahead adder: computes carries with generate and propagate signals using lookahead logic; long adders use several levels of lookahead for even more speed.
- Carry-skip adder: groups bits into blocks, and a block whose propagate signals are all true lets the carry skip over the block.
- Carry-select adder: computes the sum of a block for both possible carry-in values and selects the correct one with a multiplexer when the carry arrives.

The critical path of an adder is the path of the carry from the least significant bit to the most significant bit.
""",
    },

    # ------------------------------------------------------------------
    # MEMORY AND ARRAYS
    # ------------------------------------------------------------------
    {
        "topic": MEMORY,
        "subtopic": "SRAM",
        "title": "SRAM: 6-Transistor Cell and Array Structure",
        "keywords": "SRAM, static RAM, 6T cell, six transistor cell, SRAM cell, bitline, wordline, memory array, memory cell, cache, register file, row decoder, column circuitry",
        "content": """
Static RAM (SRAM) is used for caches, register files, tables and scratchpad buffers.

1. An SRAM consists of an array of memory cells along with the row and column circuitry (row decoder, wordlines, bitlines, sense amplifiers and write drivers).
2. An SRAM cell must be able to be read and written, and must hold its data as long as power is applied. An ordinary flip-flop could do this, but it is large.
3. The standard 6-transistor (6T) SRAM cell is two cross-coupled inverters (four transistors) holding the data as a feedback loop, plus two nMOS access transistors that connect the cell to the bitlines when the wordline is asserted.
4. The 6T cell can be about an order of magnitude smaller than a flip-flop, but it achieves this compactness at the expense of more complex peripheral circuitry for reading and writing.
5. Static means the data is kept in the feedback loop and does not need refreshing, in contrast to DRAM.
6. Multiported register files need more access transistors per cell, so area and power grow with the number of ports.
""",
    },
    {
        "topic": MEMORY,
        "subtopic": "DRAM",
        "title": "DRAM Cell and Comparison with SRAM",
        "keywords": "DRAM, dynamic RAM, one transistor cell, 1T cell, refresh, capacitor, memory cell, SRAM versus DRAM, volatile memory, density",
        "content": """
Dynamic RAM (DRAM) stores its contents as charge on a capacitor rather than in a feedback loop.

1. The basic DRAM cell is substantially smaller than an SRAM cell (one transistor and one capacitor), so DRAM has a factor of 10 to 20 greater density (bits per cm^2) than high-performance SRAM built in a standard logic process.
2. The charge leaks away, so each cell must be periodically read and refreshed to keep its contents.
3. DRAMs have much higher latency than SRAM, and commercial DRAMs are built in specialized processes optimized for dense capacitor structures.

Comparison:
- SRAM: faster, no refresh, larger cell, made in a standard logic process, used for caches and registers.
- DRAM: denser and cheaper per bit, needs refresh, slower, specialized process, used for main memory.
""",
    },
    {
        "topic": MEMORY,
        "subtopic": "ROM and PLA",
        "title": "ROM and Programmable Logic Array (PLA)",
        "keywords": "ROM, read only memory, nonvolatile, NOR array, PLA, programmable logic array, sum of products, AND plane, OR plane, two-level logic, array logic",
        "content": """
Read-Only Memory (ROM):
1. A ROM cell can be built with only one transistor per bit of storage.
2. A ROM is nonvolatile: its state is retained indefinitely, even without power.
3. A ROM array is commonly implemented as a single-ended NOR array. Commercial ROMs are normally dynamic, although pseudo-nMOS is simple and enough for small structures.

Programmable Logic Array (PLA):
1. A PLA provides a regular structure for implementing combinational logic specified in sum-of-products (canonical) form: an AND plane forms the product terms and an OR plane combines them.
2. If the outputs are fed back to the inputs through registers, PLAs can also form finite state machines.
3. PLAs were most popular in the early days of VLSI, when two-level logic minimization was well understood but multilevel logic optimizers were immature. They are dense and fast ways to implement simple functions.
""",
    },

    # ------------------------------------------------------------------
    # TESTING AND DESIGN METHODOLOGY
    # ------------------------------------------------------------------
    {
        "topic": TEST,
        "subtopic": "Fault Models and Scan",
        "title": "Stuck-At Fault Model and Scan Design for Testability",
        "keywords": "stuck-at fault, stuck at fault, stuck-at-0, stuck-at-1, fault model, scan design, scan chain, design for testability, DFT, testability, observability, controllability, manufacturing test",
        "content": """
Manufacturing test uses a fault model, which describes how faults occur and how they affect circuits.

Stuck-At model:
1. The most popular fault model. A faulty gate input is modeled as stuck at zero (stuck-at-0, S-A-0) or stuck at one (stuck-at-1, S-A-1).
2. The model dates from board-level designs, where it was found adequate. These faults most often come from gate oxide shorts (an nMOS gate shorted to GND or a pMOS gate shorted to VDD) or from metal-to-metal shorts.
3. The short-circuit/open-circuit model can fit reality more closely but is harder to use in logic simulation tools.

Design for testability (DFT) is a structured approach to testing, needed because of the process densities and chip complexities.

Scan design:
1. Scan provides observability and controllability at each register.
2. In normal mode the registers behave as usual. In scan mode they are connected into a giant shift register, called a scan chain, that spans the whole chip.
3. By applying N clock pulses in scan mode, all N bits of state can be shifted out and new N bits shifted in, giving easy observability and controllability of every register.
4. This reduces a sequential circuit test problem to a combinational one, at the cost of extra area and a multiplexer in each scan flip-flop.
""",
    },
    {
        "topic": TEST,
        "subtopic": "Structured Design",
        "title": "Structured Design Strategies: Hierarchy, Regularity, Modularity and Locality",
        "keywords": "structured design, design strategy, hierarchy, regularity, modularity, locality, divide and conquer, design methodology, design complexity, VLSI design methodology",
        "content": """
Structured design strategies are used to manage the complexity of large VLSI systems. The four main principles are:

1. Hierarchy ("divide and conquer"): divide a system into modules, then repeat the process on each module until the submodules are simple enough to understand. The division may stop at a level where a prebuilt component is available. This parallels the way large software programs are split into subroutines.

2. Regularity: hierarchy alone does not solve the complexity problem, because the design may still contain many different submodules. With regularity, the designer divides the hierarchy into a set of similar building blocks, at all levels of the design. At circuit level uniformly sized transistors can be used, and at gate level a finite library of fixed-height cells.

3. Modularity: modules have well-defined functions and interfaces. If modules are well formed, their interaction with other modules is well characterized.

4. Locality: by defining well-characterized interfaces, the internals of a module are unimportant to other modules. This is a form of information hiding that reduces the apparent complexity of the module, in the same way that software reduces global variables.

Together these principles make designs easier to build, check, reuse and scale.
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
    print("All new records are 'unverified'. Run verify_vlsi_weste.py to verify the book-checked ones.")


if __name__ == "__main__":
    main()
