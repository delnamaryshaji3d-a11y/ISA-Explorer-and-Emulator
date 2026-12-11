# cpu.py  -  the CPU: registers, memory, fetch-decode-execute
from collections import Counter
from isa import MEM_SIZE, NUM_REGS, WORD_MASK, decode, disassemble, to_signed


class CPU:
    def __init__(self):
        self.reset()

    def reset(self):
        self.regs = [0] * NUM_REGS
        self.memory = [0] * MEM_SIZE
        self.pc = 0
        self.flags = {"Z": 0, "N": 0}
        self.halted = False
        self.cycles = 0
        self.log = []
        self.stats = Counter()          # how many times each instruction ran

    def load_program(self, words, start=0):
        if start + len(words) > MEM_SIZE:
            raise ValueError("Program too large for memory")
        for i, w in enumerate(words):
            self.memory[start + i] = w
        self.pc = start

    def _set_flags(self, value):
        self.flags["Z"] = 1 if value == 0 else 0
        self.flags["N"] = 1 if value & 0x8000 else 0

    def step(self):
        """Run exactly ONE instruction (fetch -> decode -> execute)."""
        if self.halted:
            return
        if not 0 <= self.pc < MEM_SIZE:
            raise RuntimeError(f"PC {self.pc} outside memory")

        # ---- FETCH ----
        old_pc = self.pc
        word = self.memory[old_pc]
        # ---- DECODE ----
        d = decode(word)
        name, rd, rs, rt = d["name"], d["rd"], d["rs"], d["rt"]
        before = self.regs[:]
        note = ""
        self.pc = old_pc + 1            # default: go to next instruction
        r = self.regs

        # ---- EXECUTE ----
        if name == "NOP":
            pass
        elif name in ("ADD", "SUB", "AND", "OR", "XOR"):
            a, b = r[rs], r[rt]
            result = {"ADD": a + b, "SUB": a - b,
                      "AND": a & b, "OR": a | b, "XOR": a ^ b}[name]
            r[rd] = result & WORD_MASK
            self._set_flags(r[rd])
        elif name == "LDI":
            r[rd] = d["simm"] & WORD_MASK
        elif name == "ADDI":
            r[rd] = (r[rd] + d["simm"]) & WORD_MASK
            self._set_flags(r[rd])
        elif name == "LOAD":
            r[rd] = self.memory[d["imm"]]
            note = f"read MEM[{d['imm']}]"
        elif name == "STORE":
            self.memory[d["imm"]] = r[rd]
            note = f"MEM[{d['imm']}] <- {r[rd]}"
        elif name == "MOV":
            r[rd] = r[rs]
        elif name == "JMP":
            self.pc = d["imm"]
            note = f"jump to {d['imm']}"
        elif name == "JZ":
            if r[rd] == 0:
                self.pc = d["imm"]
                note = f"taken -> {d['imm']}"
            else:
                note = "not taken"
        elif name == "JNZ":
            if r[rd] != 0:
                self.pc = d["imm"]
                note = f"taken -> {d['imm']}"
            else:
                note = "not taken"
        elif name == "HALT":
            self.halted = True
            note = "CPU halted"

        # ---- LOG ----
        self.cycles += 1
        self.stats[name] += 1
        changes = [f"R{i}: {before[i]}->{r[i]}" for i in range(NUM_REGS) if before[i] != r[i]]
        detail = ", ".join(changes + ([note] if note else []))
        self.log.append(
            f"#{self.cycles:03d} PC={old_pc:03d} [{word:04X}] "
            f"{disassemble(d):<18} | {detail}"
        )

    def run(self, max_cycles=10000):
        """Keep stepping until HALT (or give up to avoid infinite loops)."""
        while not self.halted:
            if self.cycles >= max_cycles:
                raise RuntimeError(f"Exceeded {max_cycles} cycles (infinite loop?)")
            self.step()

    def state_text(self):
        lines = ["Registers:"]
        for i, v in enumerate(self.regs):
            lines.append(f"  R{i} = {v:6d} (0x{v:04X}, signed {to_signed(v)})")
        lines.append(f"PC = {self.pc}   Flags: Z={self.flags['Z']} N={self.flags['N']}")
        return "\n".join(lines) 