import getpass
import sys

from des_core import encrypt_block
from modes import (
    cbc_decrypt,
    cbc_encrypt,
    cbc_mac,
    check_key,
)


def read_all(path: str) -> bytes:
    with open(path, "rb") as f:
        return f.read()


def write_all(path: str, data: bytes) -> None:
    with open(path, "wb") as f:
        f.write(data)


def get_key(key_arg: str | None) -> bytes:
    if key_arg is not None and key_arg != "-":
        return check_key(key_arg)
    secret_key = getpass.getpass("Введіть 16-символьний hex-ключ: ")
    return check_key(secret_key)


def interactive_mode() -> int:
    print("Інтерактивний режим DES (CBC + PKCS#7 + CBC-MAC)")
    print("Режими: enc, dec, mac, verify, trace")
    mode = input("Режим: ").strip().lower()

    if mode == "trace":
        key_hex = getpass.getpass("Ключ (16 hex): ")
        block_hex = input("Блок входу (16 hex): ").strip()
        key_b = bytes.fromhex(key_hex.strip())
        block_b = bytes.fromhex(block_hex)
        encrypt_block(block_b, key_b, print_rounds=True)
        return 0

    if mode not in {"enc", "dec", "mac", "verify"}:
        print("bad mode", file=sys.stderr)
        return 1

    try:
        key_hex = getpass.getpass("Введіть ключ (16 hex): ")
        key_b = check_key(key_hex)
        in_file = input("Вхідний файл: ").strip()
        data = read_all(in_file)

        if mode == "enc":
            out_file = input("Вихідний файл: ").strip()
            enc_data = cbc_encrypt(data, key_b)
            write_all(out_file, enc_data)
            print("done enc")
            return 0

        elif mode == "dec":
            out_file = input("Вихідний файл: ").strip()
            dec_data = cbc_decrypt(data, key_b)
            write_all(out_file, dec_data)
            print("done dec")
            return 0

        elif mode == "mac":
            tag_hex = cbc_mac(data, key_b).hex().upper()
            print(tag_hex)
            return 0

        elif mode == "verify":
            expected_tag = input("Очікуваний MAC (16 hex): ").strip().upper()
            actual_tag = cbc_mac(data, key_b).hex().upper()
            if len(expected_tag) == 16 and actual_tag == expected_tag:
                print("OK")
                return 0
            print("FAIL")
            return 1

    except (ValueError, OSError) as err:
        if mode == "verify":
            print("FAIL")
            return 1
        print("err:", err, file=sys.stderr)
        return 1


def main(argv: list[str]) -> int:
    if len(argv) == 1 or (len(argv) == 2 and argv[1] == "interactive"):
        return interactive_mode()

    mode = argv[1]

    if mode == "trace" and len(argv) == 4:
        key_b = bytes.fromhex(argv[2].strip())
        block_b = bytes.fromhex(argv[3].strip())
        encrypt_block(block_b, key_b, print_rounds=True)
        return 0

    try:
        if mode == "enc" and len(argv) == 5:
            key_b = get_key(argv[2])
            data = read_all(argv[3])
            out_data = cbc_encrypt(data, key_b)
            write_all(argv[4], out_data)
            return 0

        elif mode == "dec" and len(argv) == 5:
            key_b = get_key(argv[2])
            data = read_all(argv[3])
            out_data = cbc_decrypt(data, key_b)
            write_all(argv[4], out_data)
            return 0

        elif mode == "mac" and len(argv) == 4:
            key_b = get_key(argv[2])
            data = read_all(argv[3])
            tag_hex = cbc_mac(data, key_b).hex().upper()
            print(tag_hex)
            return 0

        elif mode == "verify" and len(argv) == 5:
            key_b = get_key(argv[2])
            data = read_all(argv[3])
            expected_tag = argv[4].strip().upper()
            actual_tag = cbc_mac(data, key_b).hex().upper()
            if len(expected_tag) == 16 and actual_tag == expected_tag:
                print("OK")
                return 0
            print("FAIL")
            return 1

        else:
            print("usage:", file=sys.stderr)
            print("  sh run.sh enc    KEYHEX in_file out_file", file=sys.stderr)
            print("  sh run.sh dec    KEYHEX in_file out_file", file=sys.stderr)
            print("  sh run.sh mac    KEYHEX in_file", file=sys.stderr)
            print("  sh run.sh verify KEYHEX in_file TAGHEX", file=sys.stderr)
            print("  sh run.sh interactive", file=sys.stderr)
            return 1

    except ValueError as err:
        if mode == "verify":
            print("FAIL")
            return 1
        print("key/val err:", err, file=sys.stderr)
        return 1
    except OSError as err:
        print("file err:", err, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))