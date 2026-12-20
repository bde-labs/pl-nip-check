A saved Polish TIN is nine digits plus a modulus-11 remainder as the tenth digit.

[![Checks](https://github.com/bde-labs/pl-nip-check/actions/workflows/checks.yml/badge.svg)](https://github.com/bde-labs/pl-nip-check/actions/workflows/checks.yml) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue) ![Zero dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen) ![MIT](https://img.shields.io/badge/license-MIT-green)

## Quickstart

```sh
uvx --from git+https://github.com/bde-labs/pl-nip-check pl-nip-check samples/clean.txt
pipx install git+https://github.com/bde-labs/pl-nip-check
python3 -B -m pl_nip_check samples/clean.txt
```

```text
pl-nip 2234567895
```

The failing sample prints:

```text
error bad-check
```

## What it checks

The file holds one token. One trailing line feed is optional. The ten characters are ASCII digits. The first nine use weights 6, 5, 7, 2, 3, 4, 5, 6, and 7 from the left. The tenth digit equals the sum modulo 11. Remainder 10 is rejected. A hyphen, a space, or a letter is rejected. The tool does not look up a taxpayer.

The worked token 2234567895 has products 12, 10, 21, 8, 15, 24, 35, 48, and 63. The sum is 236. 236 modulo 11 is 5.

## Scope and non-goals

The tool reads one saved file or standard input. It does not check an eleven-digit personal number, strip punctuation, or treat remainder 10 as a digit. It does not multiply from the right.

## Contributing

Issues, fixtures, and pull requests are welcome. From this directory, run `bash check`. The tests use the Python standard library and need no network.
