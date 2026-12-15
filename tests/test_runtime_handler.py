import builtins
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from utils import runtime_handler


class StopLoop(Exception):
    pass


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

    def test_invalid_utf8_is_recreated_with_defaults(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "weekly_runtime.json"
            path.write_bytes(b"\xff\xfe garbage")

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
                mock.patch.object(
                    runtime_handler, "_write_weekly_runtime"
                ) as write_mock,
                mock.patch.object(
                    builtins, "open", side_effect=PermissionError("Permission denied")
                ),
            ):
                with self.assertRaises(PermissionError):
                    runtime_handler.load_weekly_runtime(str(path))

            write_mock.assert_not_called()
            self.assertEqual(path.read_text(encoding="utf-8"), original_contents)

    def test_directory_path_propagates_os_error(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            with self.assertRaises(OSError):
                runtime_handler.load_weekly_runtime(tmp_dir)

    def test_missing_file_returns_defaults_when_recreate_write_fails(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "weekly_runtime.json"

            with mock.patch.object(
                runtime_handler.tempfile,
                "NamedTemporaryFile",
                side_effect=PermissionError("Permission denied"),
            ):
                result = runtime_handler.load_weekly_runtime(str(path))

            self.assertEqual(result, runtime_handler.DEFAULT_WEEKLY_RUNTIME)
            self.assertFalse(path.exists())


class WriteWeeklyRuntimeTests(unittest.TestCase):
    def test_successful_write_returns_true(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "weekly_runtime.json"
            data = copy.deepcopy(runtime_handler.DEFAULT_WEEKLY_RUNTIME)
            data["0"] = [100, 200]

            result = runtime_handler._write_weekly_runtime(data, str(path))

            self.assertIs(result, True)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), data)

    def test_replace_failure_returns_false_and_keeps_original(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "weekly_runtime.json"
            original = json.dumps({"0": [1, 2]})
            path.write_text(original, encoding="utf-8")

            with mock.patch.object(
                runtime_handler.os,
                "replace",
                side_effect=PermissionError("Permission denied"),
            ):
                result = runtime_handler._write_weekly_runtime(
                    dict(runtime_handler.DEFAULT_WEEKLY_RUNTIME), str(path)
                )

            self.assertIs(result, False)
            self.assertEqual(path.read_text(encoding="utf-8"), original)
            self.assertEqual([p.name for p in Path(tmp_dir).iterdir()], [path.name])

    def test_temp_cleanup_failure_still_returns_false(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "weekly_runtime.json"
            path.write_text("{}", encoding="utf-8")

            with (
                mock.patch.object(
                    runtime_handler.os,
                    "replace",
                    side_effect=PermissionError("Permission denied"),
                ),
                mock.patch.object(
                    runtime_handler.os,
                    "remove",
                    side_effect=PermissionError("Permission denied"),
                ),
            ):
                result = runtime_handler._write_weekly_runtime(
                    dict(runtime_handler.DEFAULT_WEEKLY_RUNTIME), str(path)
                )

            self.assertIs(result, False)
            self.assertEqual(path.read_text(encoding="utf-8"), "{}")

    def test_temp_creation_failure_returns_false(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "weekly_runtime.json"

            with mock.patch.object(
                runtime_handler.tempfile,
                "NamedTemporaryFile",
                side_effect=PermissionError("Permission denied"),
            ):
                result = runtime_handler._write_weekly_runtime(
                    dict(runtime_handler.DEFAULT_WEEKLY_RUNTIME), str(path)
                )

            self.assertIs(result, False)
            self.assertFalse(path.exists())


class RuntimeLoopTests(unittest.TestCase):
    def test_handle_loop_retries_after_read_error(self):
        defaults = copy.deepcopy(runtime_handler.DEFAULT_WEEKLY_RUNTIME)
        load_mock = mock.Mock(
            side_effect=[PermissionError("locked"), defaults, StopLoop()]
        )
        loop = runtime_handler.handle_weekly_runtime.__wrapped__

        with (
            mock.patch.object(runtime_handler, "load_weekly_runtime", load_mock),
            mock.patch.object(
                runtime_handler, "_write_weekly_runtime", return_value=True
            ) as write_mock,
            mock.patch.object(runtime_handler.time, "sleep", return_value=None),
        ):
            with self.assertRaises(StopLoop):
                loop("unused.json")

        self.assertEqual(load_mock.call_count, 3)
        write_mock.assert_called_once()

    def test_start_loop_starts_thread_after_read_error(self):
        start_loop = runtime_handler.start_runtime_loop.__wrapped__

        with (
            mock.patch.object(
                runtime_handler,
                "load_weekly_runtime",
                side_effect=PermissionError("locked"),
            ),
            mock.patch.object(runtime_handler.threading, "Thread") as thread_mock,
        ):
            start_loop("unused.json")

        thread_mock.assert_called_once()
        self.assertEqual(
            thread_mock.call_args.kwargs["target"],
            runtime_handler.handle_weekly_runtime,
        )
        thread_mock.return_value.start.assert_called_once()


if __name__ == "__main__":
    unittest.main()
