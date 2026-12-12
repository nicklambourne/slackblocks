"""Compiler probes must use the local library, never a same-version install."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from local_library import package_flags


class LocalLibraryTests(unittest.TestCase):
    def test_exact_units_and_reject_wrong_checkout(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "build/cache").mkdir(parents=True)
            library = {"id": "local-library", "pkg-name": "slackblocks", "style": "local",
                       "component-name": "lib", "pkg-src": {"path": str(root)}, "depends": ["exact-aeson"]}
            plan = {"install-plan": [library, {"id": "exact-aeson", "pkg-name": "aeson"}]}
            path = root / "build/cache/plan.json"
            path.write_text(json.dumps(plan))
            with patch("local_library.subprocess.run") as run:
                self.assertEqual(package_flags(root, "build"), ["-hide-package", "slackblocks",
                                 "-hide-package", "aeson", "-package-id", "local-library",
                                 "-package-id", "exact-aeson"])
                self.assertTrue(run.call_args.kwargs["check"])
                library["pkg-src"]["path"] = str(root / "other-checkout")
                path.write_text(json.dumps(plan))
                with self.assertRaises(ValueError):
                    package_flags(root, "build")
                library["pkg-src"]["path"] = str(root)
                plan["install-plan"].append(library)
                path.write_text(json.dumps(plan))
                with self.assertRaises(ValueError):
                    package_flags(root, "build")


if __name__ == "__main__":
    unittest.main()
