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

## Next
0. Open `esdevcl.dll`; find callers of the `DDWrite`/`ISDWrite` imports (GetProcAddress by name) and the `SendCommandThread` body for the command constants.
1. `xrefs` on `esdevif.dll` `DeviceIoControl` for the USB IOCTLs.
2. Decompile `esdevcl.dll` / `esscncl.dll` callers of `DDWrite`/`ISDWrite` to find command constants.
3. Look in `ModUsd.cab` / `ModExt.cab` for the L365 scanner module that builds the commands.
