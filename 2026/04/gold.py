with open('input.txt', 'r') as file:
    barcodes = [
        _.strip()
        for _ in file.readlines()
    ]
    barcodes = [
        ''.join(barcodes)
    ]

def barcode_match(instructions: str, barcode: str) -> bool:
    return all([
        barcode[i] == '?' or barcode[i] == instructions[i % len(instructions)]
        for i in range(len(barcode))
    ])

def find_instructions_of_length_n(barcode: str, l: int) -> str | None:
    instr = ["?"] * l
    for i in range(len(barcode)):
        if instr[i % l] == '?':
            instr[i % l] = barcode[i]
        elif barcode[i] == '?':
            pass
        elif instr[i % l] == barcode[i]:
            pass
        else:
            return None
    return ''.join(instr)

def find_instructions_for_barcode(barcode: str) -> str:
    for instr_len in range(1, len(barcode)+1):
        i = find_instructions_of_length_n(barcode, instr_len)
        if i is not None:
            return i
    raise RuntimeError('Unreachable')

total_instructions = 0
for barcode in barcodes:
    instructions = find_instructions_for_barcode(barcode)
    print(f"{barcode} -> {instructions} ({len(instructions)})")
    total_instructions += len(instructions)

print(total_instructions)
