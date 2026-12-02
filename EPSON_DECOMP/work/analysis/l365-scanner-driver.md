# L365 scanner driver set (`Driver/Scanner`), first pass

Source: `EPSON_DECOMP/work/extracted/cab/Driver/Scanner/Driver/` (753 files across language resources). Static only. Labels: observed / derived / unknown.

## Observed
| # | Claim | Evidence |
|---|-------|----------|
| 1 | `L365.cab/L365.ds` (sha256 80701e0b...a065, 413 procedures, 173 strings) is a TWAIN data-source **loader stub**, product "EPSON Scan" 4.0.1.0. It exports `DS_Entry`, loads `EsDSCl.dll` (`DS_Entry`, `DSCtl_Init`), reads `Software\EPSON\EPSON Scan\`, enumerates `*.idx`, and mentions `ESEmulator`, `Hardware File`, `ESSYS`, `Version.dat`. It contains no socket, USB or command code. | `list_strings` ev_94264fa4... |
| 2 | Model data files for the L365: `ES0116.idx` (index: name `L365`, group `L365_L366 Series`), `ES0116.idn` (display names "L365 Series", "EPSON L365/L366 Series"), `ES0116.hrd` (hardware record: "EPSON L365/L366 Series", `PID 08D2`, ICC profile `L365_R.ICC`), `ES0116.dti` (2,099 byte numeric table: resolution-like values 0x12c=300, 0x09c4a0..., 0xff-padded ranges). | hex dumps of the four files |
| 3 | The scanner stack is split across `EsCore.cab` (`EsDSCl.dll`, `esdevif.dll`, `esdevcl.dll`, `esscncl.dll`, `esimgctl.dll`, `EsciRes.dll` 3.5 MB, `Escndv.exe`, `Estwm.exe`, image codecs `epjpg/eptif/eppdf/...`), `EsNet.cab` (`IZENSTRMAPI.dll`, `esispd.dll`, `Escfg.exe`, `Estcfg.exe`), `ModUsd.cab` (WIA drivers `eswiaud.dll`, `esw2ud.dll`, ...), `ModExt.cab` (`ESDTR.dll`, `esdtr2.dll`). | file listing |

## Derived
- The USB product id for the L365/L366 is `08D2` (from the hardware record). The vendor id is not in these files; Epson's vendor id 0x04B8 is general knowledge, to be confirmed from `.inf` files in the printer driver set.
- The command protocol is in `esdevif.dll` / `esdevcl.dll` / `esscncl.dll` / `EsciRes.dll`, not in `L365.ds`. The name `EsciRes` suggests ESC/I (Epson Standard Code for Image scanners) command tables.

## Unknown / next
- Open `EsciRes.dll`, `esdevif.dll` and `esscncl.dll` in Ghidra; find the ESC/I command bytes, the network port (1865 is expected but unobserved), and the USB endpoint use.
- Decode the `.dti` table layout (probably scan area and resolution limits).
