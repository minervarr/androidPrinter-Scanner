# Live observations from the real L365 (first hardware contact, 2026-12-02)

Everything below was **observed on the user's own printer** over Wi-Fi/LAN (read-only requests; user approved reads and a dust-pattern scan with no paper). Personal identifiers (serial number, MAC, SSID, hostname, host IP) are deliberately redacted from this file because the repo is pushed to GitHub. The raw SNMP walk stays in the session scratchpad, not in the repo.

## Reachability and services
- Printer answers ICMP; TCP open: **80, 443** (web UI, `Server: EPSON_Linux UPnP/1.0 Epson UPnP SDK/1.0`), **515** (LPR), **1865** (scanner channel), **9100** (raw print). Closed/filtered: 631 (no IPP), 3289 (ENPC is UDP, not tested), 9101/9102.
- Static analysis predicted 1865 for scanning (`esispd.dll`, `htons(0x749)`): **confirmed**.

## Web UI (`http://<ip>/`)
- Root redirects to `/PRESENTATION/HTML/TOP/INDEX.HTML`; printer info at `/PRESENTATION/HTML/TOP/PRTINFO.HTML`.
- Model string `L365 Series`; firmware shown as `RD22IB 16.73` (matches SNMP `16.73.RD22IB`). Status text "Available.".
- Ink: four tanks (C, M, Y, BK) each drawn as `<div class='tank_3rd'>`; the level is a CSS class, no number in the HTML. All four were `tank_3rd` (presumably the top band) while the ST2 level byte below was `0x69` for all four. **Mapping `tank_3rd` <-> `0x69` is a coincidence of one sample, not established.**

## SNMP v1, community `public` (UDP 161; own stdlib client)
- `sysDescr` = "EPSON Built-in 11b/g/n Print Server"; `hrDeviceDescr.1` = "EPSON L365 Series".
- Standard Printer-MIB marker-supplies (`1.3.6.1.2.1.43.11.1.1.*`) and `43.12`, `43.18`: **empty**. Ink must come from the Epson subtree.
- Epson enterprise subtree `1.3.6.1.4.1.1248` returns 242 objects. Branches: `1.1.3.1.*` network/print-server settings (address, mask, gateway, name, Wi-Fi), `1.2.2.*` printer.
- `1.3.6.1.4.1.1248.1.2.2.1.1.1.1.1` = IEEE 1284 device ID:
  `MFG:EPSON;CMD:ESCPL2,BDC,D4,D4PX,ESCPR1,END4;MDL:L365 Series;CLS:PRINTER;DES:EPSON L365 Series;CID:EpsonRGB;FID:FXN,DPN,WFA,ETN,AFN,DAN,WRA;RID:00;DDS:022500;ELG:0E64;`
  -> the printer advertises **ESCPR1 (ESC/P-R)**, BDC (status), D4/D4PX (Dot4), ESCPL2, END4. This confirms the print-language guess from the static analysis.
- `...1.2.2.2.1.1.2.1.{1..4}` firmware versions `16.73.RD22IB[.FY14]`; `...3.1.{1..4}` names `Main FW`, `Firmware`, `ROM1`, `ROM2`.
- `1.3.6.1.4.1.1248.1.2.2.1.1.1.4.1` = **the live `@BDC ST2` status record (110 bytes)**, readable by anyone on the LAN with no print channel needed.

### `@BDC ST2` record layout (observed; field meanings for 0x01/0x0f partly derived)
Framing (observed, sums exactly): `"@BDC ST2\r\n"` + `u16 LE length (=0x0062, 98)` + 98 bytes of fields, each `id(1) len(1) data(len)`.
Sample (serial redacted as `58`):
```
40 42 44 43 20 53 54 32 0d 0a | 62 00 |
01 01 04 | 06 02 01 00 | 0f 0d 03 03 01 69 04 02 69 05 03 69 01 00 69 |
10 03 01 09 4e | 13 01 01 | 19 0c 00 00 00 00 00 75 6e 6b 6e 6f 77 6e |
24 02 00 00 | 28 04 ff 01 00 00 | 2f 01 01 |
36 14 ff ff ff ff ff ff ff ff 27 42 00 00 89 42 00 00 7a 01 00 00 |
37 05 02 00 00 00 00 | 40 0a 58 58 58 58 58 58 58 58 58 58
```
| id | len | observed value | reading |
|---|---|---|---|
| 0x01 | 1 | `04` | printer status; printer was idle and the web UI said "Available". Epson public docs list 04 = idle (derived, not verified against other states) |
| 0x06 | 2 | `01 00` | unknown |
| 0x0f | 13 | `03` + 4 x `{a b c}` = `03 01 69`, `04 02 69`, `05 03 69`, `01 00 69` | ink table: first byte = entry size 3. Second byte of each entry runs 01,02,03,00 = C,M,Y,BK order of the web page (**inferred**). Third byte `0x69` equal for all (full tanks?). First byte (3,4,5,1) unknown |
| 0x10 | 3 | `01 09 4e` | unknown |
| 0x13 | 1 | `01` | unknown |
| 0x19 | 12 | `00 00 00 00 00 "unknown"` | contains the ASCII text `unknown`; meaning unknown |
| 0x24 | 2 | `00 00` | unknown |
| 0x28 | 4 | `ff 01 00 00` | unknown |
| 0x2f | 1 | `01` | unknown |
| 0x36 | 20 | `ff`x8, `27 42 00 00`, `89 42 00 00`, `7a 01 00 00` | three LE u32: 16935, 17033, 378 (counters? unknown) |
| 0x37 | 5 | `02 00 00 00 00` | unknown |
| 0x40 | 10 | ASCII, printer serial number | **identifier; never committed** |
Next: vary printer state (cover open, paper out, low ink) to label fields; cross-check with the static ST parser once found.

## Scanner channel, TCP 1865 (observed on the wire)
- The scanner **speaks first**: on connect it sends an `IS` frame `49 53 80 00 30 0c <len32 BE> 00 00 <payload>` (type `0x80`, header byte 4 = `0x30`, byte 5 = header size 0x0C). Idle banner payload (len 5): `01 02 00 00 00`.
- Replies to a request use type `0xA0 + request type` (`a0` for `20`, `a1` for `21`) with header byte 4 = `0x30`.
- **Lock request** `IS 21 00 00 0c 00000007 0000 | 01 a0 04 <u32 BE>` -> reply `IS a1 00 30 0c 00000001 0000 | 06` (ACK). So `0x21/0` is a lock/acquire with a u32 argument (timeout; meaning of 0 unknown) - this matches static finding "payload `01 A0 04` + u32".
- **Data write** `IS 20 00 00 0c 00000014 0000 | u32 len=0x0c | u32 replyLen=0x40 | "INFOx0000000"` -> reply header `IS a0 00 30 0c 00000040 0000` (payload length = the reply length I asked for). The 64-byte body did not arrive within 0.7 s; this is **not yet understood** (not resolved before the session ended; a retry hit the busy state below).
- `0x21/1` sent without a lock: connection closed by the scanner.
- **Busy banner**: with another/own session holding the scanner, the banner payload becomes `01 02 81 00 01 01 00 04 <ipv4 of holder>` (len 12), after which the scanner closes the connection. The holder address was this host.
- Hazard found: my lock used `u32 = 0`. After my session ended unread, the scanner kept reporting this host as the holder for >3 minutes. **Do not send a lock with timeout 0 again** until the unlock/expiry behaviour is understood; always read the full reply body and send unlock `21/1`.
- ESC/I-2 command framing is only a hypothesis here (the open-source SANE `epsonds` backend uses 4-letter commands such as `INFO` + `x` + 7 hex digits inside type-0x20 writes); this is a lead, not an observation.

## Second lock incident and what it taught (same day)
- After a power cycle the banner returned to idle (`01 02 00 00 00`), so **the lock is held in the scanner and only a power cycle cleared it**.
- Retried with `lock(timeout=10)` -> ACK (`a1 ... 06`), then `20/0` with `u32 len=12, u32 replyLen=0x1000, "INFOx0000000"`. **No reply header at all within 10 s** (earlier run with replyLen=0x40 got an `a0` header with payload length 0x40 and no body). An unlock sent while that request was pending timed out, and the scanner went back to the busy banner (holder = this host) and stayed there. An unlock from a fresh connection is ignored (connection closed right after the busy banner).
- Conclusions: (1) lock timeout argument does not release the lock after a session ends in a bad state; (2) never send an unanswered `20/0`; (3) **the Windows scanner modules contain no ESC/I-2 text command strings (`INFO`, `CAPA`, `STAT`, ...)**, so the `INFOx0000000` request had no support in the driver's own protocol and should not be repeated. The driver's `20/0`, `22/0`, `22/1` blocks use binary `(u32 a, u32 b, data)` records and NT-framed legacy single-byte commands instead (see `scan-network-esispd.md`).
- Next hardware step must be driven by those driver frames (e.g. the `NT` legacy identity commands `I`, `F`, `?`) after a fresh power cycle, and each session must end with a verified unlock and a banner check.

## Reference cross-check: SANE `epsonds` network code (derived, GPL-2 source read for protocol facts only; nothing copied)
Source read: `epsonds-net.c`, `epsonds-cmd.c`, `epsonds-cmd.h` (sane-backends, GitLab). Facts, each matching or refining what the Windows driver analysis and the live banner showed:
- Header: `'I' 'S' <cmd hi> <cmd lo> 00 0C <u32 BE size> 00 00`. For cmd high byte `0x20` the size field is `payload + 8` and an 8-byte data header `u32 payload_len, u32 expected_reply_len` precedes the data (matches the driver's `0x20/0` "(a, b) + data" and my live frames). `0x21xx` frames carry no data header.
- `0x2100` lock: payload `01 A0 04 00 00 01 2C` (so the u32 is `0x0000012C` = 300; probably seconds) -> ACK `06`. `0x2101` unlock: **no reply is read** (an empty read after unlock in my first run was therefore normal, not a failure).
- A **separate read-request frame** exists: `IS 20 00 00 0C 00000008 0000 | 00000000 <u32 BE length>` asks the scanner to send `length` more bytes of the pending reply.
- ESC/I-2 text commands inside `0x20/0` writes: 12-byte request `"%4.4sx%07x"` = command, `x`, 7 hex digits of parameter length: `INFOx0000000`, `CAPAx0000000`, `STATx0000000`, `RESAx0000000`, `FIN x0000000`, `CAN x0000000`, `TRDTx0000000`, `IMG x0000000`; with parameters `PARAx...`, `MECHx...`. Reply = 64-byte header `<cmd>x<7 hex len>#...`; a busy device answers `#nrdBUSY` (INFO is retried up to 4 times, 2 s apart). The announced data block is then fetched with the read-request frame.
- Session end: `FIN x0000000` (retried up to 10 x on BUSY/IO error, 5 s apart), then the unlock frame.
- Lessons for my earlier lock incidents (inference): the scanner holds the lock until a clean `FIN` + unlock; leaving a request unread or the session half-finished strands it. The Windows driver files contain no `INFO`/`CAPA` text, so for this model the text commands are a hypothesis to test, not an established fact.

## Third session: first NT-framed ESC/I probe (after the user restored the printer)
- Banner returned to idle (`01 02 00 00 00`). Lock (timeout 300) -> ACK `06`.
- Sent `NT 01` frame carrying `1B 49` (ESC I): `4e 54 01 00 00 0c 00000002 0000 | 1b 49`.
- **Reply (observed):** `49 53 90 00 30 0c 00000001 0000 | a0` - an `IS` frame of type `0x90` with a 1-byte payload `a0`; then the scanner **reset the TCP connection** (no further data, unlock could not be sent).
- Afterwards the banner was idle again, i.e. the abrupt close released the lock (unlike the earlier unread-reply incidents).
- Reading (inference, unverified): `a0` is a status/error byte (the static notes list 0xA4-0xAE as error codes), so a bare `ESC I` over `NT` outside a proper session start is rejected and the connection dropped. Type `0x90` is a new reply type not in the earlier table. Do not retry ESC F/f blindly; find the session-start sequence in `esdevcl.dll` first.

## ST2 field labels from the vendor parser (session 5; static, `eputy397.dll`; ev_c17347ab..., ev_722e181a..., ev_9767c4fa..., ev_2aa9c845..., ev_ed8401bf..., ev_52fff2c2..., ev_b5c4725d..., ev_96caf1c2...)
Parser location (observed): `FUN_100168a0` finds `"@BDC ST2\r\n"` (else legacy `"@BDC ST\r\n"`; sets `this+4` = 1 or 0) and calls `FUN_1001682a`, which walks a 12-byte-entry table at `0x10001fd0..0x10002070` and calls `FUN_100166cd(this, id, slot)` per entry; that switch stores each field into the status object. Framing matches our codec (prefix, u16 length, `id len data`). A second walker `FUN_1000fc1a` iterates the same fields calling `FUN_1000fadc`, which for **id 0x04** scans its bytes as ASCII letters (`D` sets a flag at `+0x124` of a sub-object; `Q`, `R`, `S`, `T` clear globals).
| field id | stored at (`this+`) | form | notes |
|---|---|---|---|
| 0x01 | 0x0C | 1 byte | printer status (observed 04 idle); matches Pass note |
| 0x02 | 0x10 | 1 byte | error/second state byte (absent from our idle sample) |
| 0x03 | 0xD4 | 1 byte | (absent in sample) |
| 0x0C | 0xD8 | u16 (len must be 2) | (absent) |
| 0x1D | 0xDC | 1 byte | (absent) |
| 0x0E | 0xE0 | big-endian int, any length | (absent) |
| 0x0F | table at 0x18, 3 dwords/entry, max 16 | **ink table**: data[0] = entry size (3 in our sample), then entries `(colour/slot id, index, level)`; level byte 0 -> 0, `'w'`/`'r'` (0x77/0x72) -> -3, `'n'` (0x6E) -> -2, other values kept (observed 0x69 for all four tanks; scale unproven) | strongest label: ink |
| 0x04 | copied to +0xE8 (<= 0x40 bytes) | list of condition bytes: `0x42` sets `+0xE4`; `0x10..0x1F` marks ink slot (b-0x10) as error (-1); ASCII `D/Q/R/S/T` handled by `FUN_1000fadc` | **error/condition list**; absent while idle (observed) |
| 0x2F | `+0x128 = 0` on presence | presence flag | observed `01` in sample |
| 0x31 | 0x12C | 1 byte | (absent) |
| 0x06 | 0x130 | u16 (len 2, bytes swapped) | observed `01 00` |
Not handled by the vendor parser table (so not needed for status): 0x10, 0x13, 0x19 (observed `00 00 00 00 00 "unknown"`), 0x24, 0x28, 0x36, 0x37, 0x40 (serial). Their meaning stays unknown; they are likely used by other modules or are informational. Colour ids in the sample ink table are 03, 04, 05, 01 in that order; mapping colour id to C/M/Y/K is **unknown** (the four web-UI tanks are C, M, Y, BK in that order, which suggests but does not prove 03=C, 04=M, 05=Y, 01=BK).

## Probe 2026-12-03: lock -> NT 11 -> unlock (observed, authorised by the user: "just do what you need")
Sequence on TCP 1865 (scanner address taken from an ENPC reply, not recorded): read banner (idle `01 02 00 00 00`) -> lock with timeout 30 (not 0) -> ACK `49 53 a1 00 30 0c 00000001 0000 | 06` -> sent `NT 11` query `4e 54 11 00 00 0c 00 00 00 02 00 00 | 00 00` -> **reply `49 53 90 00 30 0c 00000001 0000 | a0`** (type `0x90`, 1-byte payload `a0`; same as the earlier `NT 01 | 1B 49` probe) -> unlock `IS 21/1` (header only, no payload) sent -> fresh connection banner **idle again** (`01 02 00 00 00`), no lockout, no power cycle needed.
- Conclusion: the `0x90/a0` reply is a generic device answer to any `NT` frame sent inside the lock session, not specific to ESC I. It is **not** the query result expected from `NT 11` (first two payload bytes). So on this firmware `NT` frames are not the accepted command carrier after a lock, or a different step/mode precedes them; this differs from the Windows-stack reading in Pass 8 (derived) and is now the observed fact.
- The unlock and fresh banner confirm that a short, fully read exchange with an unlock in a `finally` path does not strand the lock (contrast with the unread-reply incidents above).
- Next (hypothesis, unvalidated): the ESC/I-2 path (`IS 20` data frames with the `INFOx0000000` text command, cf. SANE epsonds) is the real command carrier; earlier attempts there got no reply body, so the missing piece may be the exact request length / read-request frame (`IS 20/0 ... 00000000 <len>`, see SANE notes above). Do this only with the same safe wrapper (short timeouts, unlock in `finally`).

## Probe 2026-12-03 (second): ESC/I-2 `INFO` over the lock (observed)
- Lock (timeout 30) -> ACK; sent `IS 20 00 00 0c 00000014 0000 | 0000000c 00000040 | "INFOx0000000"`; device answered header `IS a0 00 30 0c 00000040 0000` (reply length 0x40) but **no body arrived within 8 s**; a read-request frame (`IS 20 ... 00000008 0000 | 00000000 00000040`) got **no reply within 8 s**; unlock sent; fresh banner then showed **busy with this host as holder** (`01 02 81 00 01 01 00 04 <ip>`).
- **The 30-second lock timeout self-healed:** a banner poll showed idle (`01 02 00 00 00`) at the first check, 10 s later (about 35 s after the lock). So a short lock timeout bounds the damage of a stuck request; this is why the probe must never use 0 or 300. No power cycle needed.
- Interpretation (unvalidated): `INFO` is accepted at the `IS 20` layer (reply header present, length 0x40) but the body is not delivered, as in the earlier session; the device may need the request in a different state (for example a prior `IS 21` variant, or a body-read frame with a different sub-code). The Windows driver has no `INFO` text, so this ESC/I-2 path remains a hypothesis, and further guessing on the wire has diminishing value; the remaining credible source is a capture of the Windows stack (or Gadgetbridge-like ESC/I-2 traffic from another client).

## Probe 2026-12-03 (third): NT 11 without a lock (observed)
Banner (idle) -> `NT 11 00 00` frame immediately, no lock -> **connection reset by the scanner** (no reply); fresh banner afterwards idle. So an `NT` frame outside a lock session is rejected by dropping the connection, and inside a lock session it is answered with `IS 90 ... a0`. Neither path yielded a valid `NT` answer; the commands that work on the wire so far are `IS 21/0` lock (ACK `06`), `IS 21/1` unlock, and the `IS 20` write layer (header only). No state is left behind by the no-lock attempt (safe to repeat).

## Probe 2026-12-03 (fourth): classic ESC/I as an `IS 20/0` write WORKS (observed)
Sequence: banner (idle) -> lock `IS 21/0` timeout 30 (ACK 06) -> `IS 20 00 00 0C <u32 BE cmdlen+8> 0000 | <u32 BE cmdlen> <u32 BE expected reply len> | <raw ESC command>` -> reply header `IS A0 00 30 0C <u32 BE n> 0000` + n body bytes -> unlock `IS 21/1` (finally). This is the carrier the earlier probes missed: raw classic ESC/I bytes, **not** `NT` frames and not the SANE-epsonds `INFOx...` text. The expected-reply length in the request must equal what the device will send (4 for the 4-byte header, 23 for header + 19).
| Command | expected len | Reply body (observed) | Reading (inferred) |
| --- | --- | --- | --- |
| `ESC I` (1B 49) | 23 | `02 02 13 00 | 44 37 52 4B 00 52 2C 01 52 58 02 52 B0 04 41 D8 27 D8 36` | STX, status 02, u16 LE data len 0x13 (19), identity data starting `D7` (level 'D', rev 7); rest is a record list (`R` entries) not yet decoded |
| `ESC ?` (1B 3F) | 32 | `02 02 1C 00 | "EPSON   PID 08D2        1.00"` (28 bytes) | model/PID 08D2 (matches the USB PID) and firmware text `1.00` |
| `ESC F` (1B 46) | 4 | `02 02 00 00` | status reply with 0 data bytes |
| `ESC f` (1B 66) | 4 | `02 02 2A 00` | header announcing 42 data bytes (body not fetched yet) |
Not tried: `ESC q`, `ESC L` (a probe with `ESC L`, which is a set command, got no body and left the lock held until it timed out about 35 s later; a banner poll then read idle again, so no power cycle is needed). Do not send set-type commands without a reply plan. Next: fetch `ESC f` body, decode the `ESC I` record list, then `ESC C`/`ESC D`/`ESC Z`-style scan parameters per the public ESC/I references, one command at a time with an unlock in `finally`.
Codec: `ec_esci_write_build` and `ec_esci_reply_parse` in `esci_frame.h`, tested with these vectors.

## Probe 2026-12-03 (fifth): set commands and a printer hang (observed)
- `ESC f` full body (expected len 46): `02 02 2A 00 | 01 00 00 00 00 00 00 00 00 00 00 00 C0 D8 27 D8 36 00 00 00 00 00 00 00 00 00 00 00 50 49 44 20 30 38 44 32 20 20 20 20 20 20 20 20` (42 data bytes; ends with the ASCII `PID 08D2` padded). `ESC I` data reads (inferred): `D` `7`, then `R 2C 01` / `R 58 02` / `R B0 04` = supported resolutions 300, 600, 1200 (u16 LE), `A D8 27 D8 36` = max area 10200 x 14040 px at 1200 dpi.
- Set commands answer a **1-byte ACK 06** when the expected reply length is 1 (`ESC C 01`, `ESC C 13` both ACKed). The earlier `ESC L` stall was an expected-length mismatch, so "expected length = real reply length" is the rule.
- `ESC q` with expected 4 produced no body (stall, healed by the lock timeout).
- I then sent `1B 40 13` (ESC @ plus a stray byte, a scripting mistake: the `:1` suffix was parsed after an unspaced hex string) and `1B 44 08`; the second got no reply, and about two minutes later the printer no longer answered ping or TCP 1865 at all (observed). Likely a firmware hang from the malformed input; a power cycle by the user is needed. Lesson: never send bytes that are not a whole known command; keep the script's command table explicit.

## Probe 2026-12-03 (sixth): FIRST COMPLETE SCAN (observed)
Printer/scanner back after the power cycle (banner idle). Full session on TCP 1865, every step ACKed:
`IS 21/0` lock (30 s) -> setters, each as TWO `IS 20/0` writes (command then parameter, expected reply 1, answer `06`): `ESC C` / `13` (RGB), `ESC D` / `08` (8 bit), `ESC R` / `4B 00 4B 00` (75 dpi x 75 dpi), `ESC A` / `00 00 00 00 98 00 98 00` (origin 0,0, size 152 x 152 px) -> `ESC G` (expected reply 4) -> `02 0A C8 01` = STX, status 0x0A, u16 LE data length 456 (= 152 px x 3 bytes) -> read 456 bytes of RGB pixels (an `IS 20/0` write with empty command and expected length 456) -> host sends `06` (expected reply 4) -> next 4-byte header, repeat. 152 lines were received, then no further header (end of image); unlock `IS 21/1`; banner idle afterwards.
- `ESC A` with 150 x 150 was **NAKed (15)**; 152 x 152 ACKed (multiple-of-8 size, inferred).
- Earlier hang: `ESC D 08` as ONE write of 3 bytes never answered; the setters are two-step (command, then parameter). The `ESC @ 13` stray-byte scripting error is the likely cause of the earlier hang.
- Result: 152 x 152 RGB image of the flatbed (white paper with specks), values 123..255. Pixel data is plain interleaved RGB.
Codec: `ec_esci_cmd_build`, `ec_esci_param_res`, `ec_esci_param_area`, `ec_esci_data_header_parse` (tested with these bytes). Driver script: `epsonctl/tools/scan_probe.py`.

## Probe 2026-12-03 (seventh): larger areas at 150 dpi (observed)
Same session as the first scan (RGB, 8 bit), `scan_probe.py`. Results: 304x304, 1240x304, 304x1752, 800x1752 and 1240x1000 all completed (lines of 912, 3720, 912, 2400, 3720 bytes; line count equals the requested height; no further header after the last line = end of image). **1240x1752 (the full A4 at 150 dpi) returned `02 82 00 00` to `ESC G`** (status 0x82, data length 0) twice, after about 9 s, with the unlock still clean. Pixel counts: failing 2.17 Mpx, passing up to 1.4 Mpx. Hypothesis (unverified): a scan-area/total-size limit in the device, or the status 0x82 means an unsupported area at this resolution; try 1240x1400/1240x1500 to bisect, or the same area at 75 dpi or 300 dpi. A client session killed mid-scan leaves the lock held until the 30 s timeout (banner busy with this host), then idle again.
Throughput: one line per round trip (about 0.1 s); a 1752-line page takes about 3 minutes with this driver, so a C driver should pipeline the ACK with the next read.

## Probe 2026-12-03 (eighth): area limit and strip scanning (observed)
150 dpi RGB: 1240x1400 (5.2 MB of pixel data) failed (no valid header), 1240x1752 failed with status 0x82 earlier; 1240x1000 (3.7 MB) and 800x1752 (4.2 MB) passed. So the device rejects a single `ESC G` area whose data exceeds roughly 4.2 to 5.2 MB (inferred; exact cap not bisected). `ESC A` NAKs areas outside the device maximum for the chosen resolution (1240x1752 at 75 dpi is out of range: NAK 15, expected). **Workaround observed to work: strip scanning.** `ESC A` with a non-zero y origin (`0,880,1240,872`) returned 872 lines of 3720 bytes, so a full page is scanned as several strips of at most ~4 MB and concatenated. `scan_probe.py` takes an optional y origin as its 5th argument.

## Probe 2026-12-03 (ninth): full A4 page scanned as two strips (observed)
Planned with `ec_scan_strips(1240, 1752, 3)`: strip 1 = y 0, 1072 lines; strip 2 = y 1072, 680 lines (both 3720 bytes/line, 150 dpi RGB). Joined image 1240x1752, no visible seam (blank white sheet with specks). A strip requested while the printer was still printing my test page returned no data (`lines 0`); the same strip succeeded once the printer was idle (SNMP status 3). So the scanner and printer engines share a busy state: do not scan during a print job (observed once, cause inferred).

## Probe 2026-12-03 (tenth): C session driver validated live (observed)
`epsonctl-scan` (core `ec_scan_run` + POSIX TCP transport) scanned 304x304 at 150 dpi and then a full 1240x1752 page at 150 dpi in two strips; both returned `EC_SCAN_OK`, file sizes exactly header + w*h*3, scanner unlocked afterwards. The driver is not pipelined (about 3 minutes per full page).

## Probe 2026-12-03 (eleventh): `FS I` extended identity (observed read-only)
`IS 20/0` write of `1C 49` with expected reply 80 returned 80 bytes (expected 4 returns only the first 4 bytes `44 37 00 00`):
`44 37 00 00 | B0 04 00 00 | 4B 00 00 00 | B0 04 00 00 | F0 7F 00 00 | D8 27 00 00 | D8 36 00 00 | 00 x20 | 01 00 | "PID 08D2" + 8 spaces | "1.00" | 10 08 | 00 x12`.
Reading (inferred from values matching `ESC I`): `D` `7` level/revision; u32 LE 1200 (max resolution), 75 (min), 1200 (max y?), 0x7FF0 = 32752 (possibly a transfer/line limit), 10200 and 14040 (max width and height at 1200 dpi, same as `ESC I`); then model text and firmware `1.00`; trailing `10 08` flags unknown (candidate for ADF/duplex/lamp capability bits). Not yet found: the commands for document feeder/duplex selection and gamma. Candidate classic commands are `ESC e` (option/ADF control), `ESC Z`/`ESC z` (gamma), `ESC t`; each is a set command and needs the two-step ACK form with a confirmed parameter format before sending.

## Probe 2026-12-03 (twelfth): gamma setter accepted (observed)
`ESC z` (two-step form) -> ACK `06`; then 257 bytes (`'M'` + identity table 0..255) -> ACK `06`. The layout comes from the Windows job-block analysis (`z`: 0x101 bytes, first byte selects channel R/G/B/M). The same analysis confirms the other argument lengths used live (R 4, A 8, C/D 1). The `m` setter (9 bytes: u32, u32, u8) and `H` (2 bytes), `L Z Q B s M t g d N K` (1 byte each) are further candidates (scan options such as halftone, brightness, colour correction, ADF/duplex selection) whose meanings are not decoded; each would be probed one at a time. Codec: `ec_esci_param_gamma`.

## Probe 2026-12-03 (thirteenth): block mode, decoded replies, no feeder (observed + SANE epson2 cross-check)
Reference read for protocol facts only (public SANE `epson2` backend source; nothing copied): letter meanings `K` mirror, `L` brightness (-3..3), `Z` gamma select, `z` gamma table, `Q` sharpness, `B` halftone, `M` colour correction, `m` 3x3 colour matrix (9 bytes), `g` speed (1 = fast), `d` block line count, `N` film type, `s` auto segmentation, `t` threshold, `H` zoom, `e` option unit (0 off, 1 TPU, 2 ADF), `FS S/W` 64-byte parameter block, `0x0C` ADF eject.
Decoding of our own replies with that layout (derived): `FS I` = level `D7`, optical 1200, min 75, max 1200, max request 32752 bytes, flatbed 10200 x 14040, **ADF width/height 0 and TPU 0** (no document feeder, no transparency unit), capability byte 0x01 (push button only), model `PID 08D2`, ROM `1.00`, input depth 16, output depth 8. `ESC f`: byte 0 = 0x01 (push button), byte 1 = 0 (no ADF installed), byte 11 = 0xC0, flatbed 10200 x 14040. **So the L365 has no ADF and no duplex scanning**; `ESC e` is not applicable.
`ESC d` (block line count) ACKed with 4, 8, 70. Block mode (observed): the `ESC G` header still reads `02 0A <u16 bytes-per-line>`; each data read is then a **u16 LE line count followed by count lines** (2 + count*bpl bytes, ACK per block). `ESC d 70` at 456 bytes/line gave status 0x82 (31920 + 2 would be within 32752 but 70 was rejected at ESC G; 4 and 8 work), so the driver uses `(32752 - 2) / bpl` rounded down to even, 8 at 1240 px RGB. After a strip finishes the head needs a long time to return: the first setter (`ESC C`) of the next strip got no reply within 8 s, and replied within 40 s (the driver waits up to 40 s there). Result: a full 1240x1752 page at 150 dpi in 23.5 s (was about 3 minutes); the image matches an earlier scan of the same sheet (mean abs difference 2.85/255) so strips are aligned.
Open scan options not probed: K L Q B M m g N s t H (all one-time setters, ACK/NAK), `FS W` parameter block.

## Probe 2026-12-03 (fourteenth): one-byte setters, one at a time (observed live)
Method: command byte pair, then the parameter only if the command was ACKed. Results on the L365: `ESC g 00` ACK (speed/mode), `ESC t 80` ACK (threshold), `ESC N 00` ACK (film type), `ESC Z 02` command ACK but parameter NAK (gamma select value 2 rejected; the working path is the `ESC z` table), `ESC L`, `ESC Q`, `ESC B`, `ESC M`, `ESC s`, `ESC K` command NAK (not supported: no brightness, sharpness, halftone, colour-correction, auto segmentation or mirror setters). Together with `ESC C/D/R/A/d/z` these are the usable set. Lesson: a parameter byte sent after a NAKed command stalls the session (earlier script did this once; it self-healed after ~40 s).
