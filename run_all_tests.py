import hashlib
import os
import shutil
import subprocess
import sys
import tempfile

from des_core import bits_to_bytes, bytes_to_bits, decrypt_block, encrypt_block
from modes import (
    cbc_decrypt,
    cbc_encrypt,
    cbc_mac,
    pad_pkcs7,
    xor_bytes,
)


def run_test_vectors():
    print("test vectors:")

    # 1 вектор - треба з раундами
    k1 = bytes.fromhex("133457799BBCDFF1")
    p1 = bytes.fromhex("0123456789ABCDEF")
    c1 = encrypt_block(p1, k1, print_rounds=True)
    print("v1 got:", c1.hex().upper(), "exp: 85E813540F0AB405")
    assert c1.hex().upper() == "85E813540F0AB405"

    # 2 вектор - 1 блок fips 81
    k2 = bytes.fromhex("0123456789ABCDEF")
    p2 = b"Now is t"
    c2 = encrypt_block(p2, k2)
    print("v2 got:", c2.hex().upper())
    assert c2.hex().upper() == "3FA40E8A984D4815"

    # 3 вектор - cbc
    iv3 = bytes.fromhex("1234567890ABCDEF")
    p3 = b"Now is the time for all "
    enc3 = cbc_encrypt(p3, k2, iv=iv3)
    first24 = enc3[8:32].hex().upper()
    print("v3 cbc first24:", first24)
    assert first24 == "E5C7CDDE872BF27C43E934008C389C0F683788499A7C05F6"
    assert cbc_decrypt(enc3, k2) == p3

    # 4 вектор - mac
    m4 = cbc_mac(p3, k2).hex().upper()
    print("v4 mac:", m4)
    assert m4 == "11B27D834A55577B"

    # 5 вектор - пустий mac
    m5 = cbc_mac(b"", k2).hex().upper()
    print("v5 empty mac:", m5)
    assert m5 == "086F9A1D74C94D4E"
    print("vectors ok\n")


def run_mandatory_cli_tests():
    print("file tests:")
    k = "133457799BBCDFF1"
    bad_k = "153457799BBCDFF1"
    base_dir = os.path.dirname(os.path.abspath(__file__))
    sh = os.path.join(base_dir, "run.sh")
    cli = os.path.join(base_dir, "cli.py")
    sh_exe = shutil.which("sh")

    def run_cmd(*args):
        if sh_exe:
            cmd = [sh_exe, sh, *args]
        else:
            cmd = [sys.executable, cli, *args]
        return subprocess.run(cmd, capture_output=True, text=True, check=False)

    with tempfile.TemporaryDirectory() as d:
        fake_bmp = b"BM" + os.urandom(100)
        files = [
            ("f0", b""),
            ("f1", b"x"),
            ("f8", b"12345678"),
            ("f9", b"123456789"),
            ("ukr.txt", "Привіт це тест кирилиці 123".encode()),
            ("pic.bmp", fake_bmp),
        ]

        for name, raw in files:
            p_in = os.path.join(d, name)
            p_enc = os.path.join(d, name + ".enc")
            p_dec = os.path.join(d, name + ".dec")
            with open(p_in, "wb") as f:
                f.write(raw)

            r_enc = run_cmd("enc", k, p_in, p_enc)
            assert r_enc.returncode == 0, r_enc.stderr
            r_dec = run_cmd("dec", k, p_enc, p_dec)
            assert r_dec.returncode == 0, r_dec.stderr

            with open(p_dec, "rb") as f:
                out = f.read()

            h1 = hashlib.sha256(raw).hexdigest()
            h2 = hashlib.sha256(out).hexdigest()
            print(name, "len:", len(raw), "same hash:", h1 == h2)
            assert h1 == h2

        # mac і verify
        sample = os.path.join(d, "ukr.txt")
        r_mac = run_cmd("mac", k, sample)
        assert r_mac.returncode == 0, r_mac.stderr
        tag = r_mac.stdout.strip()
        print("mac tag:", tag)

        r_ok = run_cmd("verify", k, sample, tag)
        print("verify ok:", r_ok.returncode, r_ok.stdout.strip())
        assert r_ok.returncode == 0 and r_ok.stdout.strip() == "OK"

        # міняю 1 байт
        bad_file = os.path.join(d, "bad.txt")
        with open(sample, "rb") as f:
            buf = bytearray(f.read())
        buf[0] ^= 0x01
        with open(bad_file, "wb") as f:
            f.write(buf)

        r_f1 = run_cmd("verify", k, bad_file, tag)
        print("verify changed byte:", r_f1.returncode, r_f1.stdout.strip())
        assert r_f1.returncode == 1 and r_f1.stdout.strip() == "FAIL"

        # інший ключ
        r_f2 = run_cmd("verify", bad_k, sample, tag)
        print("verify wrong key:", r_f2.returncode, r_f2.stdout.strip())
        assert r_f2.returncode == 1 and r_f2.stdout.strip() == "FAIL"
    print("file tests done\n")


def run_analytics():
    print("analytics:")
    key = bytes.fromhex("133457799BBCDFF1")

    # підробка cbc-mac
    msg1 = b"MSG_ONE!"
    t1 = cbc_mac(msg1, key)

    a = b"BLOCK_A_"
    b = b"BLOCK_B_"
    msg2 = a + b
    t2 = cbc_mac(msg2, key)

    bridge = xor_bytes(a, t1)
    msg3 = pad_pkcs7(msg1) + bridge + b
    t3 = cbc_mac(msg3, key)
    print("forge check -> t2:", t2.hex().upper(), "t3:", t3.hex().upper())
    assert t2 == t3

    # фікс через довжину на початку
    def mac_with_len(m, k):
        return cbc_mac(len(m).to_bytes(8, "big") + m, k)

    assert mac_with_len(msg3, key) != mac_with_len(msg2, key)
    print("length fix works")

    # 1 біт помилки в cbc
    iv = bytes.fromhex("1234567890ABCDEF")
    pt = b"Block001Block002Block003"
    ct = cbc_encrypt(pt, key, iv=iv)
    corrupt = bytearray(ct)
    corrupt[8] ^= 1  # перший байт самого шифротексту

    cblocks = [bytes(corrupt)[i : i + 8] for i in range(8, len(corrupt), 8)]
    prev = iv
    got_blocks = []
    for cb in cblocks:
        got_blocks.append(xor_bytes(decrypt_block(cb, key), prev))
        prev = cb

    orig_blocks = [pad_pkcs7(pt)[i : i + 8] for i in range(0, 32, 8)]
    for i, (ob, gb) in enumerate(zip(orig_blocks, got_blocks)):
        diffs = sum((x ^ y).bit_count() for x, y in zip(ob, gb))
        print(f"cbc blk {i+1}: diff bits={diffs} | {ob.hex().upper()} -> {gb.hex().upper()}")

    # лавинний ефект по бітах тексту
    p0 = bytes.fromhex("0123456789ABCDEF")
    c0_bits = bytes_to_bits(encrypt_block(p0, key))
    p0_bits = bytes_to_bits(p0)

    counts = []
    for i in range(64):
        tmp = p0_bits[:]
        tmp[i] ^= 1
        cbits = bytes_to_bits(encrypt_block(bits_to_bytes(tmp), key))
        counts.append(sum(x ^ y for x, y in zip(c0_bits, cbits)))

    print("avalanche avg:", sum(counts) / len(counts), "min/max:", min(counts), max(counts))
    for lo, hi in [(0, 15), (16, 23), (24, 31), (32, 39), (40, 47), (48, 64)]:
        n = sum(1 for x in counts if lo <= x <= hi)
        print(f"{lo:02d}-{hi:02d}: {'*' * n} ({n})")


if __name__ == "__main__":
    run_test_vectors()
    run_mandatory_cli_tests()
    run_analytics()