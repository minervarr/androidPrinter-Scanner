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

## IS command table and reply framing (4c third pass; derived from decompiled callers)
Replies use the same 12-byte header: the client reads 12 bytes (`FUN_100216e0(this, buf, 0xC)`), validates them with a virtual method (vtable +0x68, returns 0xA6 on failure), takes the payload length from header bytes 6..9 big-endian, allocates and reads that many bytes (`FUN_10015790`).

| IS type / sub | Sender (address) | Payload | Reply handling | Meaning |
|---|---|---|---|---|
| `0x20 / 0` | 0x100149f0 (ev_445d378d...) | two big-endian u32 (param_1, param_2) + caller data | status stored in `this+0x2e` | data write with an (a, b) header (likely address/offset + length; semantics unknown) |
| `0x21 / 0` | 0x10015100 (ev_2f348a35...) | optional 7 bytes `01 A0 04` + u32 BE (from `this+0x3e`), sent only when `FUN_10015f40()` is true; else empty | reads reply; payload `06` (len 1) = OK, else error 0xAE | command with an ACK reply (`0x06`) |
| `0x21 / 1` | 0x10015250 (ev_1cd8b07e...) | empty | reads reply header + payload (length from header) | query: returns a payload block |
| `0x10 / 0` | 0x10015330 (ev_96a383a0...) | empty | none read here | no-payload command; same dispatcher also routes type 1 with sub 0x0C / 0x19 through a virtual method (+0x6C) |
| `0x22 / 0` | 0x10015a00 (ev_d9d67bf8...) | built by `FUN_10015ca0` from three encoded segments plus a 4-byte header word | status in `this+0x2e` | composite parameter block (likely scan settings); encoder not decoded |
| `0x22 / 1` | 0x10015d70 (ev_7151bb86...) | `FUN_10015ca0(1, 1, {0x18, 0}, ...)` | status in `this+0x2e` | parameter block selected by id 0x18 (not decoded) |

Observed constants: ACK byte `0x06`; error codes used by this layer include 0xA6 (bad reply header), 0xA8 (allocation), 0xAA (unsupported call), 0xAE (reply not ACK), 0xAC (no buffer). Type/sub meanings above are labelled by shape, not by any vendor symbol: **names are our inference**.

**Record encoder** `FUN_10015ca0(a, b, data, len, &out, &out_len)` (ev_ea720acc...; derived): output = `u32 BE a` | `u32 BE b` | `data[len]`, `out_len = len + 8` (16-bit). The `0x20` payload header and the `0x22/0` block are built from this record type (the `0x22/0` block concatenates a 4-byte BE word and three such records, then wraps the whole in one more record before the IS header). So the scan parameter payload is a nested list of `(a, b, data)` records; the field meanings (a, b) are unknown.

## Remaining packet kinds (4c fourth pass; derived)
- **`0x22/1` with record `(a=1, b=1, data=[0x04])`**, sender 0x10015fe0 (ev_696f14b0...): the same shape as the earlier `0x22/1` sender, which uses `data=[0x18]`. So `0x22/1` carries a one-record "select parameter id" payload; ids seen so far: 0x04 and 0x18.
- **The 0x4A4-byte buffer** (sender 0x10021a80, ev_4b67000e...): the object's prebuilt 1188-byte buffer (`this+8`, error 0xAC if null) is sent verbatim with no IS header added here, so it presumably already carries one; it is the **job/scan-parameter block** (inference from position in the flow, not from a name). The reply loop after it is the clearest picture of reply semantics:
  - Read a 12-byte reply header and validate it (vtable +0x68; failure = 0xA6).
  - **Header byte 2 (type) = `0x82`**: final reply, leave the loop. **`0x84`**: an interim status packet; anything else = error 0xA7.
  - For `0x84`, the payload length is header bytes 6..9 BE; read it, switch on its first byte: `1` -> call a virtual method (+0x18) with value 2 (progress/continue); `2` -> error 0x93; `3` -> error 0x97 only when the model-class byte at `this+5` is `'G'`; `0x10` -> 0x94; `0x11` -> 0x95; `0xFF` -> 0x96; other values leave the loop. Then read the next 12-byte header.
  - After the loop the final payload must be exactly 8 bytes (else 0xA9); if any byte is non-zero (byte 4 is allowed to be 0x04), error 0xA4. All-zero (modulo byte 4's 0x04) means success.
  So **replies mirror requests: a 12-byte header with a reply type byte (`0x82` final, `0x84` interim) followed by `len` bytes; the final status is an 8-byte flag field.**
- **"NT" 14-byte packet** (0x10022430, ev_25bb4750...): bytes `4E 54 11 00 | 00 0C | 00 00 00 02 | 00 00 | b1 b0` = magic `NT`, type `0x11`, sub 0, header size 0x0C, payload length 2, payload = two caller bytes (`param[1]`, `param[0]`). Sent only if capability bit 1 of the global flags at `0x1003b6a0` is set. If the first caller byte is 0, a reply is read (12-byte header + payload) and its first two payload bytes are returned. So `NT` is a second, capability-gated command family with the same 12-byte frame (type `0x11` here; the generic builder at 0x10020ac0 takes any type byte and up to two optional parameter bytes before the payload).

## Command object, vtable and the legacy single-byte commands (4c fifth pass; derived)
Object layout (constructor `FUN_10013b30`, ev_d5c497df...): vtable `0x1003390c`; `+4` byte flag (opened); `+5` **current command byte**; `+8` zeroed 0x4A4-byte buffer (the job block sent at 0x10021a80); `+0x1c/+0x20/+0x24/+0x28` reply buffer, read offset, size, and the command byte it belongs to; `+0x2a` = 300 (default, unit unknown); `+0x2e` last status/error code. The vtable (ev_f4f1024c...) has 48 entries; relevant ones: [6] `0x10022430` = the `NT 0x11` sender, [7] `0x10013ca0`, [11] `0x10013ef0`, [23] `0x10020ac0` = the generic `NT` builder, [25] `0x10021360`, [26] `0x10022350` = reply-header validator, [27] `0x10014580`.

- **`0x10013ca0(cmd)`** (ev_f95254c2...): if `cmd == 0x06` return OK without sending; otherwise call `NT`-builder `(type=1, cmd, 0, no payload)` i.e. **`NT 01 .. <cmd>`** carries the byte `cmd` as a legacy command; if `cmd == 0x18` call vtable[25] afterwards (cancel/reset path). The `0x06` and `0x18` constants are the ASCII ACK and CAN control codes, consistent with the classic ESC/I handshake (inference).
- **`0x10013ef0(buf, n)`** (ev_15164d2d...): reads `n` reply bytes for the current command `this+5`. For the command bytes **`?` (0x3F), `F` (0x46), `G` (0x47), `I` (0x49), `f` (0x66), `q` (0x71), `0xE2`** the reply is fetched once into the reply buffer by `FUN_10021760` and then served in slices (offset at `+0x20`); for any other non-zero command bytes it reads directly with `FUN_100216e0`. If the command is `G` and the read fails, `this+5` is cleared.
- Reading: the IS family looks like the new framed (ESC/I-2 style) channel and the NT family is the older ESC/I command set tunnelled in the same 12-byte frame; command bytes `F`/`G`/`I`/`f`/`q`/`?` are therefore the first targets for status/identity/capability decoding. (Inference; naming by comparison with public ESC/I references is allowed but must not copy code.)

## Reply pump (vtable[25] 0x10021360, ev_7334ec73...; derived)
Loop: read 12-byte header, validate (vtable[26] 0x10022350, else 0xA6), take payload length (bytes 6..9 BE), switch on header byte 2 (reply type). Two reply-type sets depending on object byte `this+6` (mode flag):
- mode 0: `0x81` = short reply (<= 2 bytes), `0x83` = **bulk data chunk**, `0x84` = interim status.
- mode 1: `0x88` = short reply, `0x89` = bulk data chunk, `0x84` = interim status.
- `0x82` = final reply (seen in the job-block sender).
Short reply: payload byte `0x06` (ACK) = OK; `0x15` (NAK) accepted only after a data transfer whose first 6-byte sub-header had flag `0x20` in its second byte; anything else = error 0xAE.
Bulk data chunk (`0x83`/`0x89`): allocates a 32 KB (0x8000) scratch buffer; in mode 0 the first 6 bytes of the payload are a sub-header (byte 1 bit `0x20` = last block) and the rest is image data, read in <= 0x8000 slices. (Here the data is discarded into the scratch buffer; the real image consumer is a different path, still to find.)
Interim status `0x84` payload byte (via FUN_10021f60): 1 = continue (vtable[6] called with 2), 2 -> 0x93, 3 -> ignore, 0x10 -> 0x94, 0x11 -> 0x95, 0xFF -> 0x96. The variant at 0x100220b0 additionally maps 1 -> 0x92, 3 -> 0x97.
Meaning of the error numbers 0x92-0x97 is not known from this DLL (likely cover-open / paper / ADF / busy classes; to be matched with `esscncl.dll` message tables).

## API surface of esdevcl.dll (observed)
Exports only `PMQueryInterface` (returns global `DAT_1003b690`, the plugin-manager object), `PMQueryHwInfoW` (calls its vtable +0xA0), `PMSUInterfaceW`, `DllMain` (ev_ae3994c5..., ev_9242b586..., ev_61650529...). All scan operations are therefore reached through that object's vtable by `esscncl.dll` / `esui.dll`; mapping that vtable (setters for resolution, area, colour, start scan) is the remaining route to the job-block layout. It is a large C++ surface; reverse-deriving it from callers is slow compared with the open ESC/I references.

## `DeviceIoControl` use in `esdevif.dll` (observed in disassembly; names are from public Windows headers)
Three call sites: 0x10013969, 0x10013e6e (IOCTL `0x00041018` = `IOCTL_SCSI_GET_ADDRESS`, 8-byte output buffer), 0x10014147 (IOCTL `0x0004D004` = `IOCTL_SCSI_PASS_THROUGH`, input structure 0x2C bytes = `sizeof(SCSI_PASS_THROUGH)` on x86, output 0xCC; the CDB bytes set before the call are `0x12 ... 0x24`, an INQUIRY with allocation length 36). So this DLL's IOCTL use is the **SCSI-class path (device lookup + INQUIRY)**, not a vendor-specific USB bulk protocol. Together with `WNASPI32.DLL` and `STI.DLL` imports, the USB/SCSI scanner path goes through Windows SCSI/STI/WIA plumbing; **USB endpoints for the L365 are still unknown** and may live in the WIA/STI minidriver (`ModUsd.cab`: `esw2ud.dll`, `eswiaud.dll`, `esxw2ud.dll`, `esxwiaud.dll`) or the kernel driver, not here.

## Next
0. (partly done) Open `esdevcl.dll`; find callers of the `DDWrite`/`ISDWrite` imports (GetProcAddress by name) and the `SendCommandThread` body for the command constants.
1. `xrefs` on `esdevif.dll` `DeviceIoControl` for the USB IOCTLs.
2. Decompile `esdevcl.dll` / `esscncl.dll` callers of `DDWrite`/`ISDWrite` to find command constants.
3. Look in `ModUsd.cab` / `ModExt.cab` for the L365 scanner module that builds the commands.

## Pass 6: legacy ESC/I commands over the NT frame (esdevcl.dll, sha256 7c8f081e...f0c5; ev_71f8204d..., ev_e6f95443..., ev_be06004d..., ev_f460ddc9..., ev_f4f1024c...)
**NT builder `0x10020ac0`** (decompiled on the fly; exact layout, observed): `4E 54 <type> 00 | 00 0C | <len32 BE> | 00 00 | [param_2 if non-zero] [param_3 if non-zero] [payload]`. `len` = number of optional parameter bytes present + payload length. So a one-byte command is the 13-byte frame `NT 01 00 00 0C 00000001 0000 <cmd>`.
**Vtable methods of the command object** (vtable `0x1003390c`; entries read from memory):
| idx | address | role |
|---|---|---|
| 7 | 0x10013ca0 | send one raw byte `cmd` as `NT(1, cmd)`; `0x06` (ACK) is swallowed, `0x18` (CAN) triggers an extra call (vtable idx 25 = reply pump) |
| 8 | 0x10013d00 | if no job-block pending, call reply pump (idx 25) |
| 9 | 0x10013db0 | **send an ESC command**: calls NT builder as `(type=1, param_2=0x1B, param_3=cmd, data, len)` -> payload `1B <cmd> <data>` |
| 10 | 0x10013d30 | **send an FS command**: `(type=8, param_2=0x1C, param_3=cmd, data, len)` -> payload `1C <cmd> <data>`; for `W` after a pending job it first flushes the job block |
So the Windows driver speaks **classic ESC/I** (ESC- and FS-prefixed single-letter commands) wrapped in NT frames, **not** ESC/I-2 text commands.
**Buffered "parameter" commands:** in method 9, the ESC letters `A B C D H K L M N Q R Z d g m s t z` (0x41 0x42 0x43 0x44 0x48 0x4B 0x4C 0x4D 0x4E 0x51 0x52 0x5A 0x64 0x67 0x6D 0x73 0x74 0x7A) do **not** go on the wire immediately: they set the object's "pending" flag (`+4`), remember the command (`+5`) and are appended to the 1188-byte job block via `FUN_10020bc0(cmd, data, len)`. The block is sent verbatim by `FUN_10021a80` when the command letter `G` (0x47, start scan) or `p` (0x70) arrives (and for FS `W`). Letters `@ ( ) w` clear the block first (`@` = reset). Every other letter (e.g. `I F f ? q`) is sent immediately as `NT(1, 1B <cmd>)`.
Consistency check with the documented classic ESC/I command set (public SANE `epson` backend; derived): `A` scan area, `R` resolution, `C` colour mode, `D` data format/bit depth, `H` halftone, `Z`/`M`/`B`... gamma/colour correction, `G` start scan, `I` identity, `F`/`f` status/condition, `@` reset. The exact byte layout of the 0x4A4 block (what `FUN_10020bc0` stores per letter) is the next static target.

## Pass 7: the 1188-byte scan job block, fully mapped (esdevcl.dll `FUN_10020bc0` + 18 setters; observed from decompiler, ev_1c06caf6..., ev_d2364a75..., ev_d5f405f9..., ev_990d3a97..., ev_5b270ead..., ev_06599152..., ev_4825ff75..., ev_e1013112..., ev_2c60fe37..., ev_8ca0e005..., ev_e633839a..., ev_7c17aac8..., ev_900a8544..., ev_98d19658..., ev_6db3f11d..., ev_80bccd77..., ev_67e64ac1..., ev_567a6586...)
On the first parameter letter, `FUN_10020bc0` initialises the block header `4E 54 02 00 | 00 0C | 00 00 04 98 | 00 00` (**NT type 2, payload 0x498 = 1176 bytes; total 1188 = 0x4A4**), all other bytes zero. Each setter validates the argument length (wrong length or null -> error `0xAB`; unknown letter -> `0xAA`), sets one **presence bit** in a flag byte, and stores the value at a fixed offset. All offsets are from the start of the 1188-byte buffer (header included). The block is sent as-is when `ESC G` (start) or `ESC p` arrives.
| ESC letter | arg len | presence bit | value offset | note |
|---|---|---|---|---|
| `D` | 1 | `[0x0c]` b0 | `0x14` | data format (public ESC/I `ESC D`) |
| `C` | 1 | `[0x0c]` b1 | `0x15` | colour mode (`ESC C`) |
| `K` | 1 | `[0x0c]` b2 | `0x16` | |
| `L` | 1 | `[0x0d]` b0 | `0x1c` | |
| `Z` | 1 | `[0x0d]` b1 | `0x1d` | |
| `Q` | 1 | `[0x0d]` b2 | `0x1e` | |
| `B` | 1 | `[0x0e]` b0 | `0x24` | |
| `s` | 1 | `[0x0e]` b1 | `0x25` | |
| `M` | 1 | `[0x0e]` b2 | `0x26` | |
| `t` | 1 | `[0x0e]` b3 | `0x27` | |
| `g` | 1 | `[0x0f]` b0 | `0x2c` | |
| `d` | 1 | `[0x0f]` b1 | `0x2d` | |
| `N` | 1 | `[0x0f]` b3 | `0x2f` | |
| `R` | 4 | `[0x10]` b0 | `0x34` | resolution (`ESC R`, two 16-bit values in the public protocol) |
| `H` | 2 | `[0x10]` b1 | `0x38` | |
| `A` | 8 | `[0x10]` b2 | `0x3a`..`0x41` | scan area (`ESC A`, four 16-bit values in the public protocol) |
| `m` | 9 | `[0x10]` b3 | `0x42`..`0x4a` | u32, u32, u8 |
| `z` | 0x101 | `[0x12]` b0 / b1 / b2 / b3 | `0xA4` (R/r), `0x1A4` (G/g), `0x2A4` (B/b), `0x3A4` (M/m) | 256-byte gamma-style table; first argument byte selects the channel (`R G B M`, either case), table = next 256 bytes. `0x3A4 + 0x100 = 0x4A4` = end of block |
Unused presence bytes seen in the code: `[0x11]` (never set by these setters), bit 3 of `[0x0d]`/`[0x0f]` bit 2 not used. The value sizes, the flag layout and the total (`0x4A4`) are consistent, so the block layout is **complete as to structure**; the *meaning* of each value (what code means "colour" or "300 dpi") is not yet decoded from the binary and is only suggested by the public ESC/I command letters.
Consequence for `epsonctl`: a scan request is "build this block, set the presence bits, send `NT 01 ... 1B 47` after it" and can be encoded and unit-tested without hardware; the value meanings still need the live device or `esscncl.dll` callers.

## Pass 8: session start, banner, capability flags, `this+6` (esdevcl.dll; session 4)

Evidence: `ev_69b04aea...` (0x10014d40 decompile), disassembly of `0x10014d40`, `0x10013db0`, `0x10013d30`, `0x10022430`, `0x10017600` (objdump on the DLL; file offset == RVA for .text), `ev_70a5edd...`, `ev_b42c4b3...`. All derived (static), unvalidated on the wire except where marked.

**Banner = session start (slot 47, `0x10014d40`, vtable `0x1003390c`+0xbc).**
1. `0x10017600(transport)` opens the transport (calls the transport object's open callback at `+0x12`, sets `this+4`... on the *transport* object, not the command object).
2. The host then **sends nothing**; it reads an unsolicited 12-byte header, validates it (vtable slot 26 `0x10022350`, else error `0xA6`), takes payload length from header bytes 6..9 (BE) and reads the payload.
3. **Header byte 4 is a capability byte** (observed on the wire in session 3 as `30` in `IS 90 00 30 0C ...`). Global `DAT_1003b6a0` = `0x07`; if `byte4 & 0x20` -> `0x27`; if `byte4 & 0x10` -> `|= 0x10`. So the printer's `0x30` gives `0x37`.
   - bit 0x02 gates `NT 0x11` (slot 6, `0x10022430`);
   - bit 0x20 (`FUN_10015f30` returns `flags>>5 & 1`) selects the extended path in the ESC sender `0x10014690` (cmd `0x06`/`0x18` handling) and in the pump.
4. Banner payload (`01 02 00 00 00` idle, observed): bytes 0-1 BE = protocol version (`0x0102`; `&0xFFF0` compared with `0x100`: above -> warn 0x81, below -> 0x82, flags only), **byte 2 = state**: `0x00` idle/OK (flags are set); `0x80`/`0x81` busy -> `0x10014fe0` parses the holder record, returns `0x88` (matches the observed busy banner `01 02 81 00 01 01 00 04 <ip>`); `0x82` -> return `0x90`; `0xFF` -> return `0x91`.
   Return codes `0x88/0x90/0x91` are **host-side error codes**, not wire types. Do not confuse them with wire reply type `0x90`.

**`this+6` = wrapper mode of the last command sent (not a session state).**
- ctor sets it 0. `FUN_10013db0` (ESC-mode sender, vtable method) sets `this+6=0`; `FUN_10013d30` (FS-mode sender) sets `this+6=1`.
- ESC sender: cmd byte `X` -> `NT builder(type=1, param2=0x1B (ESC), param3=X, payload)`; FS sender: `NT builder(type=8, 0x1C (FS), X)`. This is why `NT type 1` = ESC and `NT type 8` = FS.
- Reply pump (`0x10021360`) expected reply types by mode: `+6==0` (ESC): `0x81` (data? ack/short, <=2 bytes payload), `0x83` (data stream), `0x84` (status/event); `+6==1` (FS): `0x88`, `0x89`, `0x84`. Any other wire type (e.g. `0x90`) falls to error `0xA7` in the Windows stack: **the Windows stack never expects a type-0x90 reply to an ESC command**.
- Reply type `0x84` payload byte 0 (via `0x10021f60`, requires payload length 1): `1` -> host answers with `NT 0x11` payload `02 00`-style ack (slot 6, arg 2); `2` -> host error `0x93`; `3` -> ignore; `0x10` -> `0x94`; `0x11` -> `0x95`; `0xFF` -> `0x96`; others -> `0xAE`.

**ESC sender details (`0x10013db0`, derived).** Index table for cmds `'A'..'z'` (0x41..0x7A): cmds `A B C D H K L M N ...` (table value 0) use the "buffered setter" path (`0x10020bc0`: they write into the 0x4A4 job block, `this+4=1`, nothing is sent). Cmds with table value 1 (including `E F G I J O P ...`) are sent immediately as `NT 01 1B <cmd>`; if a job block is pending (`this+4 != 0`) and cmd is `G` (0x47) or `p` (0x70), the job block is flushed first (`0x10021a80` = NT type 2 frame, 1188 bytes). Cmds `@ ( ) w` clear the job block first. `'I'` (0x49) is an immediate command: **`NT 01 | 1B 49` is exactly what the Windows stack sends for ESC I.** Our probe was therefore byte-correct; the unexpected part is the device's `0x90` reply type.

**`NT 0x11` (slot 6, `0x10022430`, gated by flag bit 0x02; derived).** Frame `4E 54 11 00 | 00 0C | 00 00 00 02 | 00 00 | <param[1]> <param[0]>`. If the 16-bit param is zero the host reads one reply (12-byte header + payload) and returns the first two payload bytes in `param[2..3]`: a **query**. A nonzero param is send-only. Not yet known what the query returns; this is the only capability-gated pre-command exchange found.

**Unknown (still):** meaning of wire reply type `0x90` (payload `A0` in our probe); whether the device requires `NT 0x11` query or another step (e.g. a mode switch via `IS 0x10`) before it answers ESC commands with `0x81/0x83/0x84`; whether the PM interface (`PMSUInterfaceW`, `0x100206f0`) op sequence (ops 0..0x12) calls slot 47 then `NT 0x11` first. The caller chain of slot 47 goes through global object `0x1003b680` (`FUN_1001f090`); its class vtable is not yet identified.

## Pass 9: PMSUInterfaceW op map (esdevcl.dll; observed pseudocode, ev_eefb0578..., ev_5e0e5a4f..., ev_8e5e58de..., ev_93e8ba30..., ev_f8282969...)
All derived from static decompilation, unvalidated on the wire.
- `PMSUInterfaceW(op, arg, buf)` (0x100206f0) forwards to the interface object `DAT_1003b690`: op 0 -> vtbl[+0x08](buf[0..2]) (open with 3 values); op 1 -> vtbl[+0x18](0); op 2 -> [+0x1c]; op 3 -> [+0x28](arg, buf); op 4 -> [+0x24]() result into buf; op 5 -> [+0x0c]; op 6 -> [+0x10]; ops 7/8 -> [+0xb8](1 or 2); ops 9/10/11 -> [+0xbc](0/1/2, buf); op 0x12 -> [+0x14]() and returns a code `0x201a` or `0x1fffc` (0x201a + 0x1dfe6).
- Interface vtable is at `0x10033fb8` (entries read: slot 44 `0x1001f090`, 45 `0x1001f0c0`, 46 `0x10020560`, 47 `0x10020580`). `FUN_1001f090` (slot 44) is a guarded forwarder to the command object `DAT_1003b680` slot 47 (the banner/session-start routine of Pass 8); slots 46/47 (`0x10020560`/`0x10020580`) are thin forwarders to `DAT_1003b680` vtable[1]/[2]. The command object `DAT_1003b680` is destroyed in `FUN_1001e870` (its vtable `0x10033fb8` base `0x10034098`).
- Not established: which op the application calls first, and whether `NT 0x11` (slot 6, capability bit 0x02) is part of the sequence. The only static evidence of a pre-command exchange remains the `NT 0x11` query (Pass 8); there is no evidence that it is mandatory before ESC commands.
- Decision: the scanner probe stays blocked. The one open item that decides whether a third probe is safe (what the Windows stack sends between the banner and the first ESC command) is not answered by static analysis so far.

## Pass 10: the open routine builds one of several command classes (esdevcl.dll; observed pseudocode, ev_6f596266..., ev_8cee8c90..., ev_fdffbebc...)
- `DllMain` (attach) creates the interface object `DAT_1003b690` = `FUN_1001e800` (0xaca bytes) and the error sink `DAT_1003b694` = `FUN_10009600`. `PMSUInterfaceW` op 0 -> `FUN_1001e980` -> **`FUN_1001fb60(this, devInfo, outStatus, ...)`**, the real open.
- `FUN_1001fb60` first decides USB vs network from `FUN_10020360`/`FUN_10013b10(this+8)`. For the **network branch** it creates the transport object (`FUN_10017460`, 0x442 bytes -> `DAT_1003b688`, or `FUN_10017710`/`FUN_10017990` -> `DAT_1003b68c`), runs `FUN_100203c0` (connect), then builds the command object `DAT_1003b680`: **`FUN_1001d3a0` (0x14b2 bytes)** or, when model type `this+0x74` is 1/3 and `DAT_1003b6a0 & 4`, **`FUN_10019e60` (0x1a7e bytes)**; in both cases it then calls the transport-side vtable slot `+0x4c` with **300** (the lock/timeout seconds seen in the SANE-style lock `0x0000012C`). USB branches use `FUN_10023de0`, `FUN_1000e680`, `FUN_10007bb0`, `FUN_1001e6e0`.
- After construction it calls command-object slots `+0x74(devInfo)` and `+0x78(this+8)`, then returns success. **No packet is sent inside this open routine** apart from the connect and the banner read implied by `FUN_100203c0`; so the Windows stack's first wire action after the banner is whatever the application calls next (ops 1..0x12).
- Open items: (a) which class `FUN_1001d3a0` / `FUN_10019e60` is and whether its first command is `NT 0x11` or an `IS` lock; (b) the first op the scanning client (`escndv` / TWAIN) calls after op 0. Scanner probe still blocked on (a).
- `FUN_1001d3a0(this, isNetwork)` (ev_537d090d...) derives from base `FUN_10023de0`, sets vtable `0x10033d34`, and stores a **wire-protocol object at `this+0x14ae`**: `FUN_10016060` (0x194a bytes) when `isNetwork == 1`, else `FUN_10013b30` (0x32 bytes). The `+0x4c(300)` call in Pass 10 is made on that protocol object. Next static step: decompile `FUN_10016060` (network protocol object) and map its first command-sending methods; that class, not `FUN_1001d3a0`, is where an `IS`/`NT` exchange following the banner would live.

## Pass 11: network protocol object vtable (esdevcl.dll; observed, ev_9465fcfe..., ev_71d78a9d..., ev_d85b02d8..., ev_7e18368f...)
- `FUN_10016060` (network protocol object, 0x194a bytes) calls base ctor `FUN_10014560`, sets vtable **`0x100339fc`**, zero-fills two buffers (0x500 and 0x1400 bytes at +0x42 and +0x542) and sets `+0x1946 = 0x10`.
- Vtable entries (index: address): 0 `0x100160c0`, 1 `0x10016630`, 2 `0x10016150`, 3 `0x10016230`, 4 `0x10016640`, 5 `0x10016660`, 6 `0x10016240`, **7 `0x10014690` (the ESC-mode sender of Pass 8)**, 8 `0x10016690`, 9 `0x100147b0`, 10 `0x100147f0`, 19 `0x10014d30`, 21 `0x10015f50`, 23 `0x10015330`, 24 `0x100156b0`, 26 `0x10015570`, 27 `0x10014830`, 47 `0x1000a390` (full table in the commit that added this pass). Slot 6 (`0x10016240`) is only a setter of `this+0x3a`; the `NT 0x11` slot of Pass 8 (`0x10022430`) belongs to a different class, so **Pass 8's slot numbers refer to a sibling class (vtable `0x1003390c`), not to this one**.
- `0x10014d40` (the banner/session-start routine of Pass 8) has **no resolved callers and is not in this vtable**: it is reached through a different class's vtable or by a data reference. Which class reads the banner for the network path is therefore unresolved; this keeps the scanner probe blocked.
- Static tracing of the scanner session is now at the same diminishing-returns point as the print-side loader: further progress needs either dynamic observation of the Windows stack (a PC capture of a real scan) or an explicit decision to risk a third probe.

## Pass 12: owner of the banner routine (observed byte search, ev_c7623f84..., ev_fd8209ab...)
- `0x10014d40` is stored at `0x100339c8` = vtable `0x1003390c` + 0xbc (slot 47), confirming Pass 8's slot number. Vtable `0x1003390c` is written only by `FUN_10013b30` (the 0x32-byte object constructor, 0x10013b61) and `FUN_10013be0` (0x10013bff). `FUN_10013b30` is the constructor used for the `isNetwork != 1` branch in `FUN_1001d3a0` (Pass 10), and a 0x32-byte object of the same size is the transport created at `DAT_1003b68c` in the open routine.
- So the banner/session-start routine and `NT 0x11` (slot 6) belong to the **0x32-byte transport-side protocol class (vtable 0x1003390c)**, not to the 0x194a-byte object (vtable `0x100339fc`) of Pass 11. Which of the two is used for TCP depends on `FUN_10013b10(this+8)` (not yet decoded: which return value means network); the wire evidence (an `IS` banner sent unsolicited on TCP 1865, read by 0x10014d40's logic) points to the 0x1003390c class being the TCP one.
- Remaining blocker for a safe third probe is unchanged: what the application sends between banner and first ESC command. `NT 0x11` (capability bit 0x02) is the only candidate and is gated on a bit the L365 banner sets (`0x30` -> flags `0x37`, bit 0x02 set), so a probe of `lock -> NT 11 00 00 -> read all -> unlock -> banner` remains the planned minimal test.
