# Scanner transport: esdevif.dll / esispd.dll (4c, first pass)

Status: static-derived, unvalidated (no printer/scanner available).
Sources: `work/extracted/cab/Driver/Scanner/Driver/EsCore.cab/esdevif.dll`, `EsNet.cab/esispd.dll`, `L365.cab/ES0116.*`.

## Observed
- `esdevif.dll` (sha256 e4b22b1b...bc78) exports a generic device layer: `DDInitW, DDExit, DDOpen, DDClose, DDRead, DDWrite, DDIsReady, DDGetLastError, DDGetPortDescription, DDGetDeviceSubType, DDSetLockStatus` (ev_15013643...). `DDOpen` forwards to a C++ object created in `DDInitW` (ev_962c9b23..., ev_16b91c26...).
- It uses `DeviceIoControl` (USB through a kernel driver), `WNASPI32.DLL` (SCSI), `STI.DLL`, registry values `UseNetwork` / `Network Flag`, and loads `esispd.dll` (strings at 0x10025594, 0x100255ac; ev_4d4bf471...). Its own WSOCK32 imports are ordinals only; the real network code is in `esispd.dll`.
- `esispd.dll` (sha256 d86f111c...6d70, imports WS2_32 + KERNEL32 only) exports `ISDStartProbe, ISDStopProbe, ISDGetConnectIpAddress, ISDCreateHandle, ISDOpenScanner, ISDCloseScanner, ISDStartJob, ISDRead, ISDWrite, ISDGetIpVersion` (ev_f19fa7b0...).
- Connection code at 0x10005b00-0x10005e1f (disassembly, not the decompiler):
  - `socket(af, 1, 0)` with af = 2 (IPv4) or 0x17 (IPv6) selected by a version word: **SOCK_STREAM = TCP** (0x10005b2b-0x10005b33).
  - Address parsed with `WSAStringToAddressA`; `htons(0x749)` is stored as the port: **TCP port 1865** (0x10005d7e, 0x10005db9).
  - `WSAEventSelect` makes the socket event driven; the code handles `WSAEWOULDBLOCK` (0x2733) after a non-blocking `connect`.
  - Format string `%d.%d.%d.%d` and key `IPAddress` are present.
- `ES0116.idx` / `.idn`: model name "L365 Series" / "EPSON L365/L366 Series", id `ES0116`. `ES0116.dti` is a 2099-byte binary table (header `ES0116.dti`, then 32-bit fields); layout not decoded.
- `EsciRes.dll` (3.5 MB) is a resource DLL, not the command table: the only "esci" hit is its own file name.

## Derived
- The network scan channel is a TCP stream to the scanner's port 1865 (IPv4 or IPv6), consistent with the roadmap's earlier expectation. The command stream itself is written by callers through `ISDWrite`/`ISDRead`.

## Unknown
- ESC/I-2 command bytes, handshake and reply framing (callers of `ISDWrite`/`DDWrite`: likely `esdevcl.dll`, `esscncl.dll`, `ModUsd.cab` modules).
- USB side: IOCTL codes and endpoints (`DeviceIoControl` call sites in `esdevif.dll`; USB PID 08D2 from earlier notes).
- `ISDStartProbe` behaviour (discovery overlaps ENPC/SNMP findings in `izenstrmapi-dll.md`).
- `ES0116.dti/.hrd` field meanings.
- The exported ISD* wrappers dispatch through `FUN_10002b80`, a handle-table lookup (slot id to object, 10 slots); the Ghidra output for it is partial and was not relied on.

## Where the commands originate (string survey, observed)
- `esdevcl.dll` (EsCore.cab, 266 KB) names `DDRead/DDWrite/DDSetLockStatus/DDGetPortDescription` and `ISDOpenScanner/ISDStartJob/ISDRead/ISDWrite/ISDCreateHandle/ISDGetConnectIpAddress/ISDCloseScanner`, plus `SendCommandThread%08x`, `SCANNER `, `\ScanDataMappedFiles`, `\scantemp~%d.tmp`, `ADFEOT.raw`. It is the scanner command client and the consumer of both transports.
- `esscncl.dll`, `esdtr2.dll`, `ESDTR.dll` expose `DTR_GetResolutionList*` / `CScannerInfo` (capability/resolution side, not wire commands).

## Command framing in `esdevcl.dll` (4c second pass; derived from decompiler + disassembly)
Plumbing (observed): `FUN_10017460` (0x10017460) LoadLibraryW's `EsDevif.dll` next to the module and stores the DD* pointers in an object: `DDInitW +6, DDExit +0xa, DDOpen +0x12, DDClose +0x16, DDRead +0x1a, DDWrite +0x1e, DDGetPortDescription +0x22, DDGetLastError +0x2a` (ev_48a2e832...). `0x10017660` is `write(buf,len)` -> `DDWrite`, `0x100176a0` is `read(buf,len)` -> `DDRead`. The single send method `FUN_100216a0` (0x100216a0) calls the write wrapper and stores `GetTickCount()` in `this+0x18` (ev_ccea9600..., ev_4b2c552b...); it has 5 callers (0x1001407d, 0x1001543e, 0x10020ba7, 0x10021aa1, 0x100224b6).

**"IS" packet** (builder `FUN_10015380`, ev_d2f99508...; derived):

| offset | size | value |
|---|---|---|
| 0 | 2 | ASCII `I` `S` (0x49 0x53) |
| 2 | 1 | `param_1`, command/type byte (observed callers pass 0x10, 0x20, 0x21, 0x22) |
| 3 | 1 | `param_2`, sub byte (callers pass 0 or 1, one passes a variable) |
| 4 | 1 | 0 |
| 5 | 1 | 0x0C (header size = 12) |
| 6 | 4 | payload length, big-endian (the code stores `len>>24, len>>16, len>>8, len` at 6..9) |
| 10 | 2 | 0 (reserved) |
| 12 | n | payload (n = the 16-bit length argument) |

Total sent = n + 12 (16-bit). Packet is zero-initialised before filling. Callers (disassembly): `(0x20,0)` at 0x10014ab7, `(0x21,0)`/`(0x21,1)` at 0x1001516a/0x10015260, `(0x10,0)` at 0x10015340, `(0x22,x)` at 0x10015c2f, `(0x22,1)` at 0x10015dc8 and 0x10016038.

**"NT" packet** (`0x10020ac0`, ev_ce1e6594...; derived): same 12-byte header idea with magic `N` `T` (0x4E 0x54), byte 2 = `param_1`, byte 3 = 0, byte 5 = 0x0C, length at 6.., then up to two optional single-byte parameters at offset 12/13 (lengths +1 each) before the payload. The decompiled length bytes look garbled (Ghidra stack-variable overlap); verify against the disassembly at 0x10020b00-0x10020ba7 before using.

**Third packet kind** at 0x100224b6: 0x0E bytes sent, two single-byte fields at +0x0C/+0x0D. **0x10021aa1**: sends a fixed 0x4A4-byte buffer (object field +8). Neither decoded yet.

Not established: what each type byte means (0x10/0x20/0x21/0x22), reply framing (the two `DDRead` call sites 0x10021701, 0x10021df1), and whether IS/NT are the same on USB and TCP. "IS"/"NT" and the 12-byte header are consistent with the network-side protocol seen by `ISDWrite` but the TCP stream content itself was never observed.

## Next
0. (partly done) Open `esdevcl.dll`; find callers of the `DDWrite`/`ISDWrite` imports (GetProcAddress by name) and the `SendCommandThread` body for the command constants.
1. `xrefs` on `esdevif.dll` `DeviceIoControl` for the USB IOCTLs.
2. Decompile `esdevcl.dll` / `esscncl.dll` callers of `DDWrite`/`ISDWrite` to find command constants.
3. Look in `ModUsd.cab` / `ModExt.cab` for the L365 scanner module that builds the commands.
