"""Copy original license/notice texts from the exact release source archives."""

import sys
import tarfile
from pathlib import Path


def collect(sources: Path, licenses: Path) -> None:
    for prefix in ("Python-", "nuitka-", "pyswisseph-"):
        archives = list(sources.glob(prefix + "*.tar.*"))
        if len(archives) != 1:
            raise SystemExit(f"Expected one archive for {prefix}: {archives}")
        archive = archives[0]
        seen = set()
        with tarfile.open(archive) as tar:
            for member in tar.getmembers():
                parts = Path(member.name).parts
                if not member.isfile() or len(parts) < 2:
                    continue
                if not parts[-1].upper().startswith(("LICENSE", "COPYING", "NOTICE")):
                    continue
                # Avoid pulling unrelated test fixture texts into the bundle.
                if any(p.lower() in {"tests", "test", "testdata"} for p in parts[1:-1]):
                    continue
                if member.size > 2_000_000:
                    continue
                stream = tar.extractfile(member)
                assert stream is not None
                out = licenses / prefix.rstrip("-") / Path(*parts[1:])
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(stream.read())
                seen.add(parts[-1].upper())
        if not seen:
            raise SystemExit(f"No license text found in {archive.name}")
        if prefix == "nuitka-" and "LICENSE-RUNTIME.TXT" not in seen:
            raise SystemExit("Missing Nuitka runtime exception; do not publish.")


if __name__ == "__main__":
    collect(Path(sys.argv[1]), Path(sys.argv[2]))
