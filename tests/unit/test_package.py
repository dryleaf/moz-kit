# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Smoke tests for top-level package metadata and zero dependency imports."""

import subprocess
import sys

import mozkit


def test_version() -> None:
    """Expose the expected v0.1.0 package version."""
    assert mozkit.__version__ == "0.1.0"


def test_no_optional_third_party_imports() -> None:
    """Importing mozkit must not load optional third-party dependencies."""
    script = (
        "import sys, mozkit; "
        "loaded = [name for name in ('pydantic', 'httpx2') if name in sys.modules]; "
        "assert not loaded, f'Unexpected imports: {loaded}'"
    )
    result = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
