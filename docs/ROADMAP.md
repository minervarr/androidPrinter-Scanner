# CUPS DRIVER + ARCH PACKAGE (2026-12-03, session 7)
`epsonctl/cups/` (filter, backend, PPD generator) and `epsonctl/packaging/arch/PKGBUILD` build `epsonctl-0.2.0-1-x86_64.pkg.tar.zst` (`makepkg -f`, no sudo). Verified offline only: `cupstestppd` PASS, filter == CLI bytes on the same raster, backend list runs. NOT done: install (needs sudo: `pacman -U`, `systemctl enable --now cups`), live queue test, multi-page back-to-back jobs on one connection (unvalidated), license field in PKGBUILD, GUI package, SANE scan backend. Live test page needs the owner's yes.

# DECOMPILATION CLOSED (2026-12-03, session 7)
Static analysis of the Windows package is finished: print (ESC/P-R) and scan (ESC/I over TCP 1865) both work on the real printer. Remaining unknowns (see the handoff below, items 4-5) need the printer, not more decompilation. Deliverable: the unified CLI `epsonctl` (`epsonctl/cli/epsonctl.c`: discover, status, print PDF/images, scan to png/jpg/pdf/ppm, papers). Built and offline-tested (18/18 core tests; print output byte-identical to `epsonctl-print` apart from the job timestamp; multi-page PDF splits correctly). `discover`/`status`/`scan`/`print --host` were NOT run live this session: the printer did not answer the ENPC broadcast from 192.168.18.x.

# HANDOFF (2026-12-03, end of session 6): read this first, it supersedes the older STATUS block below

**Goal:** clean-room cross-platform print + scan app `epsonctl/` for the Epson L365, from the Windows package and the vendor Linux library. **Both are working on the real printer** (A4 Standard print, scan to 24 s per A4 page at 150 dpi). Everything is committed locally with `git_wrapper commit` in both repos (umbrella and `epsonctl/`); nothing was ever pushed. `make test` from `epsonctl/`: 18/18.

**Standing rules:** `git_wrapper` only, never push; never touch `binariesAndMore/` or `work/extracted/`; no installs/releases; printer control only (no telemetry/cloud); no personal identifiers (serial, MAC, SSID, hostname, e-mail, printer IP) in the repo; label static results "derived, unvalidated"; **printing and maintenance need the owner's explicit yes each time** (head cleaning separately, it uses ink); scanner: TCP 1865, lock timeout 30, exact expected reply length, always `IS 21/1` unlock in a `finally`, send a setter parameter only after its command was ACKed (a stray byte stalls the session ~40 s).

**Done and validated live (observed):** ESC/P raster job framing, Standard A4 interlace schedule, halftoner + tone curve, margins (`layout.h`), one clean-room test page printed and scanned back; scanner command channel, strips, block mode (`ESC d`), gamma table; printer discovery (ENPC) and SNMP status; one PDF test page (text + square) sent via `pdftoppm -r 300 -singlefile` + `epsonctl-print ... --host`, printer finished (page itself not yet checked by the owner).
**Done offline (derived, never printed):** Draft/High schedules (offsets measured with vendor single-line probes), Matte/glossy schedule (351 passes, 59-row bands, our own dot split), 16 paper sizes (`paper.h`; only A4 printed), maintenance streams (nozzle check, head cleaning; never sent), duplex decoded (L365 has no auto-duplex; `DP` stays 0).
**Settled facts:** L365 scanner has no ADF/TPU/duplex (`FS I` widths 0). Supported setters: `C D R A d z g t N`; `ESC L Q B M s K` NAK; `ESC Z 02` rejected. Colour bytes 0=K 1=M 2=C 4=Y; vendor Matte/High/Draft numbers are in `l365-linux-driver-ground-truth.md`.

**Open, all need the owner:**
1. Look at / scan the PDF test page: text legible, square solid, margins right?
2. Second tone-curve test page ("how does the grey ramp look?"): refine the curve per colour plane from a scan.
3. Print one page each of Draft, High, Matte (and one non-A4 paper) to validate those schedules.
4. Banding (faint horizontal lines about every 1 cm, head/maintenance issue): owner said "Not now" to the nozzle check; when yes, send `ec_escp_maint_nozzle_check` once, ask what the pattern shows, head cleaning only on a separate yes; then reprint the test page to compare. Unknown: whether `PP`/`EX` records are required for NC.
5. Unknowns left: `FS I` flags `10 08`, `FS W` parameter block, vendor Matte dot pattern, envelope top margin (assumed 42 px), borderless on plain paper (dropped by the printer, can wedge it: hypothesis), manual-duplex helper (optional).
6. Optional later: GUI/Android frontends, `epsonctl-scan` options (brightness etc. must be host-side), generating `escp` codecs from spec JSON.

**Where things are:** core `epsonctl/libs/firstparty/epsonctl_core/{include/epsonctl,src/*,tests}`; CLIs `epsonctl/cli/{scan,print}.c` (`EPSONCTL_PAPER`, `EPSONCTL_QUALITY=draft|high|matte`); probe tools `EPSON_DECOMP/work/tools/probes/` (need the vendor source RPM to rebuild the harness); evidence `EPSON_DECOMP/work/analysis/{l365-linux-driver-ground-truth,live-observations-2026-12-02,print-side-first-pass,scan-network-esispd}.md`. Printer address is DHCP: ask the owner or rescan with ENPC (UDP 3289 broadcast). Session scratchpad files (vendor jobs, harness binaries) are temporary and not in the repo.

---

# OLDER STATUS (2026-12-02, sessions 3-5; kept for history, superseded by the HANDOFF above)

The printer is now **available** (user's own L365 on the LAN, address is DHCP and kept out of the repo; ask the user or rescan with ENPC). Static analysis is still the main work, but live read-only contact has started. Claims are tagged observed (wire/binary), derived (decompiled code), inferred, unknown. No personal identifiers (serial, MAC, SSID, hostname, user e-mail) go into the repo.



## Where we are
Phase 4 (Ghidra analysis) is in progress. Provider: Ghidra 12.2 at `EPSON_DECOMP/work/tools/ghidra_12.2_PUBLIC` + system JDK 25, set in the `rea` entry of `~/.claude.json` (backups `.bak-ghidra122`, `.bak-jdk25`). The gshock tools are untouched.
Git: both repos were committed on 2026-12-02 with `git_wrapper commit` (umbrella: workspace + analysis; `epsonctl/`: scaffold). Work after that commit (ENPC type/header notes, scanner notes, this roadmap) is uncommitted; ask before committing again.

**Resume here (session 4). Current state in one screen:**

*Standing user instructions:* decompile whatever is needed, do not ask permission questions, keep going; printer control only (no telemetry/cloud/servers); commit with `git_wrapper save "<msg>"` and the Co-Authored-By line (user approved commits); never touch `binariesAndMore/` or `work/extracted/`.

*Live hardware rules (learned the hard way, two scanner lockouts):* scanner = TCP 1865; the lock is held by the printer and survives a bad session until a **power cycle**. Never send an unanswered `IS 20/0` request, never lock with timeout 0, always read the full reply, always finish with `IS 21/1` unlock then re-read the banner (idle banner payload `01 02 00 00 00`; busy = `01 02 81 00 01 01 00 04 <holder ip>`). Do not send ESC/I-2 text commands (`INFO...`): the Windows stack does not use them. Last probe: lock ACK `06`, then `NT 01 | 1B 49` -> reply `IS 90 00 30 0C 00000001 0000 | A0`, then the scanner reset the TCP connection (lock released). So a bare ESC I outside a proper session start is rejected; **find the session-start/mode sequence (`this+6` flag, what precedes the first ESC command) in `esdevcl.dll` before probing again.** Read-only paths that are safe: SNMP v1 `public` (device ID, `@BDC ST2` record at `1.3.6.1.4.1.1248.1.2.2.1.1.1.4.1`), HTTP web UI. Print port 9100 and LPR 515 are open but nothing has been sent (printing would waste paper/ink; ask first).

*Where each topic lives:*
- Live contact, ST2 record layout, scanner banner/lock behaviour, NT probe result, SANE cross-check: `EPSON_DECOMP/work/analysis/live-observations-2026-12-02.md`.
- Scanner protocol (IS/NT framing, reply types, command table, job block 0x4A4 field map, NT builder, ESC vs FS wrapping): `work/analysis/scan-network-esispd.md` (passes 1-7).
- Print side (Dot4/1284.4 framing, module map, REMOTE1 catalogue, status requests, ECHOAPI2 emitters, module chain, IRAC row codec): `work/analysis/print-side-first-pass.md`.
- Discovery (ENPC UDP 3289, SNMP, SLP) and ENCM container: `work/protocol/`, `work/analysis/enstrma-dll.md`, `izenstrmapi-dll.md`.

*Key findings so far (all committed):*
1. Printer speaks ESC/P-R (`CMD:ESCPL2,BDC,D4,D4PX,ESCPR1,END4`); status text `@BDC ST2` (record = `"@BDC ST2\r\n"` + u16 LE len + `id len data` fields) is readable over SNMP with no print channel. Field meanings mostly unknown (0x01 = 04 idle; 0x0f = ink table, 0x69 meaning unproven; 0x40 = serial).
2. Print transport over USB = IEEE 1284.4 (Dot4) in `ecbteg.dll`; network = raw 9100/LPR (not yet tested) + SNMP.
3. Print engine = `E_JHMMD9.DLL` (ECHOAPI2); stream built from constant templates: `ESC @`, `ESC ( R 08 00 00 REMOTE1` ... `ESC 00 00 00`, `0C`/`0A`, REMOTE1 cmds `LD CE JE SN CS PM CB PI NS PC TO IK AC PH IR PN DP NC`. Driver chain from `E_JM1NYE.VIF [DependDrvInfo]`: Output=E_JHMMD9, Halftone=E_JHC7D0, MW=E_JIRCG6 (uIRAC_API: `IRAC_StartJob/StartPage/DrawData/EndPage/EndJob`), Resource=E_JSN0GE, Util=EPUTY397. `E_JIRCG6` is a row-by-row codec/bookkeeping layer; it holds no ESC bytes. The raster writer in ECHOAPI2 is a **host-supplied callback** (`this+0x124`, params[0x11]).
4. Scanner: classic ESC/I commands tunnelled in `NT` frames (`NT type 1` = `ESC cmd`, `NT type 8` = `FS cmd`), job block = NT type 2 frame, 1188 bytes, fully field-mapped; replies use `IS` frames (types 0x81-0x84/0x88/0x89/0x90 seen).

*Phase 6 started (session 4):* `epsonctl_core` has `esci_frame.h` / `src/esci2/frame.c` (IS/NT header, `ec_nt_esc/fs/mode`, banner parser with capability word) and `tests/esci_frame_test.c`; `make test` passes 2/2. Vectors are labelled observed (idle banner) or derived (NT frames). Spec JSON + generator for this codec not yet written (hand-written for now). Uncommitted.

*Codecs done (session 5):* `epsonctl_core` now has `esci_frame` (IS/NT framing, banner) and `dot4` (1284.4 header, Init, OpenChannel, CreditRequest, data packets; static-derived, not yet live-validated), each with a `make test` unit test and `st2` (@BDC ST2 record framing + field iterator, tested against the live 110-byte sample; fields labelled from the vendor parser, plus `ec_st2_ink_decode`) and `snmp` (SNMPv1 GET build + GetResponse first-varbind parse; hand-computed BER vectors) and `raster` (9-byte `ESC i` row header + PackBits, static-derived from E_JIRCG6, Pass 11k/11l) and `enpc` (14-byte header; bytes 12..13 = BE payload length found in Pass slot FUN_10088cf0; bytes 10..11 = result code (inferred), `00/0000` reply parser; field tables not yet decoded) (8/8 pass). `scan_job` (1188-byte NT 2 job block builder from Pass 7, presence bits + offsets; values unvalidated) (9/9 pass). `enpc` generic decoder: `tools/enpc_xml_to_spec.py` -> `spec/enpc_formats.json` -> `gen/gen_enpc_tables.py` -> generated tables for all 32 reply formats incl. variable-length fields (LengthString, NullString, length-prefixed bytes). Remaining: spec JSON + generator started (`spec/constants.json` -> `gen/gen_constants.py` -> generated constants header, `make generate`, drift check in `make test`; byte-layout codecs remain hand-written). Open raster questions: colour/plane order (data-driven; parameter table compiled into the driver modules, Pass 11o/11p; ECHOAPI2 binds IRAC by ordinal, Pass 11q; descriptor is host-supplied in InitJob params[0x24], Pass 11s; E_JUMR50 ruled out as caller, Pass 11t; E_JMAI50 only builds the path, Pass 11u; loader scan Pass 11v; Pass 11w; Pass 11x), field semantics of the header values; a print-to-file capture would validate all of it.

*Print raster (session 5, Pass 10-11 in print-side-first-pass.md):* host = `E_JUMR50.dll` (band feeder: 32-bit pixels, 64-row `BandOutEx` calls + a versioned settings block); the whole ESC/P-R stream is built inside `E_JHMMD9`: `InitJob` creates a stream-writer object (vtable `0x674a1218`), slot 1 `0x674a8ebf` emits the page header via ESC command-builder emitters `FUN_674aeXXX` (incl. the 9-byte `ESC ( A` block copied from settings `+0x480`). Page-header ESC templates are now mapped (Pass 11b-c); remaining: find the object at page-out `this+0x124` (callers of `0x674ade44`) and its slot-1 `ESC .` emitter (Pass 11d), plus `ESC ( R REMOTE1` context.

*Next steps (priority order):*
1. Scanner session start: **pass 8 done** (`scan-network-esispd.md`, 'Pass 8'). `this+6` = mode of the last sent command (0 ESC / 1 FS), not session state. Session start = host reads the unsolicited banner (header byte 4 = capability bits, `0x30` on the L365; payload byte 2 = state) and sends nothing. `NT 01 | 1B 49` is byte-exactly what the Windows stack sends for ESC I, and the stack would treat a type-0x90 reply as error 0xA7, so 0x90 is a device-side answer we cannot yet explain. Remaining: identify the class behind global `0x1003b680` (`FUN_1001f090`, `PMSUInterfaceW` ops 0..0x12) to see whether `NT 11` (query, payload `00 00`) or another step precedes ESC commands. Only then retry one safe probe (lock -> `NT 11 00 00` -> read all -> unlock -> banner check); do not repeat ESC I alone.
2. Print raster: find the codec object behind `IRAC_DrawData` row compression (vtable +0xC/+0x18/+0x1C in `FUN_1000134d`, `E_JIRCG6.DLL`), the host that fills ECHOAPI2 `params[0x11]`, the `ESC .` parameter layout, and the 9-byte `ESC ( A` block (caller 0x674a8ebf).
3. ST2 fields: **parser found** in `eputy397.dll` (`FUN_100168a0`/`FUN_100166cd`); ids 0x01,0x02,0x03,0x04,0x06,0x0C,0x0E,0x0F,0x1D,0x2F,0x31 labelled in `live-observations-2026-12-02.md` (0x0F = ink table decoded by `ec_st2_ink_decode`, 0x04 = condition list). Still unknown: ink level scale, colour-id mapping, ids 0x10/0x13/0x19/0x24/0x28/0x36/0x37 (not used by this parser). Confirming the meanings of 0x02/0x04 values needs a state change (cover open, paper out).
4. Optional live print test only with user consent (a tiny known job over 9100), capture nothing private.
5. Phase 5/6: write spec + vectors + C11 codecs in `epsonctl/` for what is solid: Dot4 client, ST2 parser, ENPC, SNMP read, NT/IS framing, job-block builder.

*History of earlier passes (kept for reference):* 4c first pass done (`work/analysis/scan-network-esispd.md`): scan network channel = TCP port 1865 (IPv4/IPv6), static-derived from `EsNet.cab/esispd.dll` (`socket(af,SOCK_STREAM)`, `htons(0x749)`, non-blocking connect). `EsciRes.dll` is only a resource DLL; `esdevif.dll` is a generic device layer (DD*; USB via `DeviceIoControl`, loads `esispd.dll`). 4c second pass: `esdevcl.dll` frames commands as a 12-byte `IS` header (`49 53 <type> <sub> 00 0C <len32 BE> 00 00`) + payload (and an `NT` variant); types seen 0x10/0x20/0x21/0x22 (derived, see the note's "Command framing" section). Third pass: IS command table (types 0x10/0x20/0x21/0x22) and reply framing (same 12-byte header; `06` = ACK) are in the note. `FUN_10015ca0` = record encoder `(u32 BE a)(u32 BE b)(data)`; `0x22` blocks are nested records. `esdevif.dll` `DeviceIoControl` is only SCSI GET_ADDRESS + SCSI_PASS_THROUGH (INQUIRY), so the L365 USB endpoints are not there. Fourth/fifth pass done: reply framing (types 0x81-0x84/0x88/0x89, ACK 06/NAK 15), `NT` legacy single-byte command family (`?`,`F`,`G`,`I`,`f`,`q`), command object layout, 0x4A4 job block located (layout unknown). `esdevcl.dll` exports only `PMQueryInterface`; scan job setters sit behind that vtable. Scope reminder from the user: printer control only (no telemetry/cloud). **4d sixth pass:** status request selector in `EBPLPT5.DLL` (`@BDC ST` -> reply tagged `ST:`, `@BDC ST2`, `@EJL STATUS CODE=`, `@EJL ID`; REMOTE1 `st`). Reply body layout (ink/errors) still unread; the selector's only caller is a vtable-style slot at 0x100100b0, so the parser is likely in the status/utility DLLs (`EPUTY397`, `E_JTNE0Y`, `E_JHMMD9`). **4d fourth/fifth pass:** L365 module map from `E_JF1NYE.INF`/`E_JM1NYE.VIF` (Epson-own GDI/UMD driver, not Unidrv), REMOTE1 command-name pools and job envelope (`JS`/`JE`/`ST`/`SM`), and an ESC/P-R-shaped command template table in `E_JHMMD9.DLL` (`ESC ( U/i/G/s/j/K/E/C/e/V/v/r/\\/c/S/A`, `ESC .`). Meanings are unverified; the page-stream writer (`E_JJB050`/`E_JDSP50`) and the `ST` reply parser are still to be found. **4d third pass:** `ecbteg.dll` = standard IEEE 1284.4 client (6-byte header PSID/SSID/len16/credit/control; Init `00 10`, OpenChannel cmd 1, CreditRequest cmd 4; services `EPSON-DATA/SCAN/XCTRL/DOWNCONTENT`, socket 0 = commands). Codable now. **Next:** print-data language and the `ST`/status reply layout (status monitor DLLs `E_*`, `EBPEPS02`/`EBPCHP`). **4d second pass:** exact byte sequences found in `ebpmon25.dll` (`1B 01 "@EJL 1284.4..."`, `1B 01 "@EJL REQUEST STATUS=1\r\n"`, `ESC ( R 08 00 00 "REMOTE1"` + 2-char commands `ST`/`SM`/`JS`/`JH`/`rj`, `ESC 00 00 00`) and Dot4 service names `EPSON-SCAN/CTRL/DATA` (see the note). `@BDC ST2` is probably only a trace label. **Next:** `ecbteg.dll` (1284.4 framing, socket ids), the `ST` reply parser (ink/status), then the print-data language. **4d first pass done:** `work/analysis/print-side-first-pass.md` (network status = SNMP via ENSTRMA; local = IEEE 1284 DeviceID + `@EJL`/`@BDC ST2` over a 1284.4/CBT transport; port monitors `ebpmon25/ebpmonb`). **Next in 4d:** xrefs `@BDC ST2` / `@EJL REQUEST STATUS=1` in `ebpmon25.dll` for exact request bytes and the ST2 reply parser; `ecbteg.dll` 1284.4 framing; print-data language in `E_*`/`e0g*`. (Earlier plan text follows.) **Was next:** switch to 4d print side (`ebapi7.dll`, `ebpnet6.dll`, `E_*` modules: ESC/P-R framing, raster, ink status), then return to scan job-block layout via `esscncl.dll` callers of the PM vtable and public ESC/I references. REA tool notes: `search_strings`/`search_procedures` take `pattern` (+ `mode` literal|regex); `procedure_pseudo_code`/`read_function_instructions` take `procedure`; `read_bytes` takes `address`+`length`; `xrefs` takes `address`. Do not use `detail: "summary"` when you need rows. Notes go in `EPSON_DECOMP/work/analysis/` (one per module, observed/derived/unknown, with evidence ids).



## Done (verified, with evidence in `EPSON_DECOMP/work/`)
- [x] **Phase 1 Scaffold.** `epsonctl/` (own git repo, `main`) with `epsonctl_core` C11 skeleton (`ec_transport`, `ec_version`, `version_test`; `make test` passes 1/1). Submodules: `framework/{App_shell,Vk_Canvas_Lb_LAW}`, `archive_engine`, `libusb`. Workspace `.gitignore` covers `binariesAndMore/`, `epsonctl/`, `work/extracted/`, `work/evidence/`.
- [x] **Phase 2 Extract.** The exe is a WinZip SFX. ZIP -> `work/extracted/zip` (808 files); 314 inner CABs -> `work/extracted/cab` (961 files); 0 failures. Scripts in `work/tools/`, hashes in `work/MANIFEST.md`. (The older "150 CABs" count came from a raw signature scan of the exe; the 314 are the CABs inside the ZIP members. Not reconciled byte for byte.)
- [x] **Phase 3 Feature ledger** (first pass): `work/analysis/feature-ledger.md`, `work/analysis/transport-first-pass.md`.
- [x] **Phase 4a `enstrma.dll`** (`work/analysis/enstrma-dll.md`): SNMP direct path (community `epson`, vendor OID `1.3.6.1.4.1.1248.1.2.2.1.1.1.4`), module engine, socket wrappers.
- [x] **ENCM container format decoded** (`work/tools/encm_to_xml.py`): string table + big-endian node stream; attribute values are bitwise-NOT. `enres200.dat`, `E_UPNFL0.DAT` and the 102 KB image embedded in `enstrma.dll` all decode to XML (`work/protocol/*.xml`, `protocol/carved/`).
- [x] **Scanner discovery** (`analysis/izenstrmapi-dll.md`): ENPC + SNMPv1 + Epson SLP; plain-text definitions in `protocol/izenstrmapi-packetformat.xml`. `L365.ds` is a TWAIN loader stub; L365 USB PID `08D2` (`analysis/l365-scanner-driver.md`).
- [x] **ENPC discovery protocol** (`work/protocol/enpc-discovery.md`, `enpc-formats.md`): UDP 3289, broadcast 255.255.255.255, TTL 1, 3 tries; 73 packet formats with field names/types/sizes; header `EPSON`+type+deviceType+deviceNumber+function(2)+reserved(2)+payload length BE(2) = 14 bytes, data at offset 14; 18 field types mapped to wire encodings; integers big-endian (`htons`/`htonl`, taken from the WS2_32 ordinals 8/9 without a separate check).

## Open items inside what is already analysed
- [x] Header bytes 10-13 resolved: 12-13 = payload length (BE, total-14); 10-11 not written by the writer (assume 0). The 0xFF filler after the field list is still unexplained.
- [x] Map the `MakePacket` field-type ids (0-0x11) to the XML type names: done, table in `protocol/enpc-discovery.md` (reader side `ExpandPacket` not yet cross-checked).
- [ ] Decode the ENCM trailer (name/offset tables after the node stream).
- [ ] The `ENEE`-magic resources (`enres300..315.dat`), probably encrypted UI.
- [ ] Contents of the `DirectContents*` octet string, how `hoge` is substituted, whether SNMPv3 is used.
- [ ] Cross-check `ExpandPacket` (reader side) against the `MakePacket` encodings; vendor id 0x04B8 from the driver `.inf` files; SLP transport (UDP 427?) and flags 0x2000.

## Next steps (in order)
1. **Remaining ENPC unknowns** (open items above): low priority, none blocks a codec.
2. **4b Standard protocols** (user chose ENPC first): SNMP Printer-MIB/HOST-RESOURCES, mDNS/Bonjour, raw 9100/LPR, WSD. Check what the DLLs really use; do not assume.
3. **4c Scanner transport**: `IZENSTRMAPI.dll` is analysed (`analysis/izenstrmapi-dll.md`: discovery via ENPC + SNMPv1 + SLP, plain-text packet definitions carved). `L365.ds` is only a TWAIN loader stub (`analysis/l365-scanner-driver.md`); L365 USB PID is `08D2`. **Next:** `EsciRes.dll`, `esdevif.dll`, `esdevcl.dll`, `esscncl.dll` for ESC/I command bytes, scan data port and USB endpoints; decode `ES0116.dti`.
4. **4d Print side**: `ebapi7.dll`, `ebpnet6.dll`, `E_*` modules for ESC/P-R framing, compression and raster headers; decode the `EBGetStatus` octet string (ink levels, errors).
5. **4e Remaining packages**: unpack the MSIs (EEM.msi, DownloadNavigator Setup.msi, EpsonNetPrint Setupx86/x64.msi); update the feature ledger.
6. **Phase 5 Protocol spec + vectors** in `epsonctl_core/spec/` from the decoded layouts. Can start for ENPC now because it needs no more analysis than the open items.
7. **Phase 6 Core codecs + tests, then CLI, GUI, Android**: first the ENCM reader and the ENPC codec (hardware-free tests from the decoded formats), then the transport via `platform/posix_net`.
8. **Phase 7 Hardware validation** when a printer exists: capture the Windows driver's traffic and compare.
- [x] Notes are committed with `git_wrapper save` (user approved commits; last session pushed all passes).

## Facts about the binary
- `binariesAndMore/L365_Win_Package_1.1APS_GM.exe`: 134,633,760 bytes, PE32 x86, WinZip self-extractor, sha256 213c9a68...2d9. Never modified.
- Contains the Unidrv printer driver files (`e0g*.dll`, `.gpd`, dated 2014-03-28), `Setup.exe`, `res/EPSetup.dll`, `Network/EpsonNetSetup/*`, Epson Connect and `res/WAC/*` wireless-setup pages.
- Tools present: cabextract, cmake, ninja, REA MCP. Absent: 7z, innoextract, wine, tshark. No phone on adb; no printer.

## Decisions made
- Transports: Wi-Fi/LAN (TCP/UDP) and USB (libusb; Android UsbManager). Scope: everything in the package, except firmware write and Epson Connect cloud login (proposed exclusion, unconfirmed).
- Core is C11 (byte-level, no OS deps); GUI/CLI C++17. Names `epsonctl` / `EPSON_DECOMP` are placeholders the user has not objected to.
- Only libusb + archive_engine + App_shell/Vk_Canvas are wanted. Other repos (scanersito, image_viewer, Print_BooksAndSo, pdf_background_generator, dokumentu) are not adopted for now.
- Use `git_wrapper` (commit/push/save), never plain git.

---

# Epson L365: reverse engineer the Windows package, build a cross-platform print/scan app

## This document is a roadmap, not a contract
The first action after approval is to copy this plan into the project as `EpsonPrinter/docs/ROADMAP.md`. It is a living document. The layout and phases may be refactored later as findings come in. Each phase below is a checklist item in that file, and it is ticked off only with evidence. Everything you told me is captured here:
- Folder structure modeled on Matrix_Player and wristctl (core / platform / framework / gui / android / scripts / tools / docs).
- Your own libraries (App_shell, Vk_Canvas, archive_engine, img_decode_kit) as git submodules.
- Reusable code separated from platform-specific code, so the app is cross-platform.
- Transports: Wi-Fi/LAN and USB. Scope: everything in the package. Hardware: not available yet, so static analysis only for now.

## Context
`binariesAndMore/L365_Win_Package_1.1APS_GM.exe` (134,633,760 bytes, PE32 x86, sha256 213c9a68...2d9) is the Epson L365 Windows driver and utility package. The goal is an app that prints and scans with every feature of the original, first on Android, but built as a cross-platform project. Transports are Wi-Fi/LAN and USB. No printer is available yet, so milestone 1 is static analysis and tests that need no hardware. The scope is everything in the package. I recommend leaving firmware write and Epson Connect cloud login out of milestone 1.

## How you work (observed in Matrix_Player, wristctl, archive_engine)
- Pure logic lives in `core/` or a `*_core` library. It has no OS, JNI, filesystem, network, clock or thread headers. Frontends link it and do not copy its sources.
- Platform code sits beside it: `platform/linux`, `platform/windows`, `android/`. Android is a third `Host`, not a third app. The shared UI talks to the OS only through `host.hh`.
- `framework/` (Matrix_Player) or `libs/firstparty/` (wristctl) holds your own libraries as git submodules, each a self-contained CMake project. `libs/thirdparty/` holds vendored code.
- Specs are hand-written JSON (`spec/*.json`, `spec/vectors/*.json`). Generators produce the codecs, and generated files are never hand-edited.
- Tests are plain `assert()` binaries registered with CTest, link only the core, and need no hardware.
- A `scripts/build.sh` front end plus a thin `Makefile`, over CMake + Ninja. Build variants go under `build/` (`linux_debug`, `linux`, ...).
- `AGENTS.md` / `CLAUDE.md` at the root and in each library. Evidence stays separate from the clean-room product. `git_wrapper` replaces plain git.
- Improvement over Matrix_Player: it has a 134 KB CLAUDE.md, loose files at the root (`audio_engine.log`, `eq_profiles.json`, `git_wrapper.exe`) and a stale `manifest.json`. I will keep the root clean and put logs, binaries and data under `tools/` or `assets/`, and keep per-module docs short and local.

## Proposed layout (new repo `epsonctl`, sibling of the evidence tree)

```
EpsonPrinter/                      umbrella workspace (this dir; evidence + product)
  AGENTS.md                        routing, safety, toolchain (short)
  binariesAndMore/                 original exe, never modified (git-ignored)
  GSHOCK-style evidence half:
  EPSON_DECOMP/                    read-only evidence + analysis, NOT the product
    work/extracted/                cabextract/zip output, hashed
    work/analysis/                 per-component notes, REA Evidence IDs
    work/protocol/                 observed / derived / inferred ledger
    work/MANIFEST.md               hashes, tool versions, reproduction commands
  epsonctl/                        clean-room product (own git repo)
    libs/firstparty/
      epsonctl_core/               portable C11 protocol library (the product)
        include/epsonctl/          public headers
        src/                       codecs + model registry + session state machines
          escpr/                   print: raster, compression, media/quality tables
          escpr_status/            status/ink-level/maintenance commands
          esci2/                   scan: ESC/I-2 command set
          discovery/               SNMP/mDNS packet codecs (bytes only, no sockets)
        spec/                      hand-authored JSON source of truth + vectors/
        gen/                       spec -> C generators (dev tooling)
        tests/                     assert() suites, shared vectors
      framework/                   submodules: App_shell, Vk_Canvas   (GUI only)
      archive_engine/              submodule: arc_util Result, arc_fs paths, arc_archive
      img_decode_kit/              from Vk_Canvas/first_party (scan preview, JPEG/PNG)
    libs/thirdparty/               libjpeg-turbo, lcms2 (color), etc.
    platform/
      posix_net/                   TCP/UDP transport (Linux, macOS, Android NDK share it)
      linux/                       libusb + BlueZ-free; udev, CUPS backend
      windows/                     WinUSB + Winsock transport
      android/                     (see below)
    gui/                           C++17 App_shell/Vk_Canvas frontend, shared by all hosts
    android/                       NativeActivity + Java: UsbManager link, PrintService,
                                   NsdManager discovery, SAF file save; JNI bridge only
    cli/                           `epsonctl` scan/print/status tool (first consumer)
    tools/                         capture decoder, vector authoring, probes
    scripts/ + Makefile            build.sh front end, same variants scheme
    docs/                          architecture, protocol, porting
```

Rules that follow: `epsonctl_core` takes bytes in and gives bytes out (transport interface with callbacks). Sockets, USB, files and clocks are injected by `platform/*`. The `gui/` and the CLI never include an OS header outside `host.hh`. The core also builds as a CUPS filter or SANE backend later, because it has no frontend knowledge.

## Candidate repos from MinervarrRepos.json
- **App_shell, Vk_Canvas_Lb_LAW** (GUI + Android host): use as in Matrix_Player.
- **archive_engine**: `arc::Result<T>`, `arc_fs` Layout (state/cache/data dirs), `arc_archive` (zip/tar scan batches).
- **image_viewer**, **Vk_Canvas first_party/img_decode_kit**: decode and preview scanned images.
- **scanersito** (C++, 58 MB) and **Print_BooksAndSo**, **pdf_background_generator**, **dokumentu**: possibly earlier scan/print/PDF work. I have not read them yet. First step of implementation is to read them and decide what to reuse.
- **wristctl**: reference for the spec -> generator -> core -> frontends layout.
- **git_Wrapper**, **sdkNdkAnddHlpr**: tooling.

## Phased work
1. **Scaffold** the layout above with empty CMake targets and `AGENTS.md` files. `git_wrapper` is used for git. Add `EPSON_DECOMP/` and `binariesAndMore/` to `.gitignore`.
2. **Extract** the exe into `EPSON_DECOMP/work/extracted/` using REA `extract_artifact` or a carving script (`cabextract`, Python `zipfile`, `-I` mode). The exe is a self-extractor with 150 CAB and 964 ZIP signatures that `inspect_artifact` did not open. Record hashes. Run `inspect_pe_overlay` with `max_file_bytes >= 134633760`.
3. **Feature ledger**: print driver (Unidrv DLLs `e0g*.dll` + GPD), scan (Epson Scan/TWAIN), Status Monitor, EpsonNet Setup, Epson Connect, wireless setup (`res/WAC`), updater and maintenance tools. Every row cites evidence.
4. **Analyze with REA/Ghidra** (`open_binary`, `inspect_pe_imports/exports/resources`, `list_strings`, `trace_feature`). Targets are ESC/P-R raster stream, scan ESC/I-2 over TCP 1865 and USB, status and maintenance commands, and discovery. Compare with open references (epson-inkjet-printer-escpr, SANE epsonds) as references only, with no code copied.
5. **Protocol spec + vectors** in `epsonctl_core/spec/`, each claim marked observed, derived or inferred. Unknowns stay unknown.
6. **Core codecs + tests**, then CLI, then GUI, then the Android host and PrintService.
7. **Hardware validation** when the printer is available: capture the Windows driver's traffic and compare with ours. Until then results are labeled "static-derived, unvalidated".

## Verification
- The original exe hash stays unchanged; the manifest lists every extracted file with its hash.
- Each spec claim cites an Evidence ID or decompiled function address.
- `make test` builds the core and runs its CTest suites with no printer. Hardware checks are reported separately.
- Layout check: grep that `libs/firstparty/epsonctl_core` includes no OS headers.

## Decisions I need or have assumed
- Core language C11 (as wristctl) vs C++17 (as Matrix_Player core). I recommend C11 for the byte-level protocol core, C++17 for `gui/`.
- Repo name `epsonctl` and the `EPSON_DECOMP/` + product split mirror `gshock`. Rename if you prefer.

*Session 6 (2026-12-03):* Pass 11r-11y traced the IRAC adapter; the plane table is host-supplied (InitJob `params[0x24]`) and the loader is bound by ordinal, so it stays unresolved statically. **Pivot:** the printer also advertises `ESCPR1` (RGB, printer-side halftone). The open reference driver (`EPSON_DECOMP/work/analysis/escpr-reference-open-driver.md`) shows the ESCPR1 framing (`ESC letter len32 name payload`, `ESC d "dsnd"` RGB lines, PackBits at pixel granularity). epsonctl should target ESCPR1 first (`escpr.h`: command framing, pixel PackBits, `dsnd` line builder, 10/10 tests, derived from the reference rules, not wire-validated); the ESCPL2 plane table is no longer a blocker for the product. ENPC discovery was validated live (test vector `enpc_test.c`); scanner probes: `NT` frames get `IS 90 a0`; lock timeout 30 self-heals; command channel still unknown.

## Pending (user request, 2026-12-03): maintenance for horizontal banding
The A4 colour test prints with faint horizontal lines about every 1 cm (Draft and Standard, vendor-library stream, so likely nozzle/feed related). User wants to run the printer's maintenance (nozzle check, head cleaning) later. Leads: the open driver defines remote-mode maintenance commands (`CH` cleaning, `NC` nozzle check, `VI`), same `REMOTE1` envelope seen in the L365 stream; the Windows driver's maintenance tab (ebpmon) is the evidence source to confirm L365 payloads. Do not send them without explicit approval (cleaning uses ink).

## Done 2026-12-03: ESC/P raster framing codec
`epsonctl_core` now has `escp.h`/`escp.c` (job preamble A/B, flush block, page header, `ESC ( v`, `ESC i` band, page/job end), byte-compared in `escp_test` against the vendor Linux library stream that printed on the L365 (observed). Not yet: halftoning (colour to 2-bit planes + interlace schedule), PDF mapping into 2892x4125 minus margins, maintenance commands.

## Scanner breakthrough 2026-12-03: command channel found
Classic ESC/I commands work as raw bytes inside `IS 20/0` writes after a `IS 21/0` lock (see `live-observations-2026-12-02.md`, "fourth probe"). `ESC I`, `ESC ?`, `ESC F`, `ESC f` answered. Steps 1 of "Next steps" (NT session start) is superseded: NT frames are not needed. Next: decode `ESC I`/`ESC f` bodies, then parameter setting (`ESC C/D/R/A/...`) and image data (`ESC G`), one command at a time with unlock in `finally`; set commands need a reply plan because an unanswered request holds the lock for about 35 s.

## Done 2026-12-03: page layout (`layout.h`)
`ec_layout_a4_bordered` (paper 2976x4209, printable 2892x4125, origin 42,42 = 3 mm) and `ec_layout_place` (fit or 1:1, centred) implement the user's request to subtract the measured margins when mapping PDF pages. Pure arithmetic, tested; PDF rasterisation itself and halftoning remain.

## Done 2026-12-03: first-party halftoner (`halftone.h`)
Floyd-Steinberg RGB -> 4 planes of 2-bit density (C,M,Y,K), clean-room, unvalidated against the printer (dot-size mapping and the vendor interlace schedule unknown). Remaining print work: interlace/band scheduler that feeds `escp.h`, PDF rasterisation, maintenance payloads. Scan work is blocked on the printer coming back after the hang.

## Milestone 2026-12-03: first complete scan over the network
Lock -> ESC C/D/R/A (two-step setters) -> ESC G -> 456-byte line blocks with ACK -> unlock; 152x152 px at 75 dpi returned a real RGB image. Open for scanning: higher resolutions and full-page area (max 10200x14040 at 1200 dpi from `ESC I`), ADF/duplex and the Windows GUI options (needs the remaining ESC/I commands: `ESC Z` gamma, `ESC L` etc.), the end-of-image/cancel handshake, a C session driver in the core.
Duplex print: decoded statically; L365 has no auto-duplex (DP stays 0), manual two-sided is host-side only.
Scan update: one `ESC G` is limited to roughly 4-5 MB of pixel data; full pages are scanned as strips with a y origin in `ESC A` (observed). The C session driver must strip automatically.

## Milestone 2026-12-03: clean-room print stream validated on the printer
Halftone + schedule + framing from `epsonctl_core` printed a correct test page (verified by scanning it back). Remaining print work: tone-curve calibration of the halftoner, PDF rasterisation, other qualities/media, maintenance (banding persists).

## Done 2026-12-03: image/PDF print pipeline
`ec_escp_render_job` (core, `escp_job.h`) renders any A4 page (RGB rows -> halftone with tone curve -> schedule -> framing) and `epsonctl-print` places a P6 PPM in the printable area (`layout.h`, margins subtracted) and writes a job file or sends it to 9100. PDF pages come from an existing rasteriser: `pdftoppm -r 300 in.pdf page` (available here), so no PDF library enters the core. Verified on a real scanned image (job file generated, 4.9 MB); not yet printed. Open: other paper sizes/qualities/media (schedules unknown), duplex, a GUI, maintenance (needs user approval), remaining scan options.
Duplex print: decoded statically; L365 has no auto-duplex (DP stays 0), manual two-sided is host-side only.
Scan update: the L365 has no ADF/TPU (`FS I` widths 0), so document feeder and duplex scanning do not exist on it. `ESC d` block mode brings a full A4 page at 150 dpi to about 24 s. Remaining scan options are single-byte setters (brightness, sharpness, halftone, colour correction, ...) with SANE-documented meanings, unprobed.
PDF pipeline (offline check, 2026-12-03): `pdftoppm -r 300 -singlefile in.pdf page` (PPM is the default output; `-ppm` is rejected by current poppler) then `epsonctl-print page.ppm 300 fit --out job.bin` produced a 112 KB A4 job (placed 2892x4091 in the 2892x4125 printable area). Not sent to the printer; printing it needs the owner's OK.
PDF end-to-end print (2026-12-03, live): a generated PDF (text plus a filled square) was rasterised at 300 dpi, placed with `epsonctl-print ... fit --host`, sent to TCP 9100 as A4 Standard; the printer went idle -> printing (hrPrinterStatus 4) -> idle. Observed: job accepted and completed. NOT yet observed: the printed page itself (owner has not reported or scanned it), so text legibility, square placement and margins are unconfirmed.
