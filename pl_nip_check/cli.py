import os
import sys

WEIGHTS = (6, 5, 7, 2, 3, 4, 5, 6, 7)


def judge(raw: bytes) -> tuple:
    if len(raw) == 65:
        return 1, b"error too-large\n"
    if raw.endswith(b"\n"):
        raw = raw[:-1]
    if any(byte < 48 or byte > 57 for byte in raw):
        return 1, b"error bad-char\n"
    if len(raw) != 10:
        return 1, b"error bad-length\n"
    remainder = sum((byte - 48) * weight for byte, weight in zip(raw, WEIGHTS)) % 11
    if remainder == 10 or remainder != raw[9] - 48:
        return 1, b"error bad-check\n"
    return 0, b"pl-nip " + raw + b"\n"


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if len(argv) != 1 or (argv[0].startswith("-") and argv[0] not in ("-", "-h", "--help")):
        sys.stderr.write("usage: pl-nip-check <file>\n")
        return 2
    path = argv[0]
    if path in ("-h", "--help"):
        sys.stdout.write("pl-nip-check <file>\nCheck one saved Polish TIN.\n")
        return 0
    try:
        if path == "-":
            raw = sys.stdin.buffer.read(65)
        else:
            if os.path.islink(path):
                sys.stdout.buffer.write(b"error symlink\n")
                return 1
            fd = os.open(path, os.O_RDONLY)
            try:
                raw = os.read(fd, 65)
            finally:
                os.close(fd)
    except OSError:
        sys.stdout.buffer.write(b"error unreadable\n")
        return 1
    code, output = judge(raw)
    sys.stdout.buffer.write(output)
    return code


if __name__ == "__main__":
    sys.exit(main())
