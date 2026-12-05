from des_core import encrypt_block, decrypt_block

KEY = bytes.fromhex("133457799BBCDFF1")

print("=== 3.1. Тестовий вектор: раунди ===")
ct = encrypt_block(bytes.fromhex("0123456789ABCDEF"), KEY, print_rounds=True)
print("Очікується: 85E813540F0AB405, отримано:", ct.hex().upper())
print("Розшифрування:", decrypt_block(ct, KEY).hex().upper())

print("\n=== 3.2. CBC, 3 блоки (фіксований IV) ===")
iv = bytes.fromhex("0011223344556677")
msg = b"ABCDEFGHabcdefgh"
data = msg + bytes([8]) * 8          # PKCS#7: повний блок 08..08

def xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b))

prev = iv
for i in range(0, len(data), 8):
    p = data[i:i + 8]
    x = xor(p, prev)
    c = encrypt_block(x, KEY)
    print(f"P{i // 8 + 1}={p.hex().upper()}  prev={prev.hex().upper()}  "
          f"XOR={x.hex().upper()}  C{i // 8 + 1}={c.hex().upper()}")
    prev = c

print("\n=== 3.3. CBC-MAC (нульовий IV) ===")
tag = bytes(8)
for i in range(0, len(data), 8):
    tag = encrypt_block(xor(data[i:i + 8], tag), KEY)
print("MAC =", tag.hex().upper(), "(очікується A1C16C410228450A)")