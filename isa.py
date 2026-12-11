OPCODES = {
    "ADD": 0x1,
    "SUB": 0x2,
    "AND": 0x3,
    "OR":  0x4,
    "XOR": 0x5,
    "MOV": 0x6,
    "LDI": 0x7,
    "HALT": 0xF,
}

OPCODE_TO_NAME = {code: name for name, code in OPCODES.items()}


def encode_r(op, rd, rs=0, rt=0):
    return (OPCODES[op] << 12) | (rd << 9) | (rs << 6) | (rt << 3)


def encode_ldi(rd, value):
    return (OPCODES["LDI"] << 12) | (rd << 9) | (value & 0xFF)


def encode_halt():
    return OPCODES["HALT"] << 12


def decode(word):
    op = OPCODE_TO_NAME[(word >> 12) & 0xF]
    rd = (word >> 9) & 0x7
    rs = (word >> 6) & 0x7
    rt = (word >> 3) & 0x7
    imm = word & 0xFF
    return {"op": op, "rd": rd, "rs": rs, "rt": rt, "imm": imm}


if __name__ == "__main__":
    word = encode_r("ADD", rd=1, rs=2, rt=3)
    print("number:", word)
    print("binary:", f"{word:016b}")
    print("decoded:", decode(word))
# isa.py  -  the "rulebook" of our CPU

MEM_SIZE  = 256        # words of memory
NUM_REGS  = 8          # R0..R7
WORD_MASK = 0xFFFF     # keep values inside 16 bits

OPCODES = {
    "NOP": 0, "ADD": 1, "SUB": 2, "AND": 3, "OR": 4, "XOR": 5,
    "LDI": 6, "ADDI": 7, "LOAD": 8, "STORE": 9,
    "JMP": 10, "JZ": 11, "JNZ": 12, "MOV": 13, "HALT": 15,
}
NAMES = {code: name for name, code in OPCODES.items()}   # reverse lookup

# How each instruction's operands look
#   none = no operands | R = rd,rs,rt | MOV = rd,rs
#   RI = reg,imm       | J = imm only
FORMAT = {
    "NOP": "none", "HALT": "none",
    "ADD": "R", "SUB": "R", "AND": "R", "OR": "R", "XOR": "R",
    "MOV": "MOV",
    "LDI": "RI", "ADDI": "RI", "LOAD": "RI", "STORE": "RI",
    "JZ": "RI", "JNZ": "RI",
    "JMP": "J",
}

SIGNED_IMM = {"LDI", "ADDI"}   # these treat imm9 as a signed number


def to_signed(value):
    """Convert a 16-bit unsigned number to its signed meaning."""
    return value - 0x10000 if value & 0x8000 else value


def decode(word):
    """Split a 16-bit instruction word into its fields."""
    opcode = (word >> 12) & 0xF
    if opcode not in NAMES:
        raise ValueError(f"Illegal opcode {opcode} in word 0x{word:04X}")
    imm9 = word & 0x1FF
    simm = imm9 - 512 if imm9 & 0x100 else imm9   # sign-extend 9 bits
    return {
        "name": NAMES[opcode],
        "rd": (word >> 9) & 0x7,
        "rs": (word >> 6) & 0x7,
        "rt": (word >> 3) & 0x7,
        "imm": imm9,      # unsigned (addresses)
        "simm": simm,     # signed (LDI / ADDI)
    }


def disassemble(d):
    """Turn a decoded instruction back into readable text."""
    n, fmt = d["name"], FORMAT[d["name"]]
    if fmt == "none":
        return n
    if fmt == "R":
        return f"{n} R{d['rd']}, R{d['rs']}, R{d['rt']}"
    if fmt == "MOV":
        return f"{n} R{d['rd']}, R{d['rs']}"
    if fmt == "RI":
        value = d["simm"] if n in SIGNED_IMM else d["imm"]
        return f"{n} R{d['rd']}, {value}"
    return f"{n} {d['imm']}"        # J format