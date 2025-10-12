# tests/test_version.py
import importlib
from pathlib import Path

from packaging.version import InvalidVersion, Version

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:
    import tomli as tomllib  # Python 3.10

MODULE_NAME = "pydlt_wire"


def _assert_pep440(value: str, label: str) -> None:
    try:
        Version(value)  # parsable according to PEP 440 = OK
    except InvalidVersion as e:
        raise AssertionError(f"{label} is not PEP 440-compliant: {value!r}") from e


def test_module_version_matches_pyproject():
    # 1) __version__ from module
    mod = importlib.import_module(MODULE_NAME)
    assert hasattr(mod, "__version__"), "Module must define __version__"
    module_version = mod.__version__

    # 2) version from pyproject.toml
    pyproject = Path(__file__).resolve().parents[2] / "pyproject.toml"
    data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    project = data.get("project", {})
    expected = project.get("version")

    _assert_pep440(module_version, "module __version__")
    _assert_pep440(expected, "pyproject version")

    assert expected, "project.version is not set in pyproject.toml"
    assert (
        module_version == expected
    ), f"Module __version__ ({module_version}) != pyproject version ({expected})"
