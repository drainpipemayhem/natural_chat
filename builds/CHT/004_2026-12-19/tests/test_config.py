import tempfile
import unittest
from pathlib import Path

from natural_chat.config import (
    ConfigError,
    find_dotenv,
    load_model,
    parse_dotenv,
    parse_model_text,
)


class ModelTextTests(unittest.TestCase):
    def test_first_real_line_wins(self) -> None:
        text = "# comment\n\n  openai/gpt-x  \nanthropic/claude-sonnet-5-5\n"
        self.assertEqual(parse_model_text(text), "openai/gpt-x")

    def test_only_comments_and_blanks(self) -> None:
        self.assertIsNone(parse_model_text("# nothing\n\n   \n# here\n"))


class FileTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_missing_file(self) -> None:
        with self.assertRaisesRegex(ConfigError, "not found"):
            load_model(self.tmp / "model.txt")

    def test_empty_file(self) -> None:
        path = self.tmp / "model.txt"
        path.write_text("# just a comment\n")
        with self.assertRaisesRegex(ConfigError, "no model slug"):
            load_model(path)

    def test_finds_dotenv_in_folder_above(self) -> None:
        (self.tmp / ".env").write_text("OPENROUTER_API_KEY=sk\n")
        build = self.tmp / "builds" / "CHT" / "001"
        build.mkdir(parents=True)
        self.assertEqual(find_dotenv(build), self.tmp / ".env")

    def test_nearest_dotenv_wins(self) -> None:
        (self.tmp / ".env").write_text("")
        inner = self.tmp / "inner"
        inner.mkdir()
        (inner / ".env").write_text("")
        self.assertEqual(find_dotenv(inner), inner / ".env")


class DotenvTests(unittest.TestCase):
    def test_dotenv(self) -> None:
        text = "# c\nexport OPENROUTER_API_KEY='sk-1'\nOTHER=x\nbad line\n"
        self.assertEqual(parse_dotenv(text), {"OPENROUTER_API_KEY": "sk-1", "OTHER": "x"})
