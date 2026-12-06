"""Retry and preservation checks for the Windows reference VU table preparer."""

import importlib.util
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest import mock


SCRIPT = Path(__file__).resolve().parents[2] / "tools/windows-reference60/prepare_vu.py"
SPEC = importlib.util.spec_from_file_location("reference60_prepare_vu", SCRIPT)
prepare_vu = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(prepare_vu)


class PrepareVuRetryTests(unittest.TestCase):
    def test_incomplete_output_is_preserved_after_successful_retry(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            repository = root / "repository"
            (repository / "docs/inputs").mkdir(parents=True)
            output = root / "tables"
            output.mkdir()
            (output / "local-note.txt").write_text("keep this", encoding="utf-8")
            elf = root / "game.elf"
            elf.write_bytes(b"stub")
            recompiler = root / "recompiler"
            recompiler.touch()

            def read_json(path):
                if path.name == "slice408-pcsx2.json":
                    return {
                        "vu0_aot": {"entry_list_sha256": "pin"},
                        "vu1_aot": {"entry_list_sha256": "pin"},
                    }
                if path.name == "usa-v2.00-native.json":
                    return {"native_elf_sha256": "pin"}
                return {"blob_sha256": "pin", "tail_hex": "", "image": {"sha256": "pin"}}

            def run_generator(command, check):
                self.assertTrue(check)
                if "build" in command:
                    target = Path(command[command.index("--out") + 1])
                    (target / "vu0_image.bin").write_bytes(b"image")
                elif "entries" in command:
                    target = Path(command[command.index("--out") + 1])
                    target.write_text("entries", encoding="utf-8")
                elif Path(command[0]) == recompiler:
                    Path(command[-1]).mkdir()

            image_module = types.ModuleType("vu1_image")
            image_module.BLOB_BYTES = 1
            image_module.ELF_OFFSET = 0
            image_module.decrypt_blob = lambda data: data
            with (mock.patch.object(prepare_vu, "read_json", side_effect=read_json),
                  mock.patch.object(prepare_vu, "require_digest"),
                  mock.patch.object(prepare_vu, "verify_tables", side_effect=[ValueError("incomplete"), None]),
                  mock.patch.object(prepare_vu.subprocess, "run", side_effect=run_generator),
                  mock.patch.dict(sys.modules, {"vu1_image": image_module})):
                prepare_vu.prepare(output, repository, elf, recompiler)

            self.assertTrue((output / "vu1-image/vu1_image.bin").is_file())
            preserved = list(root.glob("tables.preserved-*"))
            self.assertEqual(len(preserved), 1)
            self.assertEqual((preserved[0] / "local-note.txt").read_text(encoding="utf-8"), "keep this")

    def test_failed_promotion_restores_existing_output(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            output = root / "tables"
            output.mkdir()
            (output / "local-note.txt").write_text("keep this", encoding="utf-8")
            stage = root / "stage"
            stage.mkdir()
            original_rename = Path.rename

            def fail_stage_promotion(path, target):
                if path == stage:
                    raise OSError("promotion failed")
                return original_rename(path, target)

            with mock.patch.object(Path, "rename", fail_stage_promotion):
                with self.assertRaisesRegex(OSError, "promotion failed"):
                    prepare_vu.publish_tables(stage, output)

            self.assertEqual((output / "local-note.txt").read_text(encoding="utf-8"), "keep this")
            self.assertTrue(stage.is_dir())
            self.assertEqual(list(root.glob("tables.preserved-*")), [])


if __name__ == "__main__":
    unittest.main()
