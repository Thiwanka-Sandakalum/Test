from __future__ import annotations

import logging
import os
import re
import stat
import sys
import tempfile
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


class VersionUpdateError(Exception):
    """Raised when a version file can't be updated as expected."""


_VERSION_TARGETS: dict[str, re.Pattern[str]] = {
    "SConstruct": re.compile(r"(\bpoint\s*=\s*)\d+"),
    "VERSION": re.compile(r"(\bADLMSDK_VERSION_POINT\s*=\s*)\d+"),
}


def _replace_in_file(path: Path, pattern: re.Pattern[str], build_num: str) -> None:
    if not path.is_file():
        raise VersionUpdateError(f"{path} does not exist or is not a file")

    mode = stat.S_IMODE(path.stat().st_mode)

    with open(path, "r", encoding="utf-8", newline="") as f:
        content = f.read()

    new_content, count = pattern.subn(rf"\g<1>{build_num}", content)
    if count == 0:
        raise VersionUpdateError(f"pattern {pattern.pattern!r} not found in {path}")

    fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as tmp_file:
            tmp_file.write(new_content)
        os.chmod(tmp_name, mode)
        os.replace(tmp_name, path) 
    except Exception:
        os.unlink(tmp_name)
        raise

    logger.info("%s: updated %d occurrence(s) to %s", path, count, build_num)


def update_build_version(source_path: Path, build_num: str) -> None:
    """Update the point version to `build_num` in SConstruct and VERSION."""
    src_dir = source_path / "develop" / "global" / "src"
    for filename, pattern in _VERSION_TARGETS.items():
        _replace_in_file(src_dir / filename, pattern, build_num)


def _required_env(name: str) -> str:
    try:
        return os.environ[name]
    except KeyError as exc:
        raise VersionUpdateError(f"required environment variable {name!r} is not set") from exc


def main() -> int:
    try:
        source_path = Path(_required_env("SourcePath"))
        build_num = _required_env("BuildNum")

        if not build_num.isdigit():
            raise VersionUpdateError(f"BuildNum must be a non-negative integer, got {build_num!r}")

        update_build_version(source_path, build_num)
    except VersionUpdateError as exc:
        logger.error("%s", exc)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
