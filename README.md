# RajLipi 010

**कृति देव की परिचित बनावट, यूनिकोड की सुविधा।**

RajLipi 010 is a community-oriented Unicode Hindi font engineering project. The goal is to preserve the familiar appearance of Kruti Dev 010 while enabling real Unicode Devanagari shaping and interoperability.

**Development version:** 0.3.1 · **Installed family:** RajLipi 010

## Download Windows Setup 1.1

[**⬇ Download RajLipi 010 Setup for Windows (64-bit)**](https://github.com/bhaveshbaranda/RajLipi-010/actions/runs/52562595995/artifacts/18161187855) · 21.9 MB

Extract the ZIP and run `RajLipi_010_Setup.exe`. The modern installer detects a compatible installed Kruti Dev 010 source font, verifies it, and creates the RajLipi 010 evaluation font locally. Windows build and automated UI tests passed.

GitHub sign-in is required for the Actions download; this build artifact is retained for 90 days. A lawfully obtained source font and permission for modification are required. No Kruti Dev or generated RajLipi font binary is bundled. [Installation guide](Installer_README.md) · [Build report](https://github.com/bhaveshbaranda/RajLipi-010/actions/runs/52562595995)

## Open-source scope

The independently developed build scripts, regression tests and project documentation in this repository are licensed under the MIT License. This repository intentionally includes no third-party font files, outlines, embedded fonts or generated TTF binaries. The MIT license does **not** grant rights in Kruti Dev 010 or its derivative font outputs. See [Font license status](FONT-LICENSE-STATUS.md).

The goal for an eventual independently distributable font release is the SIL Open Font License 1.1 (OFL), subject to verification of rights in every incorporated font component.

## Features

- Unicode Devanagari mapping, GSUB/GPOS/GDEF shaping.
- Old and modern Indic layout support.
- Original-source glyph geometry and vertical metrics retained in the generated local evaluation font.
- Half forms, reph, rakar, common conjuncts, nukta and marks.
- ASCII pipe has the same visible glyph as the Hindi danda; its underlying codepoint remains U+007C.
- Common Hindi proofreading test text in [docs/Word_Test_Hindi.txt](docs/Word_Test_Hindi.txt).

## Build locally

Python 3 and fontTools are required. A compatible, lawfully obtained source font with authorization for the intended modification is required; it is **not** distributed here.

```sh
python -m pip install -r requirements.txt
mkdir dist
python build.py /path/to/authorized-source.ttf dist/RajLipi_010.ttf
python verify.py /path/to/authorized-source.ttf dist/RajLipi_010.ttf
```

For the automated old/new Indic regression suite, install the HarfBuzz shared library on your system, then run:

```sh
python audit.py dist/RajLipi_010.ttf
```

The audit is tested on Linux. A Windows build can use the Python build and verification commands; the audit additionally requires a discoverable HarfBuzz shared library.

## Existing evaluation results

- 5,831 defined structural shaping cases: no missing glyphs or old/new Indic mode mismatches.
- 198 original glyph outlines, original advance widths and line metrics verified.
- 19 selected side-by-side specimens: maximum measured width difference 0.063 pixel at 16 pt, 216 DPI.
- Windows MS Word: earlier v0.2 reported successful by the first tester. Later versions require their own Windows acceptance tests.

The evaluation does not demonstrate complete Unicode coverage or guarantee perfect rendering of every possible cluster. Some uncommon symbols, Sanskrit/Vedic extensions, Latin letters, ₹ and % are not natively supported in the current derived test font.

## Contribute

See [CONTRIBUTING.md](CONTRIBUTING.md), [release policy](RELEASE.md) and the [test results](docs/Audit_Results.txt).

RajLipi is an independent project, not a font officially endorsed by the Government of Rajasthan.
