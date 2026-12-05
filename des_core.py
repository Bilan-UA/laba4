# Ядро DES. Писав довго, бо весь час плутав номери бітів: у таблицях DES вони з 1,
# а в списках Python з 0. Ще довго не сходився перший тест, поки не знайшов огріх у зсувах.

IP_TABLE = [
    58, 50, 42, 34, 26, 18, 10, 2,
    60, 52, 44, 36, 28, 20, 12, 4,
    62, 54, 46, 38, 30, 22, 14, 6,
    64, 56, 48, 40, 32, 24, 16, 8,
    57, 49, 41, 33, 25, 17, 9,  1,
    59, 51, 43, 35, 27, 19, 11, 3,
    61, 53, 45, 37, 29, 21, 13, 5,
    63, 55, 47, 39, 31, 23, 15, 7,
]

FP_TABLE = [
    40, 8, 48, 16, 56, 24, 64, 32,
    39, 7, 47, 15, 55, 23, 63, 31,
    38, 6, 46, 14, 54, 22, 62, 30,
    37, 5, 45, 13, 53, 21, 61, 29,
    36, 4, 44, 12, 52, 20, 60, 28,
    35, 3, 43, 11, 51, 19, 59, 27,
    34, 2, 42, 10, 50, 18, 58, 26,
    33, 1, 41, 9,  49, 17, 57, 25,
]

E_BOX = [
    32, 1,  2,  3,  4,  5,
    4,  5,  6,  7,  8,  9,
    8,  9,  10, 11, 12, 13,
    12, 13, 14, 15, 16, 17,
    16, 17, 18, 19, 20, 21,
    20, 21, 22, 23, 24, 25,
    24, 25, 26, 27, 28, 29,
    28, 29, 30, 31, 32, 1,
]

P_BOX = [
    16, 7,  20, 21, 29, 12, 28, 17,
    1,  15, 23, 26, 5,  18, 31, 10,
    2,  8,  24, 14, 32, 27, 3,  9,
    19, 13, 30, 6,  22, 11, 4,  25,
]

PC1_TABLE = [
    57, 49, 41, 33, 25, 17, 9,
    1,  58, 50, 42, 34, 26, 18,
    10, 2,  59, 51, 43, 35, 27,
    19, 11, 3,  60, 52, 44, 36,
    63, 55, 47, 39, 31, 23, 15,
    7,  62, 54, 46, 38, 30, 22,
    14, 6,  61, 53, 45, 37, 29,
    21, 13, 5,  28, 20, 12, 4,
]

PC2_TABLE = [
    14, 17, 11, 24, 1,  5,
    3,  28, 15, 6,  21, 10,
    23, 19, 12, 4,  26, 8,
    16, 7,  27, 20, 13, 2,
    41, 52, 31, 37, 47, 55,
    30, 40, 51, 45, 33, 48,
    44, 49, 39, 56, 34, 53,
    46, 42, 50, 36, 29, 32,
]

SHIFT_SCHEDULE = [1, 1, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 1]

S_BOXES = [
    [
        [14, 4, 13, 1, 2, 15, 11, 8, 3, 10, 6, 12, 5, 9, 0, 7],
        [0, 15, 7, 4, 14, 2, 13, 1, 10, 6, 12, 11, 9, 5, 3, 8],
        [4, 1, 14, 8, 13, 6, 2, 11, 15, 12, 9, 7, 3, 10, 5, 0],
        [15, 12, 8, 2, 4, 9, 1, 7, 5, 11, 3, 14, 10, 0, 6, 13],
    ],
    [
        [15, 1, 8, 14, 6, 11, 3, 4, 9, 7, 2, 13, 12, 0, 5, 10],
        [3, 13, 4, 7, 15, 2, 8, 14, 12, 0, 1, 10, 6, 9, 11, 5],
        [0, 14, 7, 11, 10, 4, 13, 1, 5, 8, 12, 6, 9, 3, 2, 15],
        [13, 8, 10, 1, 3, 15, 4, 2, 11, 6, 7, 12, 0, 5, 14, 9],
    ],
    [
        [10, 0, 9, 14, 6, 3, 15, 5, 1, 13, 12, 7, 11, 4, 2, 8],
        [13, 7, 0, 9, 3, 4, 6, 10, 2, 8, 5, 14, 12, 11, 15, 1],
        [13, 6, 4, 9, 8, 15, 3, 0, 11, 1, 2, 12, 5, 10, 14, 7],
        [1, 10, 13, 0, 6, 9, 8, 7, 4, 15, 14, 3, 11, 5, 2, 12],
    ],
    [
        [7, 13, 14, 3, 0, 6, 9, 10, 1, 2, 8, 5, 11, 12, 4, 15],
        [13, 8, 11, 5, 6, 15, 0, 3, 4, 7, 2, 12, 1, 10, 14, 9],
        [10, 6, 9, 0, 12, 11, 7, 13, 15, 1, 3, 14, 5, 2, 8, 4],
        [3, 15, 0, 6, 10, 1, 13, 8, 9, 4, 5, 11, 12, 7, 2, 14],
    ],
    [
        [2, 12, 4, 1, 7, 10, 11, 6, 8, 5, 3, 15, 13, 0, 14, 9],
        [14, 11, 2, 12, 4, 7, 13, 1, 5, 0, 15, 10, 3, 9, 8, 6],
        [4, 2, 1, 11, 10, 13, 7, 8, 15, 9, 12, 5, 6, 3, 0, 14],
        [11, 8, 12, 7, 1, 14, 2, 13, 6, 15, 0, 9, 10, 4, 5, 3],
    ],
    [
        [12, 1, 10, 15, 9, 2, 6, 8, 0, 13, 3, 4, 14, 7, 5, 11],
        [10, 15, 4, 2, 7, 12, 9, 5, 6, 1, 13, 14, 0, 11, 3, 8],
        [9, 14, 15, 5, 2, 8, 12, 3, 7, 0, 4, 10, 1, 13, 11, 6],
        [4, 3, 2, 12, 9, 5, 15, 10, 11, 14, 1, 7, 6, 0, 8, 13],
    ],
    [
        [4, 11, 2, 14, 15, 0, 8, 13, 3, 12, 9, 7, 5, 10, 6, 1],
        [13, 0, 11, 7, 4, 9, 1, 10, 14, 3, 5, 12, 2, 15, 8, 6],
        [1, 4, 11, 13, 12, 3, 7, 14, 10, 15, 6, 8, 0, 5, 9, 2],
        [6, 11, 13, 8, 1, 4, 10, 7, 9, 5, 0, 15, 14, 2, 3, 12],
    ],
    [
        [13, 2, 8, 4, 6, 15, 11, 1, 10, 9, 3, 14, 5, 0, 12, 7],
        [1, 15, 13, 8, 10, 3, 7, 4, 12, 5, 6, 11, 0, 14, 9, 2],
        [7, 11, 4, 1, 9, 12, 14, 2, 0, 6, 10, 13, 15, 3, 5, 8],
        [2, 1, 14, 7, 4, 10, 8, 13, 15, 12, 9, 0, 3, 5, 6, 11],
    ],
]


def bytes_to_bits(data: bytes) -> list[int]:
    # розкладаю кожен байт на 8 бітів, починаючи зі старшого (біт 7)
    bits = []
    for byte_val in data:
        for shift_pos in range(7, -1, -1):
            bit = (byte_val >> shift_pos) & 1
            bits.append(bit)
    return bits


def bits_to_bytes(bits: list[int]) -> bytes:
    # збираю назад байти по 8 бітів
    result = bytearray()
    for i in range(0, len(bits), 8):
        byte_val = 0
        for j in range(8):
            byte_val = (byte_val << 1) | bits[i + j]
        result.append(byte_val)
    return bytes(result)


def permute_bits(bits: list[int], table: list[int]) -> list[int]:
    permuted = []
    for table_pos in table:
        # у таблиці позиція від 1 до N, тому віднімаю 1
        permuted.append(bits[table_pos - 1])
    return permuted


def circular_left_shift(bits: list[int], count: int) -> list[int]:
    # зсув вліво на count бітів по колу
    return bits[count:] + bits[:count]


def generate_round_keys(key_bytes: bytes) -> list[list[int]]:
    if len(key_bytes) != 8:
        raise ValueError("Ключ має бути довжиною 8 байтів")

    key_bits = bytes_to_bits(key_bytes)
    permuted_key = permute_bits(key_bits, PC1_TABLE)
    left_c = permuted_key[:28]
    right_d = permuted_key[28:]

    subkeys = []
    for step_idx in range(16):
        shift_amount = SHIFT_SCHEDULE[step_idx]
        left_c = circular_left_shift(left_c, shift_amount)
        right_d = circular_left_shift(right_d, shift_amount)
        merged = left_c + right_d
        round_key = permute_bits(merged, PC2_TABLE)
        subkeys.append(round_key)
    return subkeys


def feistel_function(right_32: list[int], subkey_48: list[int]) -> list[int]:
    # 1. розширення з 32 до 48 бітів
    expanded_48 = permute_bits(right_32, E_BOX)

    # 2. XOR з підключем раунду
    xored_48 = []
    for b1, b2 in zip(expanded_48, subkey_48):
        xored_48.append(b1 ^ b2)

    # 3. 8 S-блоків: кожен бере 6 бітів і видає 4 біти
    s_box_output = []
    for box_idx in range(8):
        six_bits = xored_48[box_idx * 6 : (box_idx + 1) * 6]
        row = (six_bits[0] << 1) | six_bits[5]
        col = (six_bits[1] << 3) | (six_bits[2] << 2) | (six_bits[3] << 1) | six_bits[4]
        s_val = S_BOXES[box_idx][row][col]
        for bit_idx in range(3, -1, -1):
            s_box_output.append((s_val >> bit_idx) & 1)

    # 4. перестановка P
    return permute_bits(s_box_output, P_BOX)


def encrypt_block(block_8: bytes, key_8: bytes, print_rounds: bool = False) -> bytes:
    if len(block_8) != 8:
        raise ValueError("Блок має бути 8 байтів")

    subkeys = generate_round_keys(key_8)
    block_bits = bytes_to_bits(block_8)
    after_ip = permute_bits(block_bits, IP_TABLE)

    left_l = after_ip[:32]
    right_r = after_ip[32:]

    if print_rounds:
        print(f"Ключ (HEX): {key_8.hex().upper()}")
        print(f"Блок входу (HEX): {block_8.hex().upper()}")
        print(
            f"Після IP: L0={bits_to_bytes(left_l).hex().upper()} "
            f"R0={bits_to_bytes(right_r).hex().upper()}"
        )

    for round_num in range(16):
        current_rk = subkeys[round_num]
        f_out = feistel_function(right_r, current_rk)
        next_l = right_r[:]
        next_r = [l_bit ^ f_bit for l_bit, f_bit in zip(left_l, f_out)]
        left_l = next_l
        right_r = next_r

        if print_rounds:
            rk_hex = bits_to_bytes(current_rk).hex().upper()
            l_hex = bits_to_bytes(left_l).hex().upper()
            r_hex = bits_to_bytes(right_r).hex().upper()
            print(f"Раунд {round_num + 1:02d} | K={rk_hex} | L={l_hex} | R={r_hex}")

    # після 16 раундів спочатку R, потім L, і фінальна перестановка FP
    pre_fp = right_r + left_l
    final_bits = permute_bits(pre_fp, FP_TABLE)
    out_bytes = bits_to_bytes(final_bits)

    if print_rounds:
        print(f"Вихідний блок (HEX): {out_bytes.hex().upper()}")

    return out_bytes


def decrypt_block(block_8: bytes, key_8: bytes) -> bytes:
    if len(block_8) != 8:
        raise ValueError("Блок має бути 8 байтів")

    # при розшифруванні ті самі раунди, тільки ключі у зворотному порядку
    subkeys_rev = list(reversed(generate_round_keys(key_8)))
    block_bits = bytes_to_bits(block_8)
    after_ip = permute_bits(block_bits, IP_TABLE)

    left_l = after_ip[:32]
    right_r = after_ip[32:]

    for round_num in range(16):
        current_rk = subkeys_rev[round_num]
        f_out = feistel_function(right_r, current_rk)
        next_l = right_r[:]
        next_r = [l_bit ^ f_bit for l_bit, f_bit in zip(left_l, f_out)]
        left_l = next_l
        right_r = next_r

    pre_fp = right_r + left_l
    final_bits = permute_bits(pre_fp, FP_TABLE)
    return bits_to_bytes(final_bits)