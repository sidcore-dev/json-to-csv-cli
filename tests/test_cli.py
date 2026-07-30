import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from json_to_csv_cli.cli import main


class TestCli(unittest.TestCase):
    def test_json_to_csv_via_file_arg(self) -> None:
        with TemporaryDirectory() as tmp:
            src = Path(tmp) / "in.json"
            src.write_text(json.dumps([{"name": "Ann", "age": 30}]))
            out = io.StringIO()
            with redirect_stdout(out):
                code = main([str(src)])
            self.assertEqual(code, 0)
            self.assertIn("name,age", out.getvalue())
            self.assertIn("Ann,30", out.getvalue())

    def test_csv_to_json_reverse(self) -> None:
        with TemporaryDirectory() as tmp:
            src = Path(tmp) / "in.csv"
            src.write_text("name,age\nAnn,30\n")
            out = io.StringIO()
            with redirect_stdout(out):
                code = main([str(src), "--reverse"])
            self.assertEqual(code, 0)
            data = json.loads(out.getvalue())
            self.assertEqual(data, [{"name": "Ann", "age": "30"}])

    def test_writes_to_out_path(self) -> None:
        with TemporaryDirectory() as tmp:
            src = Path(tmp) / "in.json"
            src.write_text(json.dumps([{"a": 1}]))
            dest = Path(tmp) / "out.csv"
            code = main([str(src), "--out", str(dest)])
            self.assertEqual(code, 0)
            self.assertIn("a", dest.read_text())

    def test_invalid_json_errors(self) -> None:
        with TemporaryDirectory() as tmp:
            src = Path(tmp) / "bad.json"
            src.write_text("{not valid json")
            code = main([str(src)])
            self.assertEqual(code, 2)

    def test_non_array_json_errors(self) -> None:
        with TemporaryDirectory() as tmp:
            src = Path(tmp) / "obj.json"
            src.write_text(json.dumps({"a": 1}))
            code = main([str(src)])
            self.assertEqual(code, 2)

    def test_missing_file_errors(self) -> None:
        code = main(["/nonexistent/file.json"])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
