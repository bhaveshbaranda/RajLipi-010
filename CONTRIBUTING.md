# Contributing to RajLipi 010

Contributions to independently developed code and documentation are welcome under the project's MIT license.

## Report an issue

- Font version and software/OS where the issue occurs.
- Exact Unicode text, not just a screenshot.
- Expected and actual rendering.
- Font size and zoom (if relevant).
- A screenshot may be attached if it contains no private/official records.

Please do not attach third-party font binaries, confidential government documents, or copyrighted outlines.

## Submit a change

1. Describe the problem and regression case.
2. Keep Unicode character semantics distinct from glyph appearance.
3. Preserve source rights notices. Do not embed third-party outlines or font binaries in the repository.
4. Run `python -m py_compile build.py audit.py raj_hb.py verify.py`.
5. If using an authorized local source, run the structural verification and regression audit.
6. Document results and limitations in the pull request.

New font-artwork contributions must state their provenance and license; font-artwork contributions should not be merged until the font license status is resolved.
