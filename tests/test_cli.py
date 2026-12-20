import hashlib
import os
from pathlib import Path
import stat
import subprocess
import unittest
from unittest.mock import patch

from pl_nip_check.cli import WEIGHTS, judge, main

ROOT = Path(__file__).resolve().parent.parent
USAGE = b"usage: pl-nip-check <file>\n"
HELP = b"pl-nip-check <file>\nCheck one saved Polish TIN.\n"


class Tests(unittest.TestCase):
    def run_cli(self, *args, data=None, module="pl_nip_check"):
        return subprocess.run(["python3", "-B", "-m", module, *args], cwd=ROOT,
                              input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def assert_result(self, result, code, out, err=b""):
        self.assertEqual((result.returncode, result.stdout, result.stderr), (code, out, err))

    def assert_judge(self, raw, verdict):
        expected = (0, b"pl-nip " + raw.rstrip(b"\n") + b"\n") if verdict == "pass" else (1, b"error " + verdict.encode() + b"\n")
        self.assertEqual(judge(raw), expected)

    def products(self, digits):
        return [(byte - 48) * weight for byte, weight in zip(digits, WEIGHTS)]

    def test_weights(self):
        self.assertEqual(WEIGHTS, (6, 5, 7, 2, 3, 4, 5, 6, 7))

    def test_example_products(self):
        products = self.products(b"223456789")
        self.assertEqual(products, [12, 10, 21, 8, 15, 24, 35, 48, 63])
        self.assertEqual(sum(products), 236)

    def test_example_modulo(self):
        self.assertEqual(236, 21 * 11 + 5)

    def test_changed_first_digit(self):
        products = self.products(b"123456789")
        self.assertEqual(products, [6, 10, 21, 8, 15, 24, 35, 48, 63])
        self.assertEqual((sum(products), sum(products) % 11), (230, 10))
        self.assert_judge(b"1234567895", "bad-check")

    def test_reversed_weights_sum(self):
        self.assertEqual(sum((b - 48) * w for b, w in zip(b"223456789", (7, 6, 5, 4, 3, 2, 7, 5, 6))), 227)
        self.assert_judge(b"2234567897", "bad-check")
        self.assert_judge(b"2234567895", "pass")

    def test_remainder_ten_all_endings(self):
        for digit in b"0123456789":
            with self.subTest(digit=digit):
                self.assert_judge(b"000000003" + bytes([digit]), "bad-check")

    def test_example_pass(self):
        self.assert_judge(b"2234567895\n", "pass")

    def test_example_pass_without_lf(self):
        self.assert_judge(b"2234567895", "pass")

    def test_example_bad_last(self):
        self.assert_judge(b"2234567896", "bad-check")

    def test_remainder_zero_pass(self):
        self.assertEqual(sum(self.products((b"0000000000")[:9])), 0)
        self.assert_judge(b"0000000000", "pass")

    def test_remainder_zero_bad_check(self):
        self.assert_judge(b"0000000001", "bad-check")

    def test_remainder_one_pass(self):
        self.assertEqual(sum(self.products((b"0000000081")[:9])), 56)
        self.assert_judge(b"0000000081", "pass")

    def test_remainder_one_bad(self):
        self.assert_judge(b"0000000080", "bad-check")

    def test_remainder_two_pass(self):
        self.assertEqual(sum(self.products((b"0000000052")[:9])), 35)
        self.assert_judge(b"0000000052", "pass")

    def test_remainder_two_bad(self):
        self.assert_judge(b"0000000050", "bad-check")

    def test_remainder_three_pass(self):
        self.assertEqual(sum(self.products((b"0000000023")[:9])), 14)
        self.assert_judge(b"0000000023", "pass")

    def test_remainder_three_bad(self):
        self.assert_judge(b"0000000020", "bad-check")

    def test_remainder_four_pass(self):
        self.assertEqual(sum(self.products((b"8000000004")[:9])), 48)
        self.assert_judge(b"8000000004", "pass")

    def test_remainder_four_bad(self):
        self.assert_judge(b"8000000000", "bad-check")

    def test_remainder_five_other_pass(self):
        self.assertEqual(sum(self.products((b"0000000075")[:9])), 49)
        self.assert_judge(b"0000000075", "pass")

    def test_remainder_five_other_bad(self):
        self.assert_judge(b"0000000070", "bad-check")

    def test_remainder_six_pass(self):
        self.assertEqual(sum(self.products((b"0000000046")[:9])), 28)
        self.assert_judge(b"0000000046", "pass")

    def test_remainder_six_bad(self):
        self.assert_judge(b"0000000040", "bad-check")

    def test_remainder_seven_pass(self):
        self.assertEqual(sum(self.products((b"0000000017")[:9])), 7)
        self.assert_judge(b"0000000017", "pass")

    def test_remainder_seven_bad(self):
        self.assert_judge(b"0000000010", "bad-check")

    def test_remainder_eight_pass(self):
        self.assertEqual(sum(self.products((b"0000000098")[:9])), 63)
        self.assert_judge(b"0000000098", "pass")

    def test_remainder_eight_bad(self):
        self.assert_judge(b"0000000090", "bad-check")

    def test_remainder_nine_pass(self):
        self.assertEqual(sum(self.products((b"0000000069")[:9])), 42)
        self.assert_judge(b"0000000069", "pass")

    def test_remainder_nine_bad(self):
        self.assert_judge(b"0000000060", "bad-check")

    def test_remainder_ten_goal_zero(self):
        self.assertEqual(sum(self.products((b"0000000030")[:9])), 21)
        self.assert_judge(b"0000000030", "bad-check")

    def test_remainder_ten_goal_five(self):
        self.assert_judge(b"0000000035", "bad-check")

    def test_remainder_ten_other_zero(self):
        self.assertEqual(sum(self.products((b"9000000000")[:9])), 54)
        self.assert_judge(b"9000000000", "bad-check")

    def test_remainder_ten_other_nine(self):
        self.assert_judge(b"9000000009", "bad-check")

    def test_empty_bad_length(self):
        self.assert_judge(b"", "bad-length")

    def test_lone_lf_bad_length(self):
        self.assert_judge(b"\n", "bad-length")

    def test_len_9_bad_length(self):
        self.assert_judge(b"223456789", "bad-length")

    def test_len_11_bad_length(self):
        self.assert_judge(b"22345678955", "bad-length")

    def test_sixty_four_digits_bad_length(self):
        self.assert_judge(b"1" * 64, "bad-length")

    def test_sixty_three_digits_plus_lf_bad_length(self):
        self.assert_judge(b"1" * 63 + b"\n", "bad-length")

    def test_does_not_truncate_valid_prefix(self):
        self.assert_judge(b"2234567895" + b"0" * 54, "bad-length")

    def test_sixty_four_digits_plus_lf_too_large(self):
        self.assert_judge(b"1" * 64 + b"\n", "too-large")

    def test_sixty_five_digits_too_large(self):
        self.assert_judge(b"1" * 65, "too-large")

    def test_sixty_five_spaces_too_large(self):
        self.assert_judge(b" " * 65, "too-large")

    def test_valid_prefix_plus_padding_too_large(self):
        self.assert_judge(b"2234567895" + b"0" * 55, "too-large")

    def test_hyphen_bad_char(self):
        self.assert_judge(b"223456789-", "bad-char")

    def test_hyphen_not_stripped(self):
        self.assert_judge(b"2234-567895", "bad-char")

    def test_space_bad_char(self):
        self.assert_judge(b"2234567895 ", "bad-char")

    def test_embedded_space_not_length(self):
        self.assert_judge(b"2234 67895", "bad-char")

    def test_letter_bad_char(self):
        self.assert_judge(b"223456789A", "bad-char")

    def test_lower_letter_bad_char(self):
        self.assert_judge(b"223456789a", "bad-char")

    def test_en_dash_bad_char(self):
        self.assert_judge("\u2013".encode() + b"234567895", "bad-char")

    def test_second_lf_bad_char(self):
        self.assert_judge(b"2234567895\n\n", "bad-char")

    def test_crlf_bad_char(self):
        self.assert_judge(b"2234567895\r\n", "bad-char")

    def test_bare_cr_bad_char(self):
        self.assert_judge(b"2234567895\r", "bad-char")

    def test_tab_bad_char(self):
        self.assert_judge(b"\t2234567895", "bad-char")

    def test_fullwidth_digit_bad_char(self):
        self.assert_judge("\uFF11".encode() + b"234567895", "bad-char")

    def test_nul_bad_char(self):
        self.assert_judge(b"2234567895\x00", "bad-char")

    def test_short_with_letter_bad_char(self):
        self.assert_judge(b"22345678A", "bad-char")

    def test_no_args_usage(self):
        self.assert_result(self.run_cli(), 2, b"", USAGE)

    def test_two_paths_usage(self):
        with patch("pl_nip_check.cli.os.open", side_effect=AssertionError("opened")):
            with patch("sys.stderr") as stderr:
                self.assertEqual(main(["one", "two"]), 2)
                stderr.write.assert_called_once_with(USAGE.decode())
        self.assert_result(self.run_cli("one", "two"), 2, b"", USAGE)

    def test_unknown_flag_usage(self):
        self.assert_result(self.run_cli("--nope"), 2, b"", USAGE)

    def test_double_dash_usage(self):
        self.assert_result(self.run_cli("--"), 2, b"", USAGE)

    def test_short_unknown_usage(self):
        self.assert_result(self.run_cli("-n"), 2, b"", USAGE)

    def test_newline_in_flag_usage(self):
        self.assert_result(self.run_cli("-\n"), 2, b"", USAGE)

    def test_help_short(self):
        self.assert_result(self.run_cli("-h"), 0, HELP)

    def test_help_long(self):
        self.assert_result(self.run_cli("--help"), 0, HELP)

    def test_help_with_path_is_usage(self):
        self.assert_result(self.run_cli("-h", "samples/clean.txt"), 2, b"", USAGE)

    def test_dash_stdin_clean(self):
        self.assert_result(self.run_cli("-", data=b"2234567895\n"), 0, b"pl-nip 2234567895\n")

    def test_dash_stdin_failing(self):
        self.assert_result(self.run_cli("-", data=b"2234567896\n"), 1, b"error bad-check\n")

    def test_module_main_usage(self):
        self.assert_result(self.run_cli(module="pl_nip_check"), 2, b"", USAGE)

    def test_module_cli_usage(self):
        self.assert_result(self.run_cli(module="pl_nip_check.cli"), 2, b"", USAGE)

    def test_import_does_not_run_main(self):
        result = subprocess.run(["python3", "-B", "-c", "import pl_nip_check.cli, pl_nip_check.__main__"], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assert_result(result, 0, b"")

    def test_clean_sample_stdout(self):
        result = self.run_cli("samples/clean.txt")
        self.assert_result(result, 0, b"pl-nip 2234567895\n")
        self.assertEqual(hashlib.md5(result.stdout).hexdigest(), "b878d6c79fcc4560e3df76c711b371c0")

    def test_failing_sample_stdout(self):
        result = self.run_cli("samples/failing.txt")
        self.assert_result(result, 1, b"error bad-check\n")
        self.assertEqual(hashlib.md5(result.stdout).hexdigest(), "de7b50bd37fe82697068743acd95f631")

    def test_missing_path_unreadable(self):
        self.assert_result(self.run_cli("samples/missing.txt"), 1, b"error unreadable\n")

    def test_directory_unreadable(self):
        self.assert_result(self.run_cli("tests"), 1, b"error unreadable\n")

    def test_dot_git_path_unreadable(self):
        self.assert_result(self.run_cli(".git"), 1, b"error unreadable\n")

    def test_symlink_does_not_open(self):
        with patch("os.lstat") as lstat, patch("os.open", side_effect=AssertionError("opened")) as open_mock, patch("sys.stdout") as stdout:
            lstat.return_value.st_mode = stat.S_IFLNK
            self.assertEqual(main(["link"]), 1)
            stdout.buffer.write.assert_called_once_with(b"error symlink\n")
            open_mock.assert_not_called()

    def test_open_oserror_unreadable(self):
        with patch("os.lstat") as lstat, patch("os.open", side_effect=PermissionError), patch("sys.stdout") as stdout:
            lstat.return_value.st_mode = stat.S_IFREG
            self.assertEqual(main(["file"]), 1)
            stdout.buffer.write.assert_called_once_with(b"error unreadable\n")

    def test_read_oserror_unreadable(self):
        with patch("os.lstat") as lstat, patch("os.open", return_value=42), patch("os.read", side_effect=IsADirectoryError) as read, patch("os.close") as close, patch("sys.stdout") as stdout:
            lstat.return_value.st_mode = stat.S_IFREG
            self.assertEqual(main(["file"]), 1)
            read.assert_called_once_with(42, 65)
            close.assert_called_once_with(42)
            stdout.buffer.write.assert_called_once_with(b"error unreadable\n")

    def test_regular_non_digit_file_is_bad_char(self):
        with patch("os.lstat") as lstat, patch("os.open", return_value=42), patch("os.read", return_value=b"gitdir: unused\n") as read, patch("os.close") as close, patch("sys.stdout") as stdout:
            lstat.return_value.st_mode = stat.S_IFREG
            self.assertEqual(main(["file"]), 1)
            read.assert_called_once_with(42, 65)
            close.assert_called_once_with(42)
            stdout.buffer.write.assert_called_once_with(b"error bad-char\n")

    def test_check_script_is_offline(self):
        path = ROOT / "check"
        self.assertTrue(path.stat().st_mode & stat.S_IXUSR)
        self.assertIn("python3 -B", path.read_text())
        self.assertNotIn("mktemp", path.read_text())

    def test_packaging_metadata(self):
        text = (ROOT / "pyproject.toml").read_text()
        for expected in ('name = "pl-nip-check"', 'version = "0.1.0"', 'build-backend = "setuptools.build_meta"', 'description = "Check one saved Polish TIN offline."', 'requires-python = ">=3.9"', 'license = "MIT"', 'pl-nip-check = "pl_nip_check.cli:main"', 'Homepage = "https://github.com/bde-labs/pl-nip-check"', 'Issues = "https://github.com/bde-labs/pl-nip-check/issues"', '"setuptools>=77"', 'packages = ["pl_nip_check"]'):
            with self.subTest(expected=expected):
                self.assertIn(expected, text)

    def test_readme_text(self):
        data = (ROOT / "README.md").read_bytes()
        self.assertEqual(hashlib.md5(data).hexdigest(), "37162ea37798b5bd6e521ec8f7e92260")
        self.assertEqual(data.splitlines()[0], b"A saved Polish TIN is nine digits plus a modulus-11 remainder as the tenth digit.")
