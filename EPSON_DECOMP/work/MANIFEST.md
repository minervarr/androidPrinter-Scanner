# MANIFEST: provenance

| Artifact | Path | sha256 | Notes |
|---|---|---|---|
| L365 Windows package | ../../binariesAndMore/L365_Win_Package_1.1APS_GM.exe | 213c9a6801f567e026143dbe6d3acf9d8a9358bc0085104d8e3f4fc2b43b92d9 | 134,633,760 bytes, PE32 x86, self-extractor (150 `MSCF`, 964 `PK` signatures) |

## Tools
- cabextract 1.11, UnZip 6.00, Python 3.14.10 (system). REA (`../../../rea`) `inspect_pe_overlay` (evidence ev_e4390520...). Ghidra/JDK21 under `../../gshock/GSHOCK_DECOMP/work/tools/` (not used yet).

## Extraction (2026-12-02), observed
Outer layer: PE32 x86 **WinZip Self-Extractor**; section `_winzip_` at 233472, 134393856 bytes, then 6432-byte Authenticode table at 134627328. The payload is a plain ZIP: 964 entries = 808 files + 156 dirs.
1. `tools/extract_zip.sh <exe> extracted/zip` -> 808 files, 178 MB. Hashes: `extracted/INVENTORY.sha256`.
2. `tools/extract_inner_cabs.sh extracted/zip extracted/cab extracted/cab_failures.log` -> 314 MSCF files (all `*_` and `*.cab`), 0 failures, 961 files. Hashes: `extracted/INVENTORY_cab.sha256` (paths relative to `extracted/cab`).
Exe sha256 re-verified unchanged after extraction. Nothing was executed.
Not yet unpacked: MSI files (EEM.msi, DownloadNavigator Setup.msi, EpsonNetPrint Setupx86/x64.msi) and `.dat`/`.sif` resources.
The earlier "150 MSCF / 964 PK" raw signature counts were not reconciled byte-for-byte: 964 PK matches the ZIP entry count, but 150 MSCF is below the 314 inner CABs found, so those were raw-scan counts only.

## Ghidra 12.2 (project-local)
`tools/ghidra_12.2.zip` from the official GitHub release `Ghidra_12.2_build`, sha256 2c2cd776db3c1f6a097ba418922378ac3649cadd5e844a6f5f088ae628a7be67 (matches the release notes). Unzipped to `tools/ghidra_12.2_PUBLIC`. Reason: REA requires >=12.2; the gshock install is 12.1.4 and is untouched.
JDK 25 (system, pacman jdk25-openjdk 25.0.5.1) used as JAVA_HOME for REA MCP since Ghidra 12.2 requires JDK>=25.
