# Licensing and binary distribution

Nataly is licensed under [AGPL-3.0-or-later](../LICENSE). This describes the
release policy, not legal advice or a guarantee that an unrelated service is
outside the scope of the AGPL.

## Components

| Component | Distribution/licensing policy |
| --- | --- |
| Nataly | AGPL-3.0-or-later; exact source, tests and build scripts accompany each release. |
| pyswisseph and Swiss Ephemeris | AGPL route; preserve the upstream license and [notice](../nataly/ephe/NOTICE), including the bundled Swiss Ephemeris data files. Standalone builds compile the pinned PyPI source distribution. |
| Nuitka Standard 4.1.2 | AGPL v3 with its runtime exception for compiled output; the original license and exception from the pinned source distribution accompany binaries. The exception does not override Nataly's or Swiss Ephemeris' license. |
| CPython 3.12 runtime | PSF license and incorporated third-party notices; retain the exact upstream license, record the Python build and supply its version-matched upstream source. Python is used without intentional source modifications. |
| Other native runtime dependencies | Inspect the Nuitka compilation report and native library inventory for every target. Add any required corresponding sources, license texts, copyright notices and build instructions before approving the candidate. System Libraries need not be redistributed solely because they are used. |
| OpenSSL 3, bzip2, liblzma, SQLite | Standalone builds additionally preserve the native Ubuntu package copyright files and source package/version metadata, or the matching OpenSSL upstream license and source archive on macOS. The build stops on an unexpected copied native library. |
| Timezone boundaries | Separate ODbL database installed by the user from a verified upstream archive; not embedded in binaries. Attribution and transformation code are retained. |

Authoritative references:

- [Swiss Ephemeris licensing information](https://www.astro.com/swisseph/swephinfo_e.htm)
- [pyswisseph 2.10.3.2 source distribution](https://pypi.org/project/pyswisseph/2.10.3.2/)
- [Nuitka 4.1.2 source distribution](https://pypi.org/project/Nuitka/4.1.2/)
- [Nuitka licensing and runtime exception](https://nuitka.net/pages/overview.html)
- [Python software licenses and incorporated components](https://docs.python.org/3/license.html)
- [GNU AGPL v3, including sections 6 and 13](https://www.gnu.org/licenses/agpl-3.0.html)
- [FSF GPL FAQ on aggregation and communication between programs](https://www.gnu.org/licenses/gpl-faq.html#MereAggregation)
- [Timezone Boundary Builder data license](https://github.com/evansiroky/timezone-boundary-builder)

## Distribution policy

Compilation or bundling does not remove software licenses. With the AGPL
distribution route, a paid Swiss Ephemeris Professional license is not required
merely to distribute compliant open-source Nataly binaries. Before distribution,
provide equivalent access to the Corresponding Source without further charge
under AGPL section 6; a reference to an unrelated or current upstream branch is
not a substitute for the actual version built.

The release contains the exact Nataly sdist, per-platform versioned source bundles
for pyswisseph and Nuitka, CPython source and build information, original license
texts, a compiler report, binary inventory and checksum list. The pinned Swiss
source archive contains the C implementation used by the Python binding.
Each executable archive and Debian package contains a SOURCE.txt pointing to
the matching release. PyPI also publishes the matching source distribution.

**A successful binary build is not a legal sign-off.** The candidate must be
reviewed before the publishing workflow is run. In particular, CPython binaries
provided by CI can include platform-specific patches or copied shared libraries:
compare the actual compiled bundle with its original packages and include
their version-matched license text, source and build material as necessary.
If anything is missing, update the release recipe and rebuild the candidate;
do not sign off on the incomplete archive. Preserve the corresponding source
assets alongside every binary for as long as the binary is offered.

## Independent web service

The CLI protocol is a standalone program: the caller sends JSON over stdin and
receives JSON over stdout, with its own executable, version and installation.
This is intended to allow the service to avoid importing Nataly or sharing its
address space. The exact legal scope also depends on semantics, interdependence,
distribution and network interaction. A process boundary is not a license
exception. Swiss Ephemeris licensing terms and AGPL section 13 must still be
considered in the service deployment. Seek qualified advice if the service
must remain proprietary. Do not claim that calling the CLI automatically makes
the caller free of AGPL obligations.
