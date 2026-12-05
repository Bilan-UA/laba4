import os

from des_core import decrypt_block, encrypt_block

BLOCK_LEN = 8

# слабкі та напівслабкі ключі DES
weak_keys = {
    "0101010101010101", "FEFEFEFEFEFEFEFE", "E0E0E0E0F1F1F1F1", "1F1F1F1F0E0E0E0E",
    "011F011F010E010E", "1F011F010E010E01", "01E001E001F101F1", "E001E001F101F101",
    "01FE01FE01FE01FE", "FE01FE01FE01FE01", "1FE01FE00E010E01", "E01F1F1F010E0E0E",
    "1FFE1FFE0EFE0EFE", "FE1FFE1FFE0EFE0E", "E0FEE0FEF1FEF1FE", "FEE0FEE0FEF1FEF1",
}


def check_key(key_hex: str) -> bytes:
    k = key_hex.strip()
    if len(k) != 16:
        raise ValueError("ключ має бути 16 hex символів")
    raw = bytes.fromhex(k)
    if len(raw) != 8:
        raise ValueError("ключ має бути 8 байтів")

    # перевірка непарної парності кожного байта
    for i, b in enumerate(raw):
        if b.bit_count() % 2 == 0:
            raise ValueError(f"помилка парності в байті {i}")

    up = k.upper()
    if up in weak_keys:
        raise ValueError("слабкий або напівслабкий ключ")
    return raw


def pad_pkcs7(data: bytes) -> bytes:
    # якщо кратно 8, додаємо блок з вісімок
    n = BLOCK_LEN - (len(data) % BLOCK_LEN)
    if n == 0:
        n = BLOCK_LEN
    return data + bytes([n]) * n


def unpad_pkcs7(data: bytes) -> bytes:
    if not data or len(data) % BLOCK_LEN != 0:
        raise ValueError("бита довжина при unpad")
    n = data[-1]
    if n < 1 or n > BLOCK_LEN or data[-n:] != bytes([n]) * n:
        raise ValueError("поганий pkcs7 padding")
    return data[:-n]


def xor_bytes(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))


def cbc_encrypt(pt: bytes, key: bytes, iv: bytes | None = None) -> bytes:
    if iv is None:
        iv = os.urandom(8)
    padded = pad_pkcs7(pt)
    prev = iv
    out = []
    for i in range(0, len(padded), 8):
        blk = padded[i : i + 8]
        c = encrypt_block(xor_bytes(blk, prev), key)
        out.append(c)
        prev = c
    return iv + b"".join(out)


def cbc_decrypt(data: bytes, key: bytes) -> bytes:
    if len(data) < 16 or len(data) % 8 != 0:
        raise ValueError("некоректний шифротекст")
    iv = data[:8]
    ct = data[8:]
    prev = iv
    out = []
    for i in range(0, len(ct), 8):
        c = ct[i : i + 8]
        p = xor_bytes(decrypt_block(c, key), prev)
        out.append(p)
        prev = c
    return unpad_pkcs7(b"".join(out))


def cbc_mac(data: bytes, key: bytes) -> bytes:
    iv = b"\x00" * 8
    padded = pad_pkcs7(data)
    prev = iv
    tag = iv
    for i in range(0, len(padded), 8):
        blk = padded[i : i + 8]
        tag = encrypt_block(xor_bytes(blk, prev), key)
        prev = tag
    return tag