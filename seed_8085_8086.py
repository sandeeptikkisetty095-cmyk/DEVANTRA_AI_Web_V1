"""
Adds DRAFT knowledge records for microprocessor fundamentals, the 8085 and the 8086.

All records are added as 'unverified'. DEVANTRA only uses 'verified' records,
so nothing changes in the app until you check each record against your book
and mark it verified with verify_records.py.

Run once:   python seed_8085_8086.py
Safe to run again: existing drafts are refreshed; verified records are never changed.
"""

from knowledge_db import get_connection, initialize_database

SUBJECT = "Microprocessors"
BRANCH = "ECE"

FUND = "Microprocessor Fundamentals"
P85 = "8085 Microprocessor"
P86 = "8086 Microprocessor"
CMP = "Microprocessor Comparisons"

RECORDS = [

    # ------------------------------------------------------------------
    # GENERAL FUNDAMENTALS
    # ------------------------------------------------------------------
    {
        "topic": FUND,
        "subtopic": "Definition and Functional Blocks",
        "title": "Microprocessor Definition and Functional Blocks",
        "keywords": "microprocessor, definition, CPU, central processing unit, functional block, functional blocks, block diagram, ALU, arithmetic logic unit, control unit, registers, register array, bus interface, fetch, decode, execute",
        "content": """
A microprocessor is a programmable integrated circuit that acts as the central processing unit (CPU) of a computer. It fetches instructions from memory, decodes them, performs arithmetic, logical and control operations, and coordinates memory and input/output devices.

Main functional blocks:
1. Arithmetic and Logic Unit (ALU): performs arithmetic operations (addition, subtraction) and logical operations (AND, OR, XOR, NOT, compare).
2. Control Unit (CU): fetches and decodes instructions and generates the timing and control signals that coordinate the CPU, memory and I/O devices.
3. Register array: small, fast storage locations inside the CPU that hold data, addresses and status. Examples: accumulator, general-purpose registers, program counter, stack pointer, flag register.
4. Bus interface: connects the CPU to the address bus, data bus and control bus.

A microprocessor contains only the CPU. External memory (RAM and ROM) and I/O devices are needed to build a complete microcomputer system.
""",
    },
    {
        "topic": FUND,
        "subtopic": "Address Bus, Data Bus and Control Bus",
        "title": "Address Bus, Data Bus and Control Bus",
        "keywords": "bus, buses, address bus, data bus, control bus, system bus, system buses, unidirectional, bidirectional, address lines, data lines, memory capacity, microprocessor",
        "content": """
A bus is a group of parallel lines used to transfer information between the microprocessor, memory and I/O devices.

Address bus: carries the address of a memory location or I/O port from the microprocessor to memory or peripherals. It is unidirectional. A bus with n address lines can address 2^n locations. For example, 16 address lines give 2^16 = 65,536 locations (64 KB, byte-addressable) and 20 address lines give 2^20 = 1,048,576 locations (1 MB).

Data bus: carries data between the microprocessor, memory and I/O devices. It is bidirectional. Its width (8, 16, 32 bits) usually gives the word length of the processor.

Control bus: carries control and timing signals such as read, write, memory/IO select, clock, reset, interrupt request and interrupt acknowledge. Individual lines are inputs or outputs, so the control bus as a whole is bidirectional.

Example, memory read: the CPU places the address on the address bus, activates the read control signal, the memory places the data on the data bus, and the CPU reads it.
""",
    },
    {
        "topic": FUND,
        "subtopic": "Clock Cycle, Machine Cycle and Instruction Cycle",
        "title": "Clock Cycle, Machine Cycle and Instruction Cycle (General)",
        "keywords": "clock cycle, machine cycle, instruction cycle, T-state, T state, tstate, timing, clock period, fetch, decode, execute, difference between clock cycle machine cycle instruction cycle, opcode fetch, microprocessor timing",
        "content": """
Clock cycle (T-state): one period of the processor clock. Clock period T = 1/f. Example: for f = 3 MHz, T = 1/(3 x 10^6) = 0.333 microseconds.

Machine cycle: the time needed to complete one basic bus operation, such as an opcode fetch, memory read, memory write, I/O read or I/O write. A machine cycle is made of several clock cycles (T-states). The number of clock cycles in a machine cycle depends on the processor. In the 8085, an opcode fetch takes 4 T-states (6 for some instructions) and a memory read or write takes 3 T-states. In the original 8051, one machine cycle is 12 oscillator periods.

Instruction cycle: the total time needed to fetch, decode and execute one instruction. It consists of one or more machine cycles.

Relationship: one instruction cycle = one or more machine cycles = a number of clock cycles (T-states).
Instruction execution time = (number of T-states) x (clock period).
Example: an instruction of 7 T-states on a 2 MHz clock takes 7 x 0.5 microseconds = 3.5 microseconds.

The meaning of "machine cycle" differs between processor families, so always check the device being used.
""",
    },
    {
        "topic": FUND,
        "subtopic": "Microprocessor versus Microcontroller",
        "title": "Microprocessor versus Microcontroller",
        "keywords": "microprocessor, microcontroller, difference, differences, versus, compare, comparison, external memory, on-chip memory, embedded system, embedded systems, power consumption, cost, applications, 8085, 8086, 8051, PIC, AVR",
        "content": """
Microprocessor: a CPU on a single chip. It needs external RAM, ROM and I/O chips to form a system. Examples: 8085, 8086, Intel Core processors.

Microcontroller: a single chip that contains a CPU, RAM, ROM/Flash, I/O ports and usually timers and serial interfaces. Examples: 8051, PIC, AVR (ATmega328), ARM Cortex-M based devices.

Main differences:
- Integration: microprocessor has only the CPU; microcontroller has CPU, memory and peripherals on one chip.
- Memory and I/O: external for a microprocessor; built in for a microcontroller.
- Applications: microprocessors are used in computers and general-purpose, high-performance systems; microcontrollers are used in embedded control such as washing machines, appliances, traffic lights and automation.
- System size, cost and power: a microprocessor system is usually larger, costlier and uses more power; a microcontroller system is usually smaller, cheaper and lower power.
- Memory architecture: the 8085 and 8086 use a single memory space for program and data; the 8051 uses separate program and data memory spaces.
""",
    },
    {
        "topic": CMP,
        "subtopic": "8085 versus 8051",
        "title": "8085 Microprocessor versus 8051 Microcontroller",
        "keywords": "8085, 8051, compare, comparison, difference, differences, versus, 8085 and 8051, microprocessor, microcontroller, table, on-chip memory, timers, serial port",
        "content": """
Comparison of the Intel 8085 and the Intel 8051:

- Device type: 8085 is an 8-bit microprocessor; 8051 is an 8-bit microcontroller.
- Data bus: both have 8-bit data handling.
- Address capability: 8085 has a 16-bit address bus (64 KB of memory). The 8051 can address 64 KB of program memory and 64 KB of external data memory using 16-bit addresses.
- On-chip memory: the 8085 has none and needs external RAM and ROM. The original 8051 has 128 bytes of internal RAM and 4 KB of on-chip program ROM (the 8031 has no on-chip ROM).
- Peripherals: the 8085 has only serial I/O pins (SID and SOD) and interrupt inputs. The 8051 has two 16-bit timers/counters, a full-duplex serial port (UART), four 8-bit parallel I/O ports and interrupt logic.
- Interrupts: 8085 has TRAP, RST 7.5, RST 6.5, RST 5.5 and INTR; the 8051 has five interrupt sources.
- Stack: the 8085 stack is in external RAM, SP is 16-bit and the stack grows downward. The 8051 stack is in internal RAM, SP is 8-bit and the stack grows upward.
- Memory architecture: 8085 uses a single memory space (program and data share it); the 8051 uses separate program and data memory spaces.
- Applications: 8085 is used in general-purpose microprocessor systems and training kits; the 8051 is used in embedded control applications.
""",
    },

    # ------------------------------------------------------------------
    # 8085
    # ------------------------------------------------------------------
    {
        "topic": P85,
        "subtopic": "Features and Overview",
        "title": "8085 Microprocessor Features and Overview",
        "keywords": "8085, 8085 microprocessor, features, overview, introduction, 8-bit, 16-bit address, 64 KB, 40 pin, NMOS, interrupts, serial I/O, SID, SOD, clock generator, crystal, instruction set, opcodes",
        "content": """
The Intel 8085 is an 8-bit microprocessor in a 40-pin dual in-line package (DIP). It works from a single +5 V supply. The 8085A is made with NMOS technology. The AH versions (8085AH, 8085AH-2, 8085AH-1) use high-density MOS (HMOS) and use about 20% less power.

Key features:
- 8-bit data bus and 16-bit address bus. It can address 2^16 = 65,536 locations = 64 KB of memory (0000H to FFFFH).
- The lower address lines are multiplexed with the data lines (AD0 to AD7). A8 to A15 are separate address lines.
- On-chip clock generator. An external crystal (or an LC or RC circuit) is connected to X1 and X2. A divide-by-2 counter inside the chip makes the internal operating frequency half of the crystal frequency, so a 6 MHz crystal gives a 3 MHz internal clock (clock period 333 ns). Recommended clock frequency: 8085A and 8085AH 3 MHz, 8085AH-2 5 MHz, 8085AH-1 6 MHz.
- Five hardware interrupts: TRAP, RST 7.5, RST 6.5, RST 5.5 and INTR.
- Serial input and output lines SID and SOD, used with the RIM and SIM instructions.
- DMA support through the HOLD and HLDA signals.
- Memory-mapped I/O and I/O-mapped I/O. With I/O-mapped I/O the port address is 8 bits, giving 256 input and 256 output ports.
- No on-chip RAM or ROM. External memory is required.
""",
    },
    {
        "topic": P85,
        "subtopic": "Registers and Flags",
        "title": "8085 Registers and Flag Register",
        "keywords": "8085, registers, register, accumulator, general purpose registers, B, C, D, E, H, L, register pair, program counter, stack pointer, flag, flags, flag register, sign, zero, auxiliary carry, parity, carry, PSW, program status word, temporary registers, W, Z, instruction register",
        "content": """
Programmer-accessible registers of the 8085:

- Accumulator (A): 8-bit register. It holds one operand and the result of most arithmetic and logical operations.
- General-purpose registers: B, C, D, E, H and L, each 8 bits. They can be used singly or as 16-bit register pairs BC, DE and HL. The HL pair is often used as a memory pointer; the memory location addressed by HL is called M.
- Program Counter (PC): 16-bit register holding the address of the next instruction to be fetched. It increments automatically after each fetch.
- Stack Pointer (SP): 16-bit register holding the address of the top of the stack in memory.
- Flag register: 8-bit register of which five bits are used as flags.

Flags (bit positions): Sign S (D7), Zero Z (D6), Auxiliary Carry AC (D4), Parity P (D2) and Carry CY (D0). Bits D5, D3 and D1 are not used.
- S is set when the result is negative (bit D7 of the result is 1).
- Z is set when the result is zero.
- AC is set when there is a carry from bit 3 to bit 4 (used for BCD arithmetic).
- P is set when the result has an even number of 1 bits.
- CY is set when there is a carry out of bit 7 (or a borrow).

Program Status Word (PSW): the accumulator and the flag register treated together as a 16-bit unit (used by PUSH PSW and POP PSW).

Internal registers not accessible to the programmer: temporary registers W and Z (used internally by instructions such as CALL and XCHG), the instruction register and the instruction decoder.
""",
    },
    {
        "topic": P85,
        "subtopic": "Address/Data Multiplexing and ALE",
        "title": "8085 Address/Data Multiplexing and ALE",
        "keywords": "8085, multiplexed, multiplexing, multiplex, multiplexed address data bus, AD0, AD7, ALE, address latch enable, latch, 74LS373, demultiplexing, demultiplex, lower address lines, pins",
        "content": """
The 8085 needs a 16-bit address bus and an 8-bit data bus. Keeping them separate would need 24 pins. To save pins on the 40-pin package, the lower 8 address lines (A0 to A7) share the same pins as the 8 data lines. These pins are called AD0 to AD7. The higher address lines A8 to A15 are separate and stay valid for the whole machine cycle.

Working: during the first clock period (T1) of a machine cycle, AD0 to AD7 carry the lower-order address byte. During the following clock periods (T2, T3) the same pins carry data.

Role of ALE (Address Latch Enable): ALE is an output signal from the 8085. It goes high during T1 when AD0 to AD7 carry the address, and goes low afterwards. An external latch (for example the 74LS373 octal latch) uses ALE to capture and hold the lower address byte before the pins change to carry data. The latched output, together with A8 to A15, forms the complete 16-bit address. This process is called demultiplexing the address/data bus.
""",
    },
    {
        "topic": P85,
        "subtopic": "Control and Status Signals",
        "title": "8085 Control and Status Signals",
        "keywords": "8085, control signals, status signals, RD, WR, IO/M, S0, S1, READY, HOLD, HLDA, RESET IN, RESET OUT, CLK, X1, X2, INTA, ALE, pins, pin description, memory read, memory write",
        "content": """
Main control and status signals of the 8085:

- RD (active low): read control. Data from memory or an I/O device is placed on the data bus.
- WR (active low): write control. Data on the data bus is written to memory or an I/O device.
- IO/M: distinguishes the type of operation. High means an I/O operation; low means a memory operation.
- S1 and S0: status signals that, together with IO/M, identify the machine cycle.
- ALE: Address Latch Enable (see multiplexing).
- READY: input used to insert wait states for slow memory or peripherals.
- HOLD and HLDA: used for DMA. A DMA controller makes a HOLD request and the 8085 acknowledges with HLDA.
- RESET IN (active low): resets the processor. RESET OUT: indicates that the processor is being reset and can be used to reset other devices.
- CLK (OUT): clock output for other devices. X1 and X2: crystal connections.
- INTA (active low): interrupt acknowledge, used with INTR.
- SID and SOD: serial input and serial output data lines.

Machine cycle status (IO/M, S1, S0): opcode fetch 0,1,1; memory read 0,1,0; memory write 0,0,1; I/O read 1,1,0; I/O write 1,0,1; interrupt acknowledge 1,1,1; halt: high-impedance,0,0.
""",
    },
    {
        "topic": P85,
        "subtopic": "Timing: T-states and Machine Cycles",
        "title": "8085 Timing, T-states and Machine Cycles",
        "keywords": "8085, timing, T-state, T-states, tstate, machine cycle, machine cycles, instruction cycle, opcode fetch, memory read, memory write, clock period, execution time, MVI, MOV, LDA, STA, 3 MHz, calculate time, delay",
        "content": """
In the 8085 the basic timing unit is the clock period (T-state). Clock period T = 1/f, where f is the operating frequency of the processor. For a 3 MHz operating frequency T = 0.333 microseconds.

Machine cycles and their T-states:
- Opcode fetch: 4 T-states for most instructions. The opcode fetch takes 6 T-states for PUSH rp, CALL, RST n and conditional call instructions; for INX rp and DCX rp; for PCHL and SPHL; and for conditional return instructions.
- Memory read: 3 T-states.
- Memory write: 3 T-states.
- I/O read and I/O write: 3 T-states each.

An instruction cycle consists of one or more machine cycles. Examples:
- MOV A,B: 1 machine cycle (opcode fetch), 4 T-states.
- MOV C,M: 2 machine cycles (opcode fetch + memory read), 4 + 3 = 7 T-states.
- MVI M,data: 3 machine cycles (opcode fetch + memory read + memory write), 4 + 3 + 3 = 10 T-states.
- STA address: 4 machine cycles (opcode fetch, two memory reads, memory write), 4 + 3 + 3 + 3 = 13 T-states.
- OUT port and IN port: 3 machine cycles (opcode fetch, memory read, I/O write or I/O read), 4 + 3 + 3 = 10 T-states.

Execution time of an instruction = (number of T-states) x T.
Example: MOV C,M (7 T-states) on a 3 MHz processor takes 7 x 0.333 microseconds = 2.33 microseconds.
""",
    },
    {
        "topic": P85,
        "subtopic": "Interrupts",
        "title": "8085 Interrupts",
        "keywords": "8085, interrupt, interrupts, TRAP, RST 7.5, RST 6.5, RST 5.5, INTR, INTA, vectored, non-vectored, maskable, non-maskable, priority, vector address, EI, DI, SIM, RIM, RST, software interrupt",
        "content": """
The 8085 has five hardware interrupts and eight software interrupts.

Hardware interrupts, in order of priority (highest first):
1. TRAP: non-maskable, edge and level sensitive, highest priority. Vector address 0024H. It is not affected by EI or DI.
2. RST 7.5: maskable, positive-edge triggered. Vector address 003CH.
3. RST 6.5: maskable, level triggered. Vector address 0034H.
4. RST 5.5: maskable, level triggered. Vector address 002CH.
5. INTR: maskable, level triggered, lowest priority, non-vectored. After the 8085 sends INTA, the external device places an instruction (for example RST n or CALL) on the data bus.

TRAP, RST 7.5, RST 6.5 and RST 5.5 are vectored interrupts: the processor jumps to a fixed address automatically.

Software interrupts: RST 0 to RST 7. The vector address of RST n is n x 8 (for example RST 1 goes to 0008H, RST 7 to 0038H).

Control instructions:
- EI enables the maskable interrupts; DI disables them.
- SIM sets the interrupt masks for RST 7.5, 6.5 and 5.5 and controls serial output.
- RIM reads the interrupt mask status, pending interrupts and the serial input bit.

After a reset all maskable interrupts are disabled.
""",
    },
    {
        "topic": P85,
        "subtopic": "Addressing Modes",
        "title": "8085 Addressing Modes",
        "keywords": "8085, addressing mode, addressing modes, immediate, register, direct, register indirect, implicit, implied, MVI, MOV, LDA, STA, LDAX, LXI, instruction format",
        "content": """
The 8085 supports five addressing modes:

1. Immediate addressing: the data is part of the instruction. Examples: MVI B,32H and LXI H,2050H.
2. Register addressing: the data is in a register. Example: MOV A,B.
3. Direct addressing: the instruction contains the 16-bit address of the data (or the 8-bit port address for I/O). Examples: LDA 2050H, STA 2060H, IN 80H, OUT 81H.
4. Register indirect addressing: a register pair holds the memory address of the data. Examples: MOV A,M (address in HL) and LDAX B (address in BC).
5. Implicit (implied) addressing: the operand is implied by the instruction, usually the accumulator. Examples: CMA and RAL.

Instructions are 1, 2 or 3 bytes long, depending on the opcode and the operand.
""",
    },
    {
        "topic": P85,
        "subtopic": "Stack and Stack Pointer",
        "title": "8085 Stack and Stack Pointer",
        "keywords": "8085, stack, stack pointer, SP, PUSH, POP, CALL, RET, LIFO, subroutine, LXI SP, stack memory, return address, grows downward",
        "content": """
The 8085 stack is a Last-In, First-Out (LIFO) area in external RAM. It holds return addresses and temporarily saved register contents.

The stack pointer (SP) is a 16-bit register that holds the address of the top of the stack. The program loads it before using the stack, for example with LXI SP,FFFFH.

The stack grows downward (toward lower addresses). For PUSH, SP is decremented before each byte is stored. For POP, the byte is read and then SP is incremented.

PUSH rp (for example PUSH B): the high-order register is stored at (SP - 1), the low-order register at (SP - 2), then SP = SP - 2.
POP rp: the low-order register is loaded from (SP), the high-order register from (SP + 1), then SP = SP + 2.

Example: with SP = 2099H, PUSH B stores B at 2098H and C at 2097H, and SP becomes 2097H.

CALL pushes the return address (the program counter) onto the stack and jumps to the subroutine. RET pops the return address into the program counter.
""",
    },

    # ------------------------------------------------------------------
    # 8086
    # ------------------------------------------------------------------
    {
        "topic": P86,
        "subtopic": "Features and Overview",
        "title": "8086 Microprocessor Features and Overview",
        "keywords": "8086, 8086 microprocessor, features, overview, introduction, 16-bit, 20-bit address, 1 MB, 40 pin, pipelining, instruction queue, minimum mode, maximum mode, 8284, clock generator, maximum memory",
        "content": """
The Intel 8086 is a 16-bit microprocessor in a 40-pin package, powered from a single +5 V supply.

Key features:
- 16-bit data bus and 20-bit address bus. It can address 2^20 = 1,048,576 bytes = 1 MB of memory (00000H to FFFFFH).
- Address and data lines are multiplexed: AD0 to AD15. The upper address lines A16 to A19 are multiplexed with status signals S3 to S6.
- Clock frequency: 5 MHz (8086), 8 MHz (8086-2) and 10 MHz (8086-1). An external clock generator (8284A) is required.
- Pipelined architecture: the Bus Interface Unit (BIU) and the Execution Unit (EU) work in parallel, with a 6-byte instruction queue.
- Two operating modes selected by the MN/MX pin: minimum mode (single processor, the 8086 generates the control signals) and maximum mode (multiprocessor systems, an 8288 bus controller generates the control signals).
- Memory is organised in segments (segmentation).
- 256 interrupt types, hardware multiply and divide instructions, string instructions.
- Separate I/O address space of 64K byte ports (16-bit port address).

The 8088 is a variant with an 8-bit external data bus and a 4-byte instruction queue.
""",
    },
    {
        "topic": P86,
        "subtopic": "Architecture: BIU and EU",
        "title": "8086 Architecture: BIU and EU",
        "keywords": "8086, architecture, block diagram, BIU, bus interface unit, EU, execution unit, instruction queue, pipelining, pipeline, segment registers, ALU, internal architecture, functional units",
        "content": """
The 8086 has two independent functional units that work in parallel: the Bus Interface Unit (BIU) and the Execution Unit (EU).

Bus Interface Unit (BIU):
- Fetches instructions from memory and stores them in a 6-byte instruction queue.
- Reads data from memory or I/O ports and writes results back.
- Generates the 20-bit physical address using the segment registers (CS, DS, SS, ES), the instruction pointer (IP) and an address adder.
- Contains the bus control logic.

Execution Unit (EU):
- Takes instructions from the queue, decodes them and executes them.
- Contains the 16-bit ALU, the general-purpose registers (AX, BX, CX, DX), the pointer and index registers (SP, BP, SI, DI), the flag register and the control unit.
- Has no direct connection to the system bus. It requests data through the BIU.

Pipelining: while the EU executes one instruction, the BIU fetches the next instruction bytes into the queue. This overlap of fetch and execute increases the speed of the processor. The BIU fetches again when two or more bytes of the queue are empty. If a jump occurs, the queue is flushed and refilled.
""",
    },
    {
        "topic": P86,
        "subtopic": "Segmentation and Physical Address",
        "title": "8086 Memory Segmentation and Physical Address",
        "keywords": "8086, segmentation, segment, segment register, segment registers, offset, physical address, logical address, CS, DS, SS, ES, IP, 20-bit address, 1 MB, address calculation, reset, FFFF0H, code segment, data segment, stack segment, extra segment",
        "content": """
The 8086 registers are 16 bits wide, but it must produce 20-bit addresses to reach 1 MB. It does this with memory segmentation.

Memory is divided into logical segments of up to 64 KB each. A segment register holds the 16-bit starting (base) address of a segment. The CPU adds a 16-bit offset to it:

Physical address = (Segment register x 16) + Offset
that is, the segment value is shifted left by 4 bits (one hexadecimal digit) and the offset is added.

Example: CS = 2000H and IP = 0100H gives physical address 20000H + 0100H = 20100H.

Segment registers: CS (code segment), DS (data segment), SS (stack segment) and ES (extra segment).
Default segment and offset pairs: CS:IP for instruction fetch, SS:SP and SS:BP for stack accesses, DS:BX, DS:SI and DS:DI for data, ES:DI for the destination of string instructions.

Segments start at addresses divisible by 16 and can overlap or be placed separately.

After reset: CS = FFFFH and IP = 0000H, so the first instruction is fetched from physical address FFFF0H. DS, SS, ES and the flags are cleared and the instruction queue is emptied.
""",
    },
    {
        "topic": P86,
        "subtopic": "Registers and Flags",
        "title": "8086 Registers and Flag Register",
        "keywords": "8086, registers, register, general purpose registers, AX, BX, CX, DX, AH, AL, SP, BP, SI, DI, IP, flag, flags, flag register, carry, parity, auxiliary carry, zero, sign, overflow, trap, interrupt, direction, CF, PF, AF, ZF, SF, OF, TF, IF, DF",
        "content": """
8086 registers:

General-purpose registers (16-bit, each can also be used as two 8-bit registers): AX (AH, AL) accumulator, BX (BH, BL) base register, CX (CH, CL) count register for loops, shifts and string operations, DX (DH, DL) data register used in multiply, divide and I/O addressing.
Pointer registers: SP (stack pointer) and BP (base pointer).
Index registers: SI (source index) and DI (destination index).
Segment registers: CS, DS, SS, ES.
Instruction pointer: IP.

Flag register: 16 bits, of which nine are used.
Six status flags (set by ALU results): Carry CF (bit 0), Parity PF (bit 2), Auxiliary Carry AF (bit 4), Zero ZF (bit 6), Sign SF (bit 7) and Overflow OF (bit 11).
Three control flags (set by the programmer): Trap TF (bit 8) for single-step operation, Interrupt enable IF (bit 9) which enables or disables the maskable interrupt INTR, and Direction DF (bit 10) which selects auto-increment or auto-decrement in string instructions.
""",
    },
    {
        "topic": P86,
        "subtopic": "Interrupts and Interrupt Vector Table",
        "title": "8086 Interrupts and Interrupt Vector Table",
        "keywords": "8086, interrupt, interrupts, interrupt vector table, IVT, vector, NMI, INTR, INT, IRET, divide error, single step, breakpoint, overflow, interrupt types, 256 interrupts, interrupt pointer",
        "content": """
The 8086 supports 256 interrupt types (type 0 to type 255).

Interrupt Vector Table (IVT): located in the first 1 KB of memory, addresses 00000H to 003FFH. Each vector takes 4 bytes: the first 2 bytes hold the new IP and the next 2 bytes hold the new CS. The address of the vector for interrupt type n is n x 4.

Dedicated interrupt types:
- Type 0: divide error.
- Type 1: single step (trap, uses the TF flag).
- Type 2: NMI, the non-maskable hardware interrupt (rising-edge triggered).
- Type 3: breakpoint (INT 3).
- Type 4: overflow (INTO instruction).
- Types 5 to 31 are reserved by Intel; types 32 to 255 are available to users.

Hardware interrupt pins: NMI (non-maskable, type 2) and INTR (maskable by the IF flag, level triggered). For INTR the interrupting device (or an interrupt controller such as the 8259A) supplies the interrupt type number during the interrupt acknowledge cycles.

Interrupt response: the processor pushes the flag register, clears IF and TF, pushes CS and IP, and then loads CS and IP from the interrupt vector table. The IRET instruction returns by popping IP, CS and the flags.
""",
    },
    {
        "topic": P86,
        "subtopic": "Memory Organisation: Odd and Even Banks",
        "title": "8086 Memory Banks and BHE",
        "keywords": "8086, memory banks, odd bank, even bank, BHE, bus high enable, A0, word access, byte access, memory organisation, memory organization, 16-bit data bus, aligned, misaligned",
        "content": """
The 1 MB memory of the 8086 is organised as two banks of 512 KB each, so that 8-bit and 16-bit data can be read.

- Even (low) bank: connected to data lines D0 to D7 and selected when address line A0 = 0.
- Odd (high) bank: connected to data lines D8 to D15 and selected when the BHE (Bus High Enable) signal is low.

Operation selected by BHE and A0:
- BHE = 0, A0 = 0: 16-bit word is transferred using both banks.
- BHE = 1, A0 = 0: a byte is transferred from the even bank on D0 to D7.
- BHE = 0, A0 = 1: a byte is transferred from the odd bank on D8 to D15.

A word stored at an even address is read in one bus cycle. A word stored starting at an odd address needs two bus cycles, so aligning words to even addresses makes programs faster.
""",
    },
    {
        "topic": CMP,
        "subtopic": "8085 versus 8086",
        "title": "8085 versus 8086 Microprocessor",
        "keywords": "8085, 8086, compare, comparison, difference, differences, versus, 8085 and 8086, maximum memory, address bus, 64 KB, 1 MB, segmentation, pipelining, why different",
        "content": """
Comparison of the Intel 8085 and the Intel 8086:

- Word size: 8085 is an 8-bit processor; 8086 is a 16-bit processor.
- Data bus: 8-bit in the 8085; 16-bit in the 8086.
- Address bus: 16 bits in the 8085 (2^16 = 64 KB); 20 bits in the 8086 (2^20 = 1 MB). The 8086 has four more address lines, so its address space is 2^4 = 16 times larger.
- Multiplexing: 8085 multiplexes AD0 to AD7; 8086 multiplexes AD0 to AD15.
- Memory addressing: 8085 uses direct 16-bit addresses; the 8086 uses segmentation, forming a 20-bit physical address from a 16-bit segment value and a 16-bit offset.
- Architecture: 8085 executes one instruction at a time; the 8086 is pipelined with a BIU, an EU and a 6-byte instruction queue.
- Clock: the 8085 has an on-chip clock generator; the 8086 needs an external clock generator (8284A).
- Interrupts: 8085 has five hardware interrupt pins and RST 0 to 7; the 8086 has NMI and INTR with 256 interrupt types.
- Instructions: the 8086 has multiply and divide instructions and string instructions; the 8085 has no multiply or divide.
- Serial I/O: the 8085 has SID and SOD pins; the 8086 does not.
- Operating modes: the 8086 has minimum and maximum modes; the 8085 has one mode.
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
                "UPDATE knowledge_chunks SET topic = ?, subtopic = ?, content = ?, keywords = ? "
                "WHERE title = ? AND verification_status != 'verified'",
                (record["topic"], record["subtopic"], record["content"].strip(),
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
    print("All new records are 'unverified'. Check each one against your book,")
    print("then mark it verified with: python verify_records.py")


if __name__ == "__main__":
    main()
