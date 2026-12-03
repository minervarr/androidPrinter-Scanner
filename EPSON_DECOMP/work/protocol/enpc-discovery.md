# ENPC discovery (EpsonNet Setup framework), static-derived, unvalidated

Source: `extracted/zip/Network/EpsonNetSetup/Resources/Framework/enres200.dat` (ENCM container).
Dump: `protocol/enres200.tokens.txt`, made by `tools/encm_dump.py` (flat tokens; tree structure not yet resolved).

## Observed (decoded constants, token offsets in enres200.dat)
| Constant | Value | Offset |
|---|---|---|
| `Port_ENPC` | **3289** (UDP, module `ENMDENPC` over `ENMDSock`, `socketMode` UDP, `castType` broadcast/unicast) | 0xd48d |
| `Address_Broadcast` | `255.255.255.255` | 0xd4ae |
| `LocalNetworkTTL` | 1 | 0xd4be |
| `DefaultProbe_RetryCount` / `_RetryInterval` | 3 / 10000 (unit not stated; ms is likely) | 0xd4d0 |
| `CablelessSetupProbe_RetryCount` / `_RetryInterval` | 1200 / 500 | 0xd50b |
| `RebootPolling_*` | max timeout, recv interval 5000, timeout list `-1,5000` | 0xd555 |
| Modules | `ENMDProbe`, `ENMDExecFunc`, `ENMDRebootPolling`, `ENMDENPC`, `ENMDSock` | 0xd5c6 |

Packet-format ids (`ENPC.<class>_<function>`): 00_0000, 0005, 0007, 0008, 0010, 0017, 0040, 0041, 0052, 0056-005A, 0064, 0065, 0069, 006B, 006C, 0080, 0081, 0093, 0094, 0096, 0100, 0110, 0111; 01_0001; 02_0000/0001; 03_0000/0001; 04_0000; 05_0000/0011/0013; 07_0000/0010/0020/0030/0100.
The functions map to the ids: `CheckUnicast_*` 0010, `GetSupportInformation_*` 0100, `GetListInfo_*` 0005/0008/0017/0007/0041, `GetPowerMgmtState_*` 0041, `ExecutePowerMgmtCommand_*` 0111, `GetDetail_Unicast` 0064, `IsWLanSetting` 0069, `IsSetupInfo` 006B.
Format 00_0000 (device info reply) fields: NICName (String 32), NICTYPE (ULong), NICVersionH (UShort), NICVersionF, NICProtocol, NICEnableProtocol (Byte), SupportDevice (default 0).

## Derived
- Discovery = a UDP broadcast on port 3289 with TTL 1, a short reply window and 3 tries. Replies carry the NIC and device info fields above. That is the "find the printer" feature for the Android app, without SNMP.
- The `ENPC.00_xxxx` ids look like (class, function) pairs, and the sent packet likely carries them in a header.

## Unknown (do not guess)
- The packet **header** (magic, length, command encoding, byte order). It is not in the container. Next: the `CENPCPacketFormat::MakePacket` and `CENPCField::MakePacket` code in `enstrma.dll` (string refs at 0x101f4ac8) and the ENPC send path.
- Field offsets and sizes beyond the first ones (the container layout beyond name/size/type is unresolved).
- Whether the L365 answers ENPC (needs a printer).

## Header hunt, progress (2026-12-02)
- Observed: no `EPSON` magic exists as a code constant in `enstrma.dll` (byte search 45 50 53 4F 4E hits only path/vendor strings), and it is not NOT-encoded in `enres200.dat`.
- Observed: `FUN_100862c0` (CENPC::Request, call site 0x100862f5) is a generic loop over a packet list (events `EVENT_START_PACKETLIST`, `EVENT_DONE_ONE_PACKET`) that dispatches to a virtual method at vtable +0x60. `FUN_10087b10` (CENPCPacketFormat loader, 0x10087bd0) builds formats from the container nodes `deviceType`, `function`, `propertyPath`, `version`, `forceEncrypts`, `SendDataFormat`, `RecvDataFormat`.
- Derived: the header is probably produced by the virtual at +0x60 (a `MakePacket` implementation) or by `CENPCPacket`. Not yet read.
- Alternative route: the ENPC wire format is documented indirectly by the container's `SendDataFormat`/`RecvDataFormat` entries (`IS`/`is` tags). Next: resolve the node tree in `tools/encm_dump.py` so those entries can be read per format.

## Container survey (2026-12-02)
- Observed: only `enres200.dat` and `E_UPNFL0.DAT` are `ENCM` (protocol script) containers. `enres300..315.dat` start with `ENEE` and are not NOT-encoded text; they are likely encrypted UI/string resources (not analysed).
- Observed: in `enres200.dat` most `Field` entries carry only a name (and `propertyPath` like `ENPC.00_0010.IPAddress`); explicit `size`/`type` appear only on the first few fields of 00_0000 (`NICName` String 32, `NICTYPE` ULong, `NICVersionH` UShort, `NICProtocol`/`NICEnableProtocol` Byte). Types seen: String, ULong, UShort, Byte, IPAddress, Reserved. So byte widths for most fields are not in this file's text tokens; they may be encoded in the binary bytes my text tokenizer treats as separators (`?` lines), which needs the real loader to read reliably.
- Decision pending: continue reversing the loader (high effort) versus relying on standard protocols for the Android app (SNMP/mDNS/IPP/raw 9100) and using ENPC only as an optional extra.

## RESOLVED (2026-12-02): ENCM container format and packet header
Status: static-derived, unvalidated against a device. Tools: `tools/encm_to_xml.py`, `tools/enpc_layout.py`.

### ENCM container = serialized XML DOM (observed by decoding; both files decode with a balanced element stack)
- 0x00 `ENCM`, version u32 LE = 1; zero padding to 0x50 (header fields at 0x40 not interpreted).
- 0x50: **string table**, entries are 1-byte length + bytes, terminated by a zero-length entry. Tag and attribute names are stored plain; **attribute values are stored bitwise-NOT**.
- Then `02` decl-version and `03` encoding (u16 BE length + text; `1.0`, `utf-8`), then the node stream, all u16 big-endian:
  `10 idx` start element, `11 idx` end element, `20 name val` attribute (value NOT-decoded), `22 name` attribute with empty value (inferred), `30 len bytes` text node (whitespace).
- A trailer after the stream (zero byte at 0xd409 in enres200) holds more data (name/offset tables, strings `IsFY08`, `ENCMScripts.ens`) not decoded yet.
- Loader: class `CENCMApiConfig` (vtable 0x101f182c); `enstrma.dll` loads `.xml`, `.bin`, or an **embedded 102,285-byte ENCM image at 0x10255670** (carved to `protocol/carved/enstrma_embedded.encm`, decoded XML `enstrma_embedded.xml`: the `DIRECTSRC` GetData/SetData/Result templates for the SNMP-direct path). Loader entry FUN_1001f570.
- Decoded XML: `protocol/enres200.dat.xml` (ENPC for EpsonNet Setup) and `protocol/E_UPNFL0.DAT.xml` (driver side). Field layout tables: `protocol/enpc-formats.md` (41+32 packet formats).

### ENPC packet header (observed in code; partially resolved)
- Receive check FUN_10088dd0 compares the first 5 bytes with `EPSON` (so the magic is **"EPSON"**).
- Header writer FUN_10088c10 writes, in order: `EPSON` (5), packetType char (1), deviceType (1), deviceNumber (1; 0 when the target has none; `FF` is used for broadcast probe), then a 2-byte value (function id), and sets the data start offset to **0xE (14)**. So the header is 14 bytes; bytes 10..13 are not yet attributed (likely payload length and reserved), **unknown**.
- Packet types: `P` broadcast request, `Q` unicast request, `S`/`I` set requests (unicast/broadcast), replies are lowercase (`p`,`q`,`s`,`i`). In the XML `SendDataFormat packetType="IS"` and `RecvDataFormat packetType="pq"` list which request/reply letters share a layout.
- Field encodings: Byte 1, UShort 2, ULong 4, MACAddress 6, IPV4Address 4, String(size) fixed, NullString, LengthString, ByteArray, VarByteArrayBytePrefix, plus PasswordHash/CipherKey/WEPKeyInfo (Wi-Fi setup). Byte order of UShort/ULong is **unknown** (the XML does not say); check the Field expand/make code (0x1008e172 CENPCField::MakePacket/ExpandPacket).

### Consequence
Discovery and device info are now specifiable from static data: send `EPSON` + `P` to UDP 255.255.255.255:3289 with function 00/0000 (probe) or 00/0007, 02/0001 etc. (`GetListInfo_Broadcast`), parse `pq` replies with the field tables. Not validated; byte order and header bytes 10..13 still unknown.

### Byte order (observed in `CENPCField::MakePacket`, FUN_1008e130 @0x1008ef8a)
- Field data is placed at `lOffset = fieldOffset + 0xE` in the packet buffer (confirms the 14-byte header).
- Multi-byte values and length prefixes pass through WS2_32 ordinals 9 (`htons`) and 8 (`htonl`) before being copied, i.e. **big-endian (network order)**. Length-prefixed types use a u16 big-endian length (`htons`) or a 1-byte length depending on the field type id; fixed String fields are truncated or padded to `size`; NullString appends a 0 byte.
- The field type switch (ids 0..0x11) is not yet mapped to the XML type names, so per-type encodings above are only partly attributed. Unknown: the mapping, and the 0xFF filler appended after the field list (memset 0xff of 1 or 2 bytes unless a mode value is 2).
- Header bytes 10..13: still unattributed; field data begins at 14.

## Field-type ids and wire encodings (RESOLVED 2026-12-02, static)
Source: type-name parser `FUN_1008cb60` (0x1008cb60, string compares against the names; sets `CENPCField+0x1c` = type id and `+0x18` = default size) and the encoder switch in `CENPCField::MakePacket` (FUN_1008e130). Evidence: ev_fa238e39... (parser), ev_67369014... (encoder). Static only, unvalidated.

| id | XML type | Default size | Wire encoding written by MakePacket (observed) |
|----|----------|--------------|-----------------------------------------------|
| 0 | `Byte` | 1 | one byte, `size` bytes reserved |
| 1 | `ByteArray` | from `size` attr | raw bytes, truncated to `size`, field space is `size` |
| 2 | `NullByteArray` | 1 | raw bytes then a 0x00 terminator |
| 3 | `VarByteArray` | 2 | u16 big-endian length, then bytes |
| 4 | `VarByteArrayBytePrefix` | 1 | u8 length, then bytes |
| 5 | `String` | from `size` attr | text bytes truncated to `size`, field space is `size` |
| 6 | `NullString` | 1 | text then 0x00 |
| 7 | `VarString` | 2 | u16 BE length (text length only), then text |
| 8 | `VarStringBytePrefix` | 1 | u8 length, then text |
| 9 | `LengthString` | 2 | u16 BE length that **includes** the 2-byte prefix (len+2), then text |
| 10 | `IPV4Address` | 4 | 4 bytes |
| 11 | `MACAddress` | 6 | 6 bytes |
| 12 | `ULong` | 4 | `htonl`, big-endian |
| 13 | `UShort` | 2 | big-endian (helper FUN_1017f910 mode 2) |
| 14 | `LEUShort` | 2 | little-endian (same helper, mode 1) |
| 15 | `Password` | variable | u16 BE length + hashed/encoded bytes (via FUN_1008d3e0) |
| 16 | `CipherKey` | variable | u16 BE length + key bytes |
| 17 | `WEPKeyInfo` | variable | u16 BE bitmask of key slots, u8 key count, u8 key length, then key bytes concatenated |

Notes
- Derived: the encodings are inferred from the writer call order in the decompiler output; the reader side (`ExpandPacket`) was not cross-checked yet.
- After the field list, MakePacket appends 0xFF filler: `size = (field+0x20 != 0) + 1` bytes unless `field+0x20 == 2` (purpose of `+0x20` unknown; likely a terminator/pad mode attribute).
- Every fixed field is placed at `offset = fieldOffset + 0x0E`; variable fields advance a running offset (`lOffset`).

## Header bytes 8-13 (RESOLVED 2026-12-02, static)
Observed in the packet class vtable at 0x101f46f4..0x101f4740 (class methods, all in `enstrma.dll`):
- `FUN_10088c10` (header writer): clear buffer, append `EPSON` (5), append three single bytes (packet accessors +0x1c, +0x20, and the device number, taken from the target property when present), append one more field fetched via accessor +0x24, then set the buffer size to 0x0E (ev_3dd82162...). The decompiler garbles the last append; the 2-byte function id at offsets 8-9 is derived, byte order within it not confirmed.
- `FUN_10088cf0` (set length): writes `htons(totalSize - 0x0E)` at **offset 12** (2 bytes) (ev_2077e507...).
- `FUN_10088d50` (get length): reads 2 bytes at offset 12, `ntohs` (ev_dde07625...).
- `FUN_10088d80` (validate): invalid when `payloadLength + 0x0E != totalSize` (ev_f7cfd4ac...).
- `FUN_10088db0`: "has a full header" when size > 13 (ev_c6dbbe52...).
- `FUN_10088dd0`: compares the first 5 bytes with `EPSON` (ev_d481d1ce...). `FUN_10088e90`: reply type check, `(packetType - 0x20) == expected` i.e. reply = request letter + 0x20 (lowercase), ev_f1e42241...

Header layout (static-derived):

| Offset | Size | Field |
|--------|------|-------|
| 0 | 5 | `EPSON` |
| 5 | 1 | packet type letter (`P`,`Q`,`S`,`I`; replies lowercase = +0x20) |
| 6 | 1 | device type |
| 7 | 1 | device number (`FF` = broadcast) |
| 8 | 2 | function id (e.g. `0000`, `0010`) |
| 10 | 2 | **not written by the header writer** (zero if the buffer is zero-initialised; unverified, treat as reserved/0) |
| 12 | 2 | payload length, big-endian = total size - 14 |
| 14 | n | field data |

See also `analysis/izenstrmapi-dll.md`: the scanner DLL carries a plain-text copy of the ENPC definitions plus SNMPv1 request OIDs and an Epson SLP probe (`protocol/izenstrmapi-packetformat.xml`).

### Header writer re-read at instruction level (session 5; enstrma.dll `FUN_10088c10` @0x10088c10; ev_55ae8724..., ev_81e57016...)
Observed call sequence on the packet-buffer object (`ESI`, vtable `+0x30` = append(ptr, len), `+0x0c` = set write offset, `+0x20` = a reset/begin call at the start): append `"EPSON"` (5 bytes from 0x101f46b4); append 1 byte = `format->vtbl[+0x1c]()` (packet-type letter); append 1 byte = `format->vtbl[+0x20]()` (device type); append 1 byte = device number (taken from a helper object at `format->vtbl[+0x4c]()`: via its `vtbl[+0xcc]` when `vtbl[+4]() > 0`, otherwise the low byte of the `+0x4c` result); then one more append whose argument is `format->vtbl[+0x24](2)` (the 2-byte function id; the call passes a single value rather than pointer+length, so the exact width/encoding of this write is **not** proven); finally `set offset = 0x0E`.
Consequence: the writer explicitly produces only bytes 0..9 (`EPSON`, type, device type, device number, 2-byte function) and then jumps the offset to 14. **Bytes 10..13 are never written by this routine**, so they hold whatever the buffer was initialised with (likely zero, or a length/reserved word filled elsewhere). Not resolved; a codec must treat them as raw/reserved until a capture or the buffer-init code (`+0x20` call) is read. The ENPC codec is therefore deliberately **not** implemented in `epsonctl_core` yet.

### Header bytes 12..13 = payload length (observed assembly; ev_d6b32a18..., ev_0dd0bfda..., ev_fc8d2b5e...)
The packet-buffer vtable (slots at `0x101f46f0..`) holds the header writer `FUN_10088c10` (slot 5), the receive magic check `FUN_10088dd0` (slot 11) and, right after the writer, **`FUN_10088cf0` (slot 6)**: it takes the current packet size (`vtbl+8`), subtracts 0x0E, applies WS2_32 `htons` (import at `0x101ef250`) and stores the result as **2 bytes at offset 0x0C** (`vtbl+0x2c(offset=0xC, ptr, len=2)`). So **bytes 12..13 are a big-endian u16 payload length (total size minus the 14-byte header)**. Slot 7 (`0x10088d30`) just adds 0x0E to an offset argument (payload-relative accessor).
Layout now: `0..4 "EPSON"`, `5` packet-type letter, `6` device type, `7` device number, `8..9` function id (2-byte write; width inferred from the 14-byte layout), `10..11` **still unattributed** (never written by the header writer or the length slot; probably zero-initialised or reserved), `12..13` payload length BE, `14..` field data. Static only; not validated against a live reply.

### Bytes 10..11 are probably the result code (inferred) and the 00/0000 reply layout
The ENCM `RecvDataFormat` elements carry `result="0000"` / `"E000"` (2-byte hex) and a `packetType` filter; `SendDataFormat` has no result. The header writer leaves bytes 10..11 untouched on requests (zero = success), and no other header slot is unaccounted for, so **bytes 10..11 = result code, big endian (inferred, unvalidated)**. The `00/0000` reply payload is 62 bytes: NICName String(32), NICTYPE u32, NICVersionH u16, NICVersionF u16, MACAddress 6, NICProtocol u32, NICEnableProtocol u32, ENPCVersion, NICPhysicalType, EncryptionMode, EncryptionType (1 byte each), SupportDevice u32 (big endian per Pass "Byte order"). Implemented in `epsonctl_core` `enpc.c` (`ec_enpc_nic_info_parse`).

## Live validation 2026-12-03 (observed, one broadcast probe, authorised by the user)
- Sent one 14-byte request to UDP 255.255.255.255:3289: `45 50 53 4f 4e 50 00 ff 00 00 00 00 00 00` (`EPSON`, `P`, device type 00, device number FF, function 0000, result 0000, length 0000). Exactly one device replied within 4 s.
- Reply: 76 bytes = 14-byte header + 62-byte payload. Header `45 50 53 4f 4e 70 00 00 00 00 e0 00 00 3e`: type `p`, device type 00, device number 00, function 0000 (**confirms function id at bytes 8..9, BE**), **bytes 10..11 = `e0 00`** (not `0000`: so the result field is a status/format code, `E000` is a normal success-with-payload value for this device, not an error), **bytes 12..13 = `00 3e` = 62 (confirms the BE payload length)**.
- Payload begins with a NUL-padded 32-byte NIC name string (`EPE33301ENSNB`-style), consistent with the `00/0000` NICName String(32) layout; the remaining 30 bytes fit the documented field sizes. Identifiers in the payload (MAC) are intentionally not recorded.
- Consequences: decoders must not treat `result != 0000` as failure; the `00/0000` format applies to replies with result `E000` as well. Status: layout **validated live for the discovery request/reply**; other functions remain static-derived, unvalidated.
