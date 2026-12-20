import importlib
import os
import sys
import unittest

import win32api


class TestImportAll(unittest.TestCase):
    def test_import_all(self):
        """Import every compiled module installed next to win32api.

        On free-threaded Python, pytest-run-parallel also fails if importing one enables the GIL.
        """
        # Some hacks for import order - dde depends on win32ui
        try:
            import win32ui
        except ImportError:
            pass  # 'what-ev-a....'

        # handle `modname.cp310-win_amd64.pyd` etc
        is_debug = os.path.basename(win32api.__file__).split(".")[0].endswith("_d")
        names = []
        for filename in os.listdir(os.path.dirname(win32api.__file__)):
            base, ext = os.path.splitext(filename)
            base = base.split(".")[0]
            if (
                ext == ".pyd"
                and filename != "_winxptheme.pyd"
                and is_debug == base.endswith("_d")
            ):
                # Debug builds are still imported without the suffix
                names.append(base.removesuffix("_d") if is_debug else base)
        self.assertIn("win32api", names)

        for name in names:
            try:
                importlib.import_module(name)
            except BaseException:
                print("FAILED to import", name, file=sys.stderr)
                raise


if __name__ == "__main__":
    unittest.main()
