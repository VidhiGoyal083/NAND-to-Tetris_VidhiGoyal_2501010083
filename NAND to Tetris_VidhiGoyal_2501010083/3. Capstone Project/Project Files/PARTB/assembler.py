import os
import sys

COMP_TABLE = {
    "0":   "0101010", "1":   "0111111", "-1":  "0111010",
    "D":   "0001100", "A":   "0110000", "M":   "1110000",
    "!D":  "0001101", "!A":  "0110001", "!M":  "1110001",
    "-D":  "0001111", "-A":  "0110011", "-M":  "1110011",
    "D+1": "0011111", "A+1": "0110111", "M+1": "1110111",
    "D-1": "0001110", "A-1": "0110010", "M-1": "1110010",
    "D+A": "0000010", "D+M": "1000010", "D-A": "0010011",
    "D-M": "1010011", "A-D": "0000111", "M-D": "1000111",
    "D&A": "0000000", "D&M": "1000000", "D|A": "0010101",
    "D|M": "1010101",
}

DEST_TABLE = {
    "":    "000", "M":   "001", "D":   "010", "MD":  "011",
    "A":   "100", "AM":  "101", "AD":  "110", "AMD": "111",
}

JUMP_TABLE = {
    "":    "000", "JGT": "001", "JEQ": "010", "JGE": "011",
    "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111",
}

DEFAULT_SYMBOLS = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "R0": 0, "R1": 1, "R2": 2, "R3": 3, "R4": 4,
    "R5": 5, "R6": 6, "R7": 7, "R8": 8, "R9": 9,
    "R10": 10, "R11": 11, "R12": 12, "R13": 13, "R14": 14, "R15": 15,
    "SCREEN": 16384, "KBD": 24576,
}


def clean_line(raw_line: str) -> str:
    no_comment = raw_line.split("//", 1)[0]
    return no_comment.strip()


def encode_c_instruction(line: str) -> str:
    dest = ""
    rest = line
    if "=" in rest:
        dest, rest = rest.split("=", 1)
        dest = dest.strip()

    comp = rest
    jump = ""
    if ";" in rest:
        comp, jump = rest.split(";", 1)
        comp = comp.strip()
        jump = jump.strip()

    if comp not in COMP_TABLE or dest not in DEST_TABLE or jump not in JUMP_TABLE:
        raise ValueError(f"Invalid C-instruction: {line}")

    return f"111{COMP_TABLE[comp]}{DEST_TABLE[dest]}{JUMP_TABLE[jump]}"


def assemble(asm_path: str) -> list[str]:
    with open(asm_path, "r", encoding="utf-8") as f:
        raw_lines = f.readlines()

    symbols = dict(DEFAULT_SYMBOLS)
    seen_labels = set()
    instructions: list[tuple[int, str]] = []
    rom_address = 0

    # Pass 1: collect labels and warn if a label is written more than once (K mod 3 == 2)
    for idx, raw_line in enumerate(raw_lines, start=1):
        code = clean_line(raw_line)
        if not code:
            continue
        if code.startswith("(") and code.endswith(")"):
            label = code[1:-1].strip()
            if label in seen_labels:
                print(f"Warning: duplicate label '({label})' on line {idx}")
            else:
                seen_labels.add(label)
                if label not in symbols:
                    symbols[label] = rom_address
        else:
            instructions.append((idx, code))
            rom_address += 1

    # Pass 2: convert instructions to 16-bit binary
    next_var_addr = 16
    output_bits: list[str] = []

    for _, code in instructions:
        if code.startswith("@"):
            target = code[1:].strip()
            if target.isdigit():
                addr = int(target)
            else:
                if target not in symbols:
                    symbols[target] = next_var_addr
                    next_var_addr += 1
                addr = symbols[target]
            output_bits.append(f"{addr:016b}")
        else:
            output_bits.append(encode_c_instruction(code))

    return output_bits


def main():
    if len(sys.argv) < 2:
        print("Usage: python assembler.py <path/to/program.asm>")
        sys.exit(1)

    asm_path = sys.argv[1]
    bits = assemble(asm_path)
    out_path = os.path.splitext(asm_path)[0] + ".hack"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(bits) + ("\n" if bits else ""))
    print(f"Created {out_path} with {len(bits)} instructions.")


if __name__ == "__main__":
    main()
    