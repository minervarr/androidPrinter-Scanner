# EpsonPrinter workspace

- `binariesAndMore/` original Epson L365 Windows package. Never modify; git-ignored.
- `EPSON_DECOMP/` read-only vendor evidence and analysis (see its AGENTS.md).
- `epsonctl/` clean-room cross-platform product, its own git repo (read its AGENTS.md).
- `docs/ROADMAP.md` living roadmap; refactor it as findings change the plan.

Use `git_wrapper` instead of plain git. REA (`../rea`) is the analysis tool; follow
`../AGENTS.md` and `../../AGENTS.md` for toolchain. Do not run hardware, install or
release actions without explicit approval.
