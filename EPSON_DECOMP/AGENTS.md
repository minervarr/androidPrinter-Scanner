# EPSON_DECOMP: vendor evidence, not the product

Read-only analysis of `../binariesAndMore/L365_Win_Package_1.1APS_GM.exe`
(sha256 213c9a6801f567e026143dbe6d3acf9d8a9358bc0085104d8e3f4fc2b43b92d9).
The clean-room product is `../epsonctl/`; nothing here is compiled into it.

- Never modify, repack or "clean up" the original exe or anything in `work/extracted/`.
- `work/extracted/` is regenerable (see `work/MANIFEST.md`) and git-ignored.
- `work/analysis/` per-component notes with REA Evidence IDs.
- `work/protocol/` claim ledger. Keep observed, derived and inferred separate; unknown stays unknown.
- `work/evidence/` REA bundles, captures (future, from the real printer).
- `work/tools/` user-local analysis tools; not on PATH.
- No hardware has been available yet. Results are "static-derived, unvalidated" until a capture says otherwise.
