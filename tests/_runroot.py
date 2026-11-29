"""Run-root hygiene for the qualification suites (M-next-2 backlog N-10, approved by the owner).

Each suite creates a `mkdtemp` run root under the sandbox in `setUpClass`. Before this, roots were never removed
(about 1.25 GiB per full regression). Now a class's `root` is removed after the class ran with **no** failure or
error. It is **kept** when any test failed or errored, when `setUpClass` itself failed (tearDownClass is then not
called), or when `PHYSLAB_KEEP_TEST_RUNS=1`, so evidence from failed runs is preserved.
"""
from __future__ import annotations

import os
import shutil


class RunRootCleanup:
    _root_failed = False

    def run(self, result=None):
        before = (len(result.failures) + len(result.errors)) if result is not None else 0
        outcome = super().run(result)
        if result is not None and len(result.failures) + len(result.errors) > before:
            type(self)._root_failed = True
        return outcome

    @classmethod
    def tearDownClass(cls):
        root = getattr(cls, "root", None)
        if root is not None and not cls._root_failed and os.environ.get("PHYSLAB_KEEP_TEST_RUNS") != "1":
            shutil.rmtree(root, ignore_errors=True)
        super().tearDownClass()
