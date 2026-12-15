import builtins
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from utils import runtime_handler


class LoadWeeklyRuntimeTests(unittest.TestCase):
    def test_missing_file_is_recreated_with_defaults(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "weekly_runtime.json"

            result = runtime_handler.load_weekly_runtime(str(path))

            self.assertEqual(result, runtime_handler.DEFAULT_WEEKLY_RUNTIME)
            self.assertEqual(
                json.loads(path.read_text(encoding="utf-8")),
                runtime_handler.DEFAULT_WEEKLY_RUNTIME,
            )

    def test_invalid_json_is_recreated_with_defaults(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "weekly_runtime.json"
            path.write_text("{not valid json", encoding="utf-8")

            result = runtime_handler.load_weekly_runtime(str(path))

            self.assertEqual(result, runtime_handler.DEFAULT_WEEKLY_RUNTIME)
            self.assertEqual(
                json.loads(path.read_text(encoding="utf-8")),
                runtime_handler.DEFAULT_WEEKLY_RUNTIME,
            )

    def test_read_permission_error_propagates_without_overwriting(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "weekly_runtime.json"
            valid_data = {
                "0": [100, 200],
                "1": [300, 400],
                "2": [0, 0],
                "3": [0, 0],
                "4": [0, 0],
                "5": [0, 0],
                "6": [0, 0],
                "last_checked": 123,
            }
            path.write_text(json.dumps(valid_data), encoding="utf-8")
            original_contents = path.read_text(encoding="utf-8")

            with (
                mock.patch.object(runtime_handler, "_write_weekly_runtime") as write_mock,
                mock.patch.object(
                    builtins, "open", side_effect=PermissionError("Permission denied")
                ),
            ):
                with self.assertRaises(PermissionError):
                    runtime_handler.load_weekly_runtime(str(path))

            write_mock.assert_not_called()
            self.assertEqual(path.read_text(encoding="utf-8"), original_contents)
