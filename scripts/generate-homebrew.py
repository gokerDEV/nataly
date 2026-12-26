"""Generate a versioned custom-tap formula from the reviewed standalone archives."""

import hashlib
import sys
from pathlib import Path


def generate(version: str, assets: Path) -> str:
    lines = [
        "class Nataly < Formula",
        '  desc "Astronomical chart calculation toolkit and command line interface"',
        '  homepage "https://github.com/gokerDEV/nataly"',
        f'  version "{version}"',
        '  license "AGPL-3.0-or-later"',
        "",
    ]
    for platform, os_name, arm_arch in (
        ("macos", "darwin", "arm64"), ("linux", "linux", "aarch64")
    ):
        lines.append(f"  on_{platform} do")
        for cpu, arch in (("arm", arm_arch), ("intel", "x86_64")):
            name = f"nataly-{version}-{os_name}-{arch}.tar.gz"
            checksum = hashlib.sha256((assets / name).read_bytes()).hexdigest()
            url = f"https://github.com/gokerDEV/nataly/releases/download/v{version}/{name}"
            lines.extend([
                f"    on_{cpu} do", f'      url "{url}"', f'      sha256 "{checksum}"', "    end"
            ])
        lines.extend(["  end", ""])
    lines.extend([
        "  def install",
        '    libexec.install Dir["*"]',
        '    bin.write_exec_script libexec/"nataly"',
        "  end",
        "",
        "  test do",
        '    assert_match version.to_s, shell_output("#{bin}/nataly --version")',
        "  end",
        "end",
        "",
    ])
    return "\n".join(lines)


if __name__ == "__main__":
    print(generate(sys.argv[1], Path(sys.argv[2])), end="")
