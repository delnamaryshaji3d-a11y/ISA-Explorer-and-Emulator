# main.py  -  run an assembly file:  python main.py programs/sum.asm
import os
import sys
from assembler import assemble, AsmError
from cpu import CPU
from isa import decode, disassemble, to_signed


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <program.asm>")
        return
    path = sys.argv[1]
    with open(path) as f:
        source = f.read()

    try:
        words, labels = assemble(source)
    except AsmError as e:
        print("Assembly error:", e)
        return

    print(f"=== Assembled {path} ===")
    for addr, w in enumerate(words):
        print(f"  {addr:03d}: {w:04X}  {w:016b}  {disassemble(decode(w))}")
    print("Labels:", labels)

    cpu = CPU()
    cpu.load_program(words)
    cpu.run()

    print("\n=== Execution log ===")
    print("\n".join(cpu.log))

    print("\n=== Final CPU state ===")
    print(cpu.state_text())

    print("\n=== Non-zero data memory (addresses >= program end) ===")
    for addr in range(len(words), len(cpu.memory)):
        v = cpu.memory[addr]
        if v:
            print(f"  MEM[{addr}] = {v} (signed {to_signed(v)})")

    print("\n=== Performance summary ===")
    print(f"Instructions executed: {cpu.cycles}")
    print(f"Program size: {len(words)} words")
    for name, count in cpu.stats.most_common():
        print(f"  {name:<6} x{count}")

    # Save the log to a file for your report
    os.makedirs("logs", exist_ok=True)
    out = os.path.join("logs", os.path.basename(path).replace(".asm", ".log"))
    with open(out, "w") as f:
        f.write("\n".join(cpu.log) + "\n\n" + cpu.state_text() + "\n")
    print(f"\nLog saved to {out}")


if __name__ == "__main__":
    main()
