# Print side, first pass (4d): channel API, port monitors, EJL/CBT/ST2

Status: static-derived, unvalidated (no printer). Scope: printer control only (print, status/ink, maintenance); telemetry/cloud ignored.
Sources: `work/extracted/cab/Driver/Printer/Driver/WINX86/{EBAPI7,EBPNET6,EBPBIDI,EBPMON25,EBPMONB,EBPLPT5,ECBTEG}.DL_/`.

## Observed
- **`ebapi7.dll`** (sha256 73396103...4477, ev_79c794ea...) exports an 18-function channel API: `EBInitialize/EBRelease, EBGetAvailableChannel, EBOpenChannel/EBCloseChannel, EBSend/EBSendThrough, EBReceive/EBReceiveCancel, EBGetStatus, EBGetDeviceID, EBGet/SetOption, EBGet/SetEnvInfo(2), EBGetLocal`. Internally it has two managers: `CEbpLocalMng` (providers: `EBPBIDI.DLL`, `EBPLPT4.DLL`, ...) and `CEbpNetMng` (loads `EBPNET6.DLL` via an "ErisWrapper"). Registry keys `Software\EPSON\EBPrinter4\EBAPI7\Env`, `...\Profile`.
- **`ebpnet6.dll`** (sha256 f7f4c79f...a79d, ev_8b013553...) exports the same channel API plus discovery: `EBStartProbe/EBStopProbe/EBGetProbeResult(Xml)/EBDeleteProbeResult`. It is a thin wrapper over `ENSTRMA.DLL` (already analysed in `enstrma-dll.md`): status goes as XML (`CErisXml`, `CENStrmIF::GetStatus: IN XML`) and carries SNMP OIDs (`CErisXml::SetXmlDataSNMPData: OID(%s)`, string `SNMP;`, key `SupportProtocol`) (ev_37a4f34f...). **So network status = SNMP through the ENCM module engine, not a custom TCP protocol.**
- **`ebpbidi.dll`** (48 KB): Windows Bidi (spooler) schema adapter: `GetDeviceID`, `GetStatus`, `CheckSupportPort` distinguishes File/NetLPT/TCP-IP/Local ports (TCP/IP ports are *not* handled here, they go to `ebpnet6`).
- **`ebpmon25.dll` / `ebpmonb.dll`** (language/port monitors, 93 KB / 143 KB) contain these wire-level literals: `@EJL ` (EJL header), `@EJL 1284.4`, `@EJL REQUEST STATUS=1`, `@BDC ST2`, `IEEE1284 DeviceID String`, `ESCPAGES`, `ESCPAGES-00/-01/-02`, `EPUSB` / `\EPUSBMN.DLL`, `ProtclType(1:CBT 2:ESCP01 3:ESCP02 4:NORMAL)`, `PPDT-STATUS`, `LPT_StopCBTDummyRead(USB)`, `CCbtIO::CbtCmdRead/Write`, `CEscp02IO::Escp02*`, `CEp1394IO`.
- **`ecbteg.dll`** ("EPSON CBT Engine") exports `ECBT_Open/Close/OpenChannel/CloseChannel/Read/Write/SetPacketSize/GetPacketSize/GetSocketID/GetServiceName/SetParameters/Sleep/Awake`.

## Wire-level byte sequences in `ebpmon25.dll` (observed bytes; sha256 d91ba2bc...6230; file offsets, image base 0x50400000)
Ghidra does not define these as strings (control bytes), so they were read raw (ev_8fefbb5f..., ev_dc5e688f..., ev_8772c6c9...):
| file offset | bytes | text |
|---|---|---|
| 0x0b01, 0x2789 | `1B 01 "@EJL 1284.4\n@EJL     \n"` | enter-1284.4 EJL header (two EJL lines) |
| 0x2a55 | `1B 01 "@EJL REQUEST STATUS=1\r\n"` then `1B 01 "@EJL \r\n"` | EJL status request + empty EJL terminator |
| 0x2a74 | `1B 40 1B 40` `1B 28 52 08 00 00 "REMOTE1"` `"ST" 02 00 00 01` `"SM" 02 00 00 01` `1B 00 00 00` | double ESC @ (initialise), ESC ( R remote mode, remote commands `ST`(params 00 01) and `SM`(00 01), then `ESC 00 00 00` |
| 0x2aa0 | same with `"ST" 02 00 00 03` | `ST` with parameter 03 |
| 0x1424 | `"@BDC ST2\r\n"` | stored next to log-format strings (`"  Data: "`, `"%s S(%d) %02d:%02d.%03d"`), so its use as a command is **not established**; may be a trace label |
| 0x2d30 (RVA table) | `1B 28 52 08 00 00 "REMOTE1"`, names `"JS"` `"JH"` `"rj"`, service names `"EPSON-SCAN"` `"EPSON-CTRL"` `"EPSON-DATA"`, `"ECHP_GetResetCommand"`, `"OK"` | table used by the job parser below |

**REMOTE1 command framing (derived from the bytes + the parser):** `ESC ( R <len16 LE = 0x0008> 00 "REMOTE1"` opens remote mode; each command is `<2 ASCII chars> <len16 LE> <len bytes>`; remote mode ends with `ESC 00 00 00`. Known 2-letter names so far: `ST`, `SM` (host requests), `JS`, `JH`, `rj` (job-related). Their semantics are not established from this DLL.

**Job-stream parser (`FUN_5041037a`, ev_6c841021...; observed):** scans the outgoing print data for `ESC ( R 08 00 00 REMOTE1` (13 bytes), then a `JS` command, then a `JH` command (`0x484A` LE) and copies the `JH` payload (job id and metadata, one byte + 4 bytes + up to `len-6` bytes) into a job record; used by the monitor for job tracking, not a status request.

**1284.4 service names:** `EPSON-SCAN`, `EPSON-CTRL`, `EPSON-DATA` appear as service-name literals, consistent with the CBT (Dot4) sockets used on USB: print data, control/status and scan channels are separate sockets (inference; the socket-ID mapping is in `ecbteg.dll`).

## IEEE 1284.4 (Dot4 / "CBT") transport in `ecbteg.dll` (4d third pass; sha256 452be2d2...a76b; observed from decompiler, ev_acc8d531..., ev_13920746..., ev_9278af5d..., ev_0c4ab4cf..., ev_ae50cb76..., ev_55457c84..., ev_dbaafc09..., ev_7da066fb...)
**Packet header (6 bytes, all big-endian), data and command packets alike** (builder `FUN_10004230` at 0x10004230):
`[0] PSID  [1] SSID  [2..3] total length incl. header  [4] credit  [5] control`. For data packets PSID = SSID = the channel's socket id; `credit` = number of credits granted back to the peer (computed from buffer fill), `control` = 1 if this is the last fragment of the write (always 1 when the whole chunk fits, 0 when it is split; for the `XCTRL`/`DOWNCONTENT` sockets it follows a flag argument).
**Command packets** use socket 0 (PSID = SSID = 0, credit 1, control 0) followed by a command byte (derived by comparison with the public 1284.4 specification; every layout below was read from the decompiled builders):
| command | bytes after header | source |
|---|---|---|
| `0x00` Init | `00 10` (revision 1.0) | `FUN_10003410`: full packet `00 00 00 08 01 00 00 10` |
| `0x01` OpenChannel | `01 PSID SSID maxPktFwd(2) maxPktRev(2) maxOutstanding(2) credit(2)` | `FUN_10003500`: length field `00 11` (17) |
| `0x04` CreditRequest | `04 PSID SSID credit(2) maxCredit(2)` | `FUN_100039f0`: length field `00 0D` (13) |
Reply result codes are read from a byte in the engine state (`+0x5F`); non-zero values map to engine errors (4, 5, 6, 9, 12, 13 seen for OpenChannel). A background thread (created in `ECBT_Open`) reads packets and signals waiting calls; waits are 11 s for commands and 60 s for channel use; open allocates 128 KB / 64 KB / 32 KB reassembly buffers.
**Service names -> sockets:** `ECBT_GetSocketID(handle, &socket, name, len<=0x28)` sends a GetSocketID request (`FUN_10003cd0`, command not re-derived here; standard value 0x09) and caches the returned socket id in the engine by name: **`EPSON-DATA` -> +0x54, `EPSON-SCAN` -> +0x55, `EPSON-XCTRL` -> +0x56, `EPSON-DOWNCONTENT` -> +0x57** (offsets in the state structure). Together with the `EPSON-CTRL` literal in `ebpmon25.dll`, the Epson Dot4 services are: DATA (print data), CTRL/XCTRL (control and status, `@EJL`/REMOTE1 traffic), SCAN, DOWNCONTENT (resource download). The write path adds a final byte (`+1` to `*written`) for the XCTRL/DOWNCONTENT sockets, so those two carry a trailing "end" flag byte in the payload (derived from `ECBT_Write`; the exact meaning is not established).
Consequence for `epsonctl`: for local USB, the codec is a **standard Dot4 client** (Init, GetSocketID by service name, OpenChannel, then credit-based data packets) and can be implemented and unit-tested from these layouts without hardware.

## L365 driver module map (4d fourth pass)
From `zip/Driver/Printer/Driver/WINX86/E_JF1NYE.INF` (UTF-16; hardware ids `USBPRINT\EPSONL365_Series7815`, `LPTENUM\EPSONL365_Series7815`, `WSDPRINT\EPSONL365_Series7815`; driver version 2.22.00.00 dated 2015-07-14) and `E_JM1NYE.VIF` (the driver module description file; ASCII ini): `DriverFile=E_TMAINYE.DLL` (= `E_JMAI50.DLL`, GDI front end with `DrvEscape`), `ConfigFile=E_TUICNYE.DLL` (UI), `LanguageMonitor="EPSON L365 Series 32MonitorBE,E_TLMBNYE.DLL"` (= `EBPMONB.DLL`; XP variant `EBPMON25`), VIF keys `IMMDModule=E_TCONNYE.DLL` (= `E_DCON04`), `JobConModule=E_TJBCNYE.DLL` (= `E_JJB050`, job control: `JCPAnalyzePage`, `JCSendPage`), `IJUMRModule=E_TUMRNYE.DLL` (= `E_JUMR50`, exports `DsplStartDoc`, `UMRPStart/End`, `UMRPStartRect/EndRect`), `UMDModule=E_TDSPNYE.DLL` (= `E_JDSP50`, exports `DrvSplStartDoc/StartPage/WritePrinter/EndPage/EndDoc/Abort`, strings `AutoNozzleCheck`, `NozzleCheck`, `PowerInkFlushing`, `InkOrder`), `APMIFModule=E_TGRCNYE.DLL` (= `E_JPGI00`). The driver is **Epson's own GDI/UMD design, not a Unidrv GPD**; the `e0g*.gpd` files in `cab/Driver/Other/XPS` belong to other models.

## REMOTE1 command names and job envelope (observed tables; semantics mostly inferred)
Byte scans over all x86 modules (`ESC ( R 08 00 00 "REMOTE1"`) hit `ebpbidi, ebplpt5, ebpmon25, ebpmonb, eputy397` (the maintenance/status utility, 2 hits), `E_JHMMD9`, `E_JU1MA0` (utility UI, 1.6 MB). Embedded 2-letter command-name pools (observed): `LD SV JS JE VI NC CH PP EX` (E_JU1MA0 @0x152ec), `TI LD JE JS SS PP` (@0x166fa4), `LD CE JE SN CS PM CB` (E_JHMMD9 @0x15e54), `JS JH rj st ST` (EBPLPT5 @0x32780), plus `ex EX JH` (EPUTY397).
Frame is always `<2 ASCII chars> <len16 LE> <len data bytes>`; observed literals: **job start `JS 04 00 00 00 00 00`**, **job end `JE 01 00 00`**, **status `ST 02 00 00 01`** (and `00 03`, `00 11` in EBPLPT5), `SM 02 00 00 01`. Observed full literal in `EPUTY397.DLL` @0xcf0: `ESC ( R 08 00 00 "REMOTE1" "JS" 04 00 00 00 00 00 ESC 00 00 00 | ESC @ ESC @ | ESC ( R 08 00 00 "REMOTE1" "JE" 01 00 00 ESC 00 00 00` (job bracket around the maintenance action).
Names consistent with public Epson documentation (not verified in this binary, so treat as hypotheses): `NC` nozzle check, `CH` head cleaning, `SN` serial number, `TI` time/date, `ST` status request, `PP`/`PM`/`CS`/`CB`/`CE`/`SS`/`SV`/`LD`/`VI`/`EX` = other maintenance/setting commands (power/paper/counters/etc.).
Also: `@EJL EN LA=ESC/PAGE\n` appears in `EBPLPT5.DLL` (language switch used for ESC/Page models) and `@EJL STATUS CODE=` (status text).

## ESC command template table in `E_JHMMD9.DLL` (4d fifth pass; file offsets 0x15d40-0x15e70; observed bytes)
Table of zero-filled command templates, each padded to a 4-byte slot: single-byte `ESC @`, `ESC 06`, `ESC U`, `ESC 19`, `ESC r`, `ESC +`, `ESC $`, `ESC \`, then length-prefixed `ESC ( <cmd> <len16 LE> <len zero bytes>`:
`U(1) i(1) G(1) s(1) j(1) K(2) E(2) C(2) e(2) K(2) V(2) v(2) r(2) \(4) c(4) C(4) c(8) S(8) i(3) U(5) A(9)`, then `ESC .` (raster), `ESC ( e` (2), and `ESC ( R 08 00 00 "REMOTE1"` ... `ESC 00 00 00`. The `ESC ( x` family with 16-bit LE lengths and `ESC .` raster is the public ESC/P-R (ESC/P2 raster) shape, so the print-data stream is very likely ESC/P-R: `ESC @` reset, `ESC ( U` unit, `ESC ( i`/`G`/`s`/`j`/`K`/`E`/`C`/`e`/`V`/`v`/`r`/`\`/`c`/`S`/`A` setup, `ESC .` raster blocks. Parameter meanings are NOT established from this binary (derived from public docs only); the templates are blank, so values are filled elsewhere (likely the `E_JJB050`/`E_JDSP50` renderers or the PM-side `.DEV`/`.CFX` tables).
Caveat: this DLL (`E_JHMMD9`) is a utility module, so the table may be the maintenance/test-print stream rather than the page stream. Confirm by finding the writer of the template at runtime-equivalent static references (xrefs to 0x10015d60-region from the page renderer).

## Command lookup in `EBPLPT5.DLL` (4d sixth pass; sha256 c4cbddd0...aa5c; ev_5075b387..., ev_c6c5981f..., ev_49e3d82c...)
`FUN_10004240` (thiscall, only xref to the table at 0x100327a0) maps a command id to a static byte string: id `0x10000005` -> 5 bytes at 0x100327a0 = `73 74 01 00 01` (lowercase `st`, len16 LE = 1, data `01`); id `0x10000006` -> 3 bytes at 0x100327a8 `ff 00 c0`, or at 0x100327ac `ff 00 c2` when the object's mode field (+8) == 2; ids `0x10010002/3` are built by `FUN_10013130` instead. Neighbouring literals (observed, 0x100327b0 onward): `@EJL STATUS CODE=`, `@BDC ST\r\n` + `ST:`, `@BDC ST2\r\n`, `@EJL ID\r\n`, `ST 01 00 01 00 00 00 1d "10;1lS" 1d "12mlS"` (two GS-prefixed tokens, meaning unknown). So the LPT monitor can issue three status flavours: REMOTE1 `st`, `@BDC ST` / `@BDC ST2` text, and `@EJL ID` (device ID). Reply layouts are still unread. The `ff 00 c0/c2` triplets are unexplained.

### Status request selector (`FUN_10003f70` in EBPLPT5; ev_625ef666...)
Observed mapping of request id -> request text and two small byte parameters (names of the parameters unknown; they look like reply-prefix/field lengths): `0x10010003` -> `"@BDC ST\r\nST:"` with params (12, 12), or `"@BDC ST2\r\n"` when the caller passes flag 1; `0x10010002` and `0x10010004` -> `"@EJL STATUS CODE="` with params (13, 10); `0x10000005`/`0x10000006` -> the two short binary strings from the previous section. Also a `"@BDC PS\r\nST:"` literal at 0x10032840 (referenced from 0x1000406d, not decompiled). So the printer's status channel is a text request `@BDC ST` answered by a record starting `ST:` (binary/ASCII layout of the body unread), with `@BDC ST2` as an extended form. Next: decompile the consumer of the `ST:` reply (caller of `FUN_10003f70`) to get ink/status field offsets.

## ECHOAPI2 print engine = `E_JHMMD9.DLL` (4d seventh pass; correction of the earlier "utility module" guess; sha256 9145fad5...2f36, image base 0x674a0000)
**Identity (observed):** the export directory names it `ECHOAPI2.dll`; exports `InitJob, InitPage, TerminatePage, DestroyJob, ResetJob, TerminatePageEx, BandOutEx` (ev_38aa017e..., ev_2b10ea14..., ev_69429160..., ev_1efa24fa..., ev_0bbe1236...). `InitJob` allocates a 0x170-byte job object; `InitPage` (FUN_674a3a2c) fills page geometry and creates a 0x430-byte "page-out" object; `BandOutEx` (FUN_674a29e9) runs the halftone/band stage and then FUN_674a2962 emits band data; `TerminatePage` (FUN_674a2a94) finishes the page. The driver (`E_JMAI50`/`E_JDSP50`/`E_JJB050`) calls into this engine; the stream goes out through `DrvSplWritePrinter`.
**Emitter pattern (observed):** the stream is assembled from tiny functions that copy constants from `.data` into the output buffer and return the byte count. Verified ones (ev_ec9216c6..., ev_462143c5..., ev_2d349c66..., ev_e56f4dc0..., ev_9e5a0446..., ev_f20d1598..., ev_5ef62f86..., ev_422b4bd2..., ev_504ee967..., ev_917868f7...):
| function | bytes written | length |
|---|---|---|
| `FUN_674aeb6e` | `1B 40` (ESC @, reset) | 2 |
| `FUN_674aeec5` | `1B 28 52 08 00 00 "REMOTE1"` (enter remote mode) | 13 |
| `FUN_674aeedb` | `1B 00 00 00` (leave remote mode) | 4 |
| `FUN_674aee14` | `0C` (form feed) | 1 |
| `FUN_674aee24` | `0A` (line feed) | 1 |
| `FUN_674aef2c` | `4C 44 00 00` (`LD`, no data) | 4 |
| `FUN_674af28e` | `4A 45 01 00 00` (`JE`, job end) | 5 |
| `FUN_674af14b(x)` | `49 52 02 00 00 <x>` (`IR`) | 6 |
| `FUN_674af344(x)` | `44 50 02 00 00 <x>` (`DP`) | 6 |
Also in `.data` at 0x674b7444: `1B 2E` (ESC `.` raster, parameters written at emit time) and `1B 28 65 02 00 ..` (ESC ( e) and the `1B 01 "@EJL 1284.4\n@EJL     \n"` entry string at 0x674b746A.
**REMOTE1 command catalogue (observed table at 0x674b7484..0x674b7520; entries `<2 letters> <len16 LE> <data>`; the data length is the one declared by the driver; names mean nothing until confirmed):** `LD`(0) `CE`(1) `JE`(1) `SN`(1) then len-2 commands `CS PM CB PI NS PC TO IK AC PH IR PN DP NC`, then `SN`(3). Plus the ones seen earlier in other modules: `JS`(4), `ST`(2), `SM`(2), `st`(1), `TI`(8), `SS`(2), `JH`, `rj`, `VI`, `EX`, `ex`, `PP`.
**Job/page skeleton (decompiled, partial):** the job-start function `FUN_674a8d53` emits, in order: `ESC @`, `ESC ( R REMOTE1`, [`IR 02 00 00 x` if flag 0x08 of the capability word], [extra block `FUN_674a7d4e` if bit 0x8000000], [`DP 02 00 00 00`], [`LD 00 00`], [block `FUN_674a7e22` or `JE`], `ESC 00 00 00`. The page function `FUN_674a89bf` emits form feed / line feed plus a `REMOTE1` block around page setup. Flags come from a per-model capability dword at object `+0x1dc..+0x1e0`, which is the next thing to decode (from the model tables).
**`ESC ( A` block (observed, ev_f24b7927..., ev_68c7b55a...):** `FUN_674aec3a(buf, src, n)` writes template `1B 28 41 09 00 00..` (header 5 bytes, 9 data bytes, returns 14), then overwrites data bytes from `src` (n <= 9). Only caller is `0x674a8ebf`, a third page/job-level routine; the meaning of the 9 bytes is not decoded.
**Raster writer chain (observed, partial):** `BandOutEx` -> `FUN_674a29e9` -> `FUN_674a2962` -> `FUN_674a6e2e` (band feeder: checks band height against limits, returns -0xcb on overflow; calls `FUN_674a5a42`, `FUN_674a5c35`, then virtual method at vtable+8 of the page-out object, which is the real `ESC .` emitter). `FUN_674ad8b6`->`FUN_674a6f88` only zero-fills the band buffer. The vtable+8 target and the `ESC .` parameter writer are still to be located (vtable of ctor `FUN_674a69cb`).
**Page-out object vtable (observed, ev_a6ec8612..., ev_f3667f9f...):** ctor `FUN_674a69cb` sets vtable `0x674a11bc` = [`0x674a6e08`, `0x674a592e`, `0x674a5dfb`, `0x674a6433`, `0x674a6f51`, `0x674a5bf9`, ...]. Slot 2 (`0x674a5dfb`, called as vtable+8 from `FUN_674a6e2e`) is the **band/pass scheduler**: it walks the band in groups of `this+0x3bc` nozzle rows, skips rows outside the printable window (`this+0x3dc..0x3e0`), and for each group calls `FUN_674ae4cc` (stages 1/3/4-byte-per-pixel plane buffers: pixel size 1-2 -> RGB triplets with 0xFF terminator, 3 -> 4 bytes with leading K plane byte, 4/7 -> RGB + K) and then `FUN_674ad8c6`, which calls an indirect writer `(**(*(this+0x124)) + 4)(rowsOut, rowsDone, this+0x128, this+0x13c)` and advances the row counter `this+0x138`. `FUN_674acf28` is a one-line indirect jump through `param+0x18`.
**Consequence (inferred):** the actual `ESC .` bytes and compression are produced behind **function-pointer callbacks** installed at run time (`this+0x124` writer object, `param+0x18` stage hook), so static xrefs from the template table cannot reach them. Next angle: find where those pointers are assigned (`FUN_674ade44` base-class ctor, `FUN_674a41e1` job init) or confirm on the wire by a real print once an `@EJL`/ESC/P-R capture exists.
**What remains for the raster path:** `FUN_674a2962` (the writer that emits `ESC .` blocks and compressed raster lines) and the halftone/pass tables; those decide pass count, nozzle layout and compression. Public ESC/P-R documentation says each `ESC .` block carries a compression flag, bits per pixel, resolution and the line count; **not yet verified here**.

## Derived / inferred (names from public Epson and IEEE conventions; unverified here)
- **CBT = Credit-Based Transport of IEEE 1284.4 ("Dot4")**: a multiplexing layer used on the local USB/LPT port, with sockets/services (`GetSocketID`, `GetServiceName`, `OpenChannel`, packet size). The driver therefore has four **protocol types** per port: 1 = CBT (1284.4), 2 = ESC/P-01, 3 = ESC/P-02, 4 = normal.
- Device identification on local ports is the standard **IEEE 1284 Device ID** string (`MFG:...;CMD:...;MDL:...`), requested by `EBGetDeviceID`; `CMD:` literal appears in the monitors.
- Status on local ports is requested with an **`@EJL`-prefixed or `@BDC ST2` command** written to the printer and the reply read back; ink levels, errors and maintenance state would be in the ST2 reply. (Open references document `ST2` replies; use them only as references, not as copied code.)

## Unknown
- exact bytes sent for ST2/EJL requests, framing (`ESC` prefix, `\r\n`) and reply field layout (ink levels, error codes);
- CBT service names/sockets and credit parameters used for the L365;
- which language the L365 print data uses (ESC/P-R raster expected from the `E_*`/`e0g*` Unidrv modules; not yet checked), and raw/port-9100 vs LPR use on the network path (ebpnet6 does not carry print data; print data goes through the Windows TCP/IP port monitor and the spooler).
- `ESCPAGES-0x` meaning (probably ESC/Page language variants used for other models).

## Next
1. `open_binary` `ebpmon25.dll`, `xrefs` the strings `@BDC ST2` (and `@EJL REQUEST STATUS=1`) to the builder and the reply parser; record bytes.
2. Decode the ST2 reply parser (ink levels/errors) and the DeviceID request.
3. Inspect `ecbteg.dll` for the 1284.4 command bytes (Init/OpenChannel/Credit) and the service name used for printing.
4. Identify the print-data language in `E_*` / `e0g*` modules (ESC/P-R framing, raster, compression).
