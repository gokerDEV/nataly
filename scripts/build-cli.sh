#!/usr/bin/env bash
# Build on the target OS/architecture in an isolated CPython environment.
set -euo pipefail
cd "$(dirname "$0")/.."
version="$(python -c 'import tomllib; print(tomllib.load(open("pyproject.toml","rb"))["project"]["version"])')"
os="$(uname -s | tr '[:upper:]' '[:lower:]')"
arch="$(uname -m)"
name="nataly-$version-$os-$arch"
mkdir -p release build/standalone-sources build/nuitka
sources="$(pwd)/build/standalone-sources"
python -m pip download --require-hashes --no-deps --no-binary=:all: \
    -r scripts/standalone-sources.txt -d "$sources"
# Build the actual Swiss extension and compiler from the archived sources.
python -m pip install "$sources"/pyswisseph-*.tar.gz "$sources"/nuitka-*.tar.gz
python -m pip install --no-deps .
python_version="$(python -c 'import platform; print(platform.python_version())')"
curl --fail --location --retry 3 \
    "https://www.python.org/ftp/python/$python_version/Python-$python_version.tar.xz" \
    --output "$sources/Python-$python_version.tar.xz"

python -m nuitka --mode=standalone --assume-yes-for-downloads \
    --output-dir=build/nuitka --output-filename=nataly-cli \
    --include-data-dir=nataly/ephe=nataly/ephe \
    --report=build/nuitka/compilation-report.xml \
    scripts/nataly_entry.py

bundle="build/cli-dist/nataly"
mkdir -p build/cli-dist
rm -rf "$bundle"
# Keep the internal binary and its nataly/ephe directory separate from the
# public command. The wrapper is also used by Homebrew and Debian.
dist_dirs=(build/nuitka/*.dist)
[[ ${#dist_dirs[@]} -eq 1 && -d "${dist_dirs[0]}" ]]
mkdir -p "$bundle"
mv "${dist_dirs[0]}" "$bundle/runtime"
test -x "$bundle/runtime/nataly-cli"
cat > "$bundle/nataly" <<'EOF'
#!/bin/sh
set -eu
bundle_dir="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
exec "$bundle_dir/runtime/nataly-cli" "$@"
EOF
chmod 755 "$bundle/nataly"
mkdir -p "$bundle/licenses"
cp LICENSE "$bundle/licenses/Nataly-AGPL-3.0.txt"
cp nataly/ephe/NOTICE "$bundle/licenses/Swiss-Ephemeris-NOTICE.txt"
cp docs/LICENSING.md "$bundle/LICENSING.md"
cp README.md "$bundle/README.md"
python scripts/collect-source-notices.py "$sources" "$bundle/licenses"
# Capture notices for the extra shared libraries actually copied by Nuitka.
# System libraries that remain outside the distribution are not copied here.
native_notices="$bundle/licenses/native"
mkdir -p "$native_notices"
if [[ "$os" == linux ]]; then
    for pair in 'libcrypto.so.3:libssl3' 'libssl.so.3:libssl3' \
        'libbz2.so.1.0:libbz2-1.0' 'liblzma.so.5:liblzma5' \
        'libsqlite3.so.0:libsqlite3-0'; do
        library="${pair%%:*}"
        package="${pair#*:}"
        if [[ -f "$bundle/runtime/$library" ]]; then
            cp -L "/usr/share/doc/$package/copyright" "$native_notices/$package.copyright"
            dpkg-query -W -f='${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\n' \
                "$package" >> "$native_notices/UBUNTU-PACKAGES.txt"
        fi
    done
    # Debian copyright files can refer to the common system license texts.
    cp -RL /usr/share/common-licenses "$native_notices/common-licenses"
elif [[ "$os" == darwin && -f "$bundle/runtime/libcrypto.3.dylib" ]]; then
    openssl_version="$(strings "$bundle/runtime/libcrypto.3.dylib" | \
        sed -nE 's/^OpenSSL ([0-9]+\.[0-9]+\.[0-9]+) .*/\1/p' | sort -u)"
    [[ "$openssl_version" =~ ^3\.[0-9]+\.[0-9]+$ ]]
    openssl_source="$sources/openssl-$openssl_version.tar.gz"
    curl --fail --location --retry 3 \
        "https://github.com/openssl/openssl/archive/refs/tags/openssl-$openssl_version.tar.gz" \
        --output "$openssl_source"
    tar -xOf "$openssl_source" "openssl-openssl-$openssl_version/LICENSE.txt" \
        > "$native_notices/OpenSSL-$openssl_version-LICENSE.txt"
    test -s "$native_notices/OpenSSL-$openssl_version-LICENSE.txt"
fi
# Stop on a native library that is not covered by the reviewed inventory.
for library in "$bundle/runtime/"lib*.so* "$bundle/runtime/"lib*.dylib; do
    [[ -f "$library" ]] || continue
    case "$(basename "$library")" in
        libpython3.12.so.1.0|libcrypto.so.3|libssl.so.3|libbz2.so.1.0|liblzma.so.5|libsqlite3.so.0|libcrypto.3.dylib|libssl.3.dylib) ;;
        *) echo "Unreviewed bundled library: $library" >&2; exit 1 ;;
    esac
done
python -m pip freeze > "$bundle/BUILD-REQUIREMENTS.txt"
python -VV > "$bundle/PYTHON-BUILD.txt"
python -m nuitka --version >> "$bundle/PYTHON-BUILD.txt"
python -m sysconfig >> "$bundle/PYTHON-BUILD.txt"
cp build/nuitka/compilation-report.xml "$bundle/COMPILATION-REPORT.xml"
{
    echo "Bundled files and dynamic library references:"
    find "$bundle" -type f -print | sort
    if [[ "$os" == linux ]]; then
        find "$bundle" -type f \( -name '*.so*' -o -name nataly-cli \) -print0 |
            while IFS= read -r -d '' f; do echo "=== $f"; ldd "$f" || true; done
    else
        find "$bundle" -type f \( -name '*.so' -o -name '*.dylib' -o -name nataly-cli \) -print0 |
            while IFS= read -r -d '' f; do echo "=== $f"; otool -L "$f" || true; done
    fi
} > "$bundle/NATIVE-LIBRARIES.txt"
cat > "$bundle/SOURCE.txt" <<EOF
Nataly $version — AGPL-3.0-or-later
Corresponding Nataly source: nataly-$version.tar.gz
Compiler and runtime source archive: $name-sources.tar.gz
Both are offered alongside this binary at no additional charge:
https://github.com/gokerDEV/nataly/releases/tag/v$version
Build instructions: docs/DISTRIBUTION.md in the source archive.
See licenses/, NATIVE-LIBRARIES.txt and LICENSING.md.
EOF
cp "$bundle/"{BUILD-REQUIREMENTS.txt,PYTHON-BUILD.txt,COMPILATION-REPORT.xml,NATIVE-LIBRARIES.txt} "$sources/"
cp -R "$bundle/licenses" "$sources/licenses"
# Keep the evidence available for the exact candidate review.
tar -czf "release/$name-sources.tar.gz" -C "$sources" .
# Test from outside the source tree and on the bundled runtime.
executable="$(pwd)/$bundle/nataly"
(cd /tmp && "$executable" --version)
(cd /tmp && "$executable" chart --datetime 1990-02-27T07:15Z --lat 38.42 --lon 27.15) \
    | python -c 'import json,sys; x=json.load(sys.stdin); assert len(x["data"]["bodies"]) == 23; assert not x["data"]["missing_bodies"]'
(cd /tmp && "$executable" timezone --datetime 1990-02-27T09:15 --timezone Europe/Istanbul) \
    | python -c 'import json,sys; assert json.load(sys.stdin)["data"]["offset_seconds"] == 7200'
tar -czf "release/$name.tar.gz" -C build/cli-dist nataly
if [[ "$os" == linux ]] && command -v dpkg-deb >/dev/null; then
    debarch="$(dpkg --print-architecture)"
    root="build/deb-$debarch"
    rm -rf "$root"
    mkdir -p "$root/DEBIAN" "$root/opt" "$root/usr/bin" "$root/usr/share/doc/nataly"
    cp -R "$bundle" "$root/opt/nataly"
    printf '#!/bin/sh\nexec /opt/nataly/nataly "$@"\n' > "$root/usr/bin/nataly"
    chmod 755 "$root/usr/bin/nataly"
    cp docs/LICENSING.md "$root/usr/share/doc/nataly/copyright"
    cp "$bundle/SOURCE.txt" "$root/usr/share/doc/nataly/SOURCE.txt"
    cat > "$root/DEBIAN/control" <<EOF
Package: nataly
Version: $version
Architecture: $debarch
Maintainer: Nataly <goker@goker.dev>
Depends: libc6 (>= 2.35), tzdata, ca-certificates
Section: science
Priority: optional
Description: Nataly standalone astronomical chart command line tool
EOF
    dpkg-deb --root-owner-group --build "$root" "release/nataly-${version}_${debarch}.deb"
    dpkg-deb --info "release/nataly-${version}_${debarch}.deb"
fi
