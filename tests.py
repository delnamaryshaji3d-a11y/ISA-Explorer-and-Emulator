# tests.py  -  run with:  python tests.py
import unittest
from assembler import assemble, AsmError
from cpu import CPU


def run_source(source):
    words, _ = assemble(source)
    cpu = CPU()
    cpu.load_program(words)
    cpu.run()
    return cpu


def run_file(path):
    with open(path) as f:
        return run_source(f.read())


class TestEmulator(unittest.TestCase):

    def test_encoding_add(self):                 # worked example from the report
        words, _ = assemble("ADD R1, R2, R3")
        self.assertEqual(words[0], 0x1298)

    def test_ldi_and_add(self):
        cpu = run_source("LDI R0, 5\nLDI R1, 7\nADD R2, R0, R1\nHALT")
        self.assertEqual(cpu.regs[2], 12)

    def test_sub_negative_sets_N_flag(self):
        cpu = run_source("LDI R0, 3\nLDI R1, 5\nSUB R2, R0, R1\nHALT")
        self.assertEqual(cpu.regs[2], 0xFFFE)    # -2 in 16-bit
        self.assertEqual(cpu.flags["N"], 1)

    def test_zero_flag(self):
        cpu = run_source("LDI R0, 4\nLDI R1, 4\nSUB R2, R0, R1\nHALT")
        self.assertEqual(cpu.flags["Z"], 1)

    def test_sum_program(self):
        cpu = run_file("programs/sum.asm")
        self.assertEqual(cpu.regs[1], 15)
        self.assertEqual(cpu.memory[100], 15)
        self.assertEqual(cpu.cycles, 19)

    def test_multiply_program(self):
        cpu = run_file("programs/multiply.asm")
        self.assertEqual(cpu.regs[2], 42)
        self.assertEqual(cpu.memory[101], 42)
        self.assertEqual(cpu.cycles, 34)

    def test_logic_program(self):
        cpu = run_file("programs/logic.asm")
        self.assertEqual(cpu.regs[2], 8)
        self.assertEqual(cpu.regs[3], 14)
        self.assertEqual(cpu.regs[4], 6)
        self.assertEqual(cpu.regs[5], 0xFFFE)
        self.assertEqual(cpu.regs[6], 14)

    def test_jz_not_taken(self):
        cpu = run_source("LDI R0, 1\nJZ R0, end\nLDI R1, 9\nend: HALT")
        self.assertEqual(cpu.regs[1], 9)

    def test_mov(self):
        cpu = run_source("LDI R0, 33\nMOV R4, R0\nHALT")
        self.assertEqual(cpu.regs[4], 33)

    # ----- error handling tests -----
    def test_bad_register(self):
        with self.assertRaises(AsmError):
            assemble("LDI R9, 1")

    def test_immediate_out_of_range(self):
        with self.assertRaises(AsmError):
            assemble("LDI R0, 300")

    def test_wrong_operand_count(self):
        with self.assertRaises(AsmError):
            assemble("ADD R1, R2")

    def test_unknown_instruction(self):
        with self.assertRaises(AsmError):
            assemble("FLY R1, R2")

    def test_illegal_opcode(self):
        cpu = CPU()
        cpu.load_program([0xE000])               # opcode 14 does not exist
        with self.assertRaises(ValueError):
            cpu.run()

    def test_infinite_loop_protection(self):
        words, _ = assemble("loop: JMP loop")
        cpu = CPU()
        cpu.load_program(words)
        with self.assertRaises(RuntimeError):
            cpu.run(max_cycles=100)


if __name__ == "__main__":
    unittest.main(verbosity=2)