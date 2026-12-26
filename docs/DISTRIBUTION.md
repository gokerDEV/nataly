# Installing and releasing Nataly

## Distribution channels

| Channel | Install method | Contents |
| --- | --- | --- |
| PyPI | `pip install nataly` or `pipx install nataly` | Python library, CLI entry point and Swiss Ephemeris data; requires supported Python and binding. |
| GitHub Releases | Native tar.gz for your OS/CPU | Nuitka standalone folder with CPython runtime, binding and data. |
| Homebrew | Custom tap hosted in this repository | Formula selects the matching GitHub tar.gz with SHA-256 verification. |
| Debian | `apt install ./nataly-VERSION_ARCH.deb` | Standalone folder under /opt/nataly and a launcher in /usr/bin. |

These commands apply after the matching release assets are published.
Use [GitHub Releases](https://github.com/gokerDEV/nataly/releases) to select
your version and verify `SHA256SUMS` before installing.

### PyPI

```sh
pip install nataly
# Alternatively, install the CLI in an isolated virtual environment:
pipx install nataly
nataly --version
```

### GitHub standalone

| OS | Architecture | Archive suffix |
| --- | --- | --- |
| macOS | Apple Silicon | darwin-arm64.tar.gz |
| macOS | Intel | darwin-x86_64.tar.gz |
| Linux | ARM64 | linux-aarch64.tar.gz |
| Linux | x86-64 | linux-x86_64.tar.gz |

Extract the entire archive into an installation directory and execute
`nataly/nataly`. Do not move the executable out of its folder: the runtime and
data are loaded from the bundled runtime/ directory beside the launcher. Linux packages target glibc 2.35 or newer;
the OS must provide timezone data and CA certificates for optional dataset
downloads. macOS builds are not notarized; use the PyPI/pipx alternative if
local security policy rejects them.

### Homebrew

This project uses a custom tap, not Homebrew Core. Once the publisher has
committed the release's generated formula:

```sh
brew tap gokerdev/nataly https://github.com/gokerDEV/nataly.git
brew install gokerdev/nataly/nataly
nataly --version
```

For upgrades use `brew update && brew upgrade gokerdev/nataly/nataly`.
The release job writes the checksummed formula into `Formula/nataly.rb`;
the GitHub release also contains a copy of that formula.

### Debian

Download the matching .deb from the GitHub release (amd64 or arm64).

```sh
sudo apt install ./nataly-0.4.0_amd64.deb
/usr/bin/nataly --version
/usr/bin/nataly info
```

This is a directly downloadable Debian package, not acceptance into the
official Debian archive or an APT repository. Upgrades use a newer .deb.
The package depends on glibc, tzdata and CA certificates.

### Timezone data

The geographical data is independent of the installation channel:

```sh
nataly timezone-data install
nataly timezone --datetime 1990-02-27T09:15 --lat 41.666 --lon 26.555 --timezone auto
```

Install as the actual service user, or set `NATALY_TIMEZONE_DATA` to a verified
shared database path readable by that user. A service can alternatively pass
an explicit IANA timezone without installing the geographical data.

## Building locally

Use a dedicated Python 3.12 virtual environment with a C compiler (GCC on Linux,
Xcode command-line tools on macOS), curl, and platform binary inspection tools.
Nuitka standalone mode keeps runtime files visible and avoids one-file
extraction overhead. The build script downloads hash-pinned source archives,
compiles the binding and CLI, records dependencies, creates matching source and
binary archives, and runs executable smoke tests.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
bash scripts/build-cli.sh
```

Each target is built on its own architecture. Cross-compilation is not assumed.
Build candidates can be found in `release/`. See [LICENSING.md](LICENSING.md)
for required source and notice review; the local build is not itself approved
for publication.

## Release workflow

1. Bump `pyproject.toml` and `nataly/__init__.py` together and update CHANGELOG.
2. Push the versioned source to main. Ordinary CI validates Python 3.10–3.13
   and checks the real timezone dataset.
3. Run **Python package** using the Actions **Run workflow** button on main.
   This builds four Nuitka candidates, two Debian packages and the PyPI
   wheel/sdist. Download the artifacts and retain the run ID.
4. Review all license texts, source archives, compiler reports, native library
   inventories and smoke tests for those exact artifacts. If a bundled native
   dependency needs additional source/notice material, update the recipe and
   rebuild. Do not publish an unreviewed build. Check the target OS installs
   including Homebrew and Debian when possible.
5. Confirm repository secret `PYPI_API_TOKEN` has access to Nataly. Run
   **Publish reviewed release** on main with the successful candidate run ID
   and the source review confirmation.
6. This publishes a GitHub release with the corresponding sources and SHA256SUMS
   at the candidate commit, uploads only the wheel and matching sdist to PyPI,
   and commits a checksummed Homebrew formula to main using the Actions token.
   Main must still point at the reviewed candidate commit; otherwise rebuild.
7. Verify the release assets, PyPI version, custom-tap installation, and Debian
   install. If a later publishing step fails, inspect the existing release and
   complete the failed channel manually rather than overwriting released bytes.

The two-stage flow prevents automatic publication of a binary whose
corresponding source and native library licenses have not been reviewed.
