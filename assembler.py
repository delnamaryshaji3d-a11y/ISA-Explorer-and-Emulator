# assembler.py  -  converts assembly text into 16-bit machine words
import re
from isa import OPCODES, FORMAT, SIGNED_IMM, MEM_SIZE


class AsmError(Exception):
    """Raised when the assembly program has a mistake."""


def parse_reg(token, line_no):
    m = re.fullmatch(r"R([0-7])", token.strip().upper())
    if not m:
        raise AsmError(f"Line {line_no}: bad register '{token}' (use R0..R7)")
    return int(m.group(1))


def parse_imm(token, labels, line_no):
    token = token.strip()
    if token in labels:
        return labels[token]
    try:
        return int(token, 0)          # handles 5, -3, 0x1F
    except ValueError:
        raise AsmError(f"Line {line_no}: unknown value or label '{token}'")


def encode_imm(mnemonic, value, line_no):
    if mnemonic in SIGNED_IMM:
        if not -256 <= value <= 255:
            raise AsmError(f"Line {line_no}: immediate {value} out of range -256..255")
        return value & 0x1FF
    if not 0 <= value < MEM_SIZE:
        raise AsmError(f"Line {line_no}: address {value} out of range 0..{MEM_SIZE-1}")
    return value


def assemble(source):
    """Return (list_of_words, labels_dict)."""
    labels = {}
    cleaned = []          # (line_number, instruction_text)
    address = 0

    # ---------- PASS 1: find labels ----------
    for line_no, raw in enumerate(source.splitlines(), 1):
        text = raw.split(";")[0].strip()          # remove comments
        if not text:
            continue
        while ":" in text:                        # handle "label:" prefixes
            label, text = text.split(":", 1)
            label = label.strip()
            if not re.fullmatch(r"[A-Za-z_]\w*", label):
                raise AsmError(f"Line {line_no}: bad label '{label}'")
            if label in labels:
                raise AsmError(f"Line {line_no}: duplicate label '{label}'")
            labels[label] = address
            text = text.strip()
        if text:
            cleaned.append((line_no, text))
            address += 1

    # ---------- PASS 2: encode ----------
    words = []
    expected_count = {"none": 0, "R": 3, "MOV": 2, "RI": 2, "J": 1}
    for line_no, text in cleaned:
        parts = text.replace(",", " ").split()
        mnemonic, ops = parts[0].upper(), parts[1:]
        if mnemonic not in OPCODES:
            raise AsmError(f"Line {line_no}: unknown instruction '{mnemonic}'")
        fmt, op = FORMAT[mnemonic], OPCODES[mnemonic]
        if len(ops) != expected_count[fmt]:
            raise AsmError(f"Line {line_no}: {mnemonic} needs {expected_count[fmt]} operand(s)")

        if fmt == "none":
            word = op << 12
        elif fmt == "R":
            rd, rs, rt = (parse_reg(o, line_no) for o in ops)
            word = (op << 12) | (rd << 9) | (rs << 6) | (rt << 3)
        elif fmt == "MOV":
            rd, rs = parse_reg(ops[0], line_no), parse_reg(ops[1], line_no)
            word = (op << 12) | (rd << 9) | (rs << 6)
        elif fmt == "RI":
            rd = parse_reg(ops[0], line_no)
            imm = encode_imm(mnemonic, parse_imm(ops[1], labels, line_no), line_no)
            word = (op << 12) | (rd << 9) | imm
        else:  # "J"
            imm = encode_imm(mnemonic, parse_imm(ops[0], labels, line_no), line_no)
            word = (op << 12) | imm
        words.append(word)

    return words, labels