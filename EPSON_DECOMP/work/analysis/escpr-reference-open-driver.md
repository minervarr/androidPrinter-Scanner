# ESC/P-R from Epson's open-source Linux driver (independent reference)

Source: `epson-inkjet-printer-escpr` 1.8.10 (GPL, Seiko Epson), fetched from the Debian pool (`epson-inkjet-printer-escpr_1.8.10.orig.tar.gz`) into the session scratchpad only; **not stored in this repo, no code copied**. It is a reference, like SANE epsonds. Facts below were read from `lib/epson-escpr-api.c`; each is *reference-observed* (what that driver does), not yet validated on the wire against the L365. The driver ships a PPD for the L364 family (`Epson-L364_Series-epson-escpr-en.ppd`); the L365 is not listed by name.

## Why this matters
The L365 advertises `CMD:ESCPL2,BDC,D4,D4PX,ESCPR1`: two print languages. The Windows driver path analysed so far (ECHOAPI2 + IRAC, host halftoning, colour planes whose order lives in an unlocated descriptor) is the ESC/P-style `ESCPL2` stream. The open driver instead uses **ESCPR1**: the host sends **24-bit RGB** and the printer does colour conversion and halftoning. **That path needs no plane order or colour-byte table.** For epsonctl this removes the plane-table blocker by design (pending a live check that the L365 accepts ESCPR1 jobs).

## ESC/P-R command framing (reference-observed)
`1B <letter> <u32 LE payload length> <4-char name> <payload>` where the length counts name + payload fields as written by the driver (`paramSize` for the data command = 4-byte-name excluded? see below). Command table in the driver:

| Letter | Name | Payload (len) | Role (reference) |
| --- | --- | --- | --- |
| `q` | `setq` | 9 | print quality |
| `q` | `seti` | 10 | image processing mode |
| `n` | `setn` | 2 | number of copies/pages |
| `p` | `setn` | 1 | page number variant |
| `m` | `setc` | 1 | custom setting |
| `u` | `chku` | 2 | check |
| `c` | `setc` | 1 | copies |
| `a` | `seta` | 4 | APF setting |
| `j` | `setj` | 0x16 | job setup |
| `j` | `sets` | 5 | size |
| `p` | `sttp` | 0 | start page |
| `d` | `dsnd` | variable | send raster data (RGB) |
| `d` | `jsnd` | variable | send JPEG data |

Observed from the table initialisers: the 6-byte prefix is `1B <letter> <len32 LE>` (e.g. `1B 'j' 16 00 00 00`), followed by the 4-character name, then the payload bytes; `len` in the prefix equals name-less payload length plus 4? The tables show `setq` with `0x09` and 13 bytes after the 6-byte prefix, so **len = payload bytes (9) and the 4-char name is extra**; to be confirmed against `paramSize` below.

## Raster data command `ESC d "dsnd"` (reference-observed, `epsonctl` target)
`1B 'd' <u32 LE paramSize> 'd' 's' 'n' 'd' <u16 BE xOffset> <u16 BE yOffset> <u8 comp> <u16 BE dataSize> <data>`; `paramSize = ESCPR_SEND_DATA_LENGTH + compressedSize` (the fixed part is the 4-char name + the 7 bytes xOffset..dataSize), one line per command, lines sent in packets of 4090 bytes max when `LCOMSW_PACKET_4KB` is set. `comp`: 0 = none, 1 = RLE (the driver's `EPS_COMP_NON` / `EPS_COMP_RLE`).

## Run-length coding (reference-observed): PackBits at pixel granularity
Unit = one pixel of `bpp` bytes (3 for RGB). Repeat group: control byte `0xFF - rep + 2` (`rep` 2..128 -> `0xFF`..`0x81`), then **one pixel**. Literal group: control byte `n - 1` (`n` 1..128 -> `0x00`..`0x7F`), then `n` pixels. A run starts when the next pixel equals the current one; a literal run stops before two equal neighbours. If the encoded size would exceed the raw size, the line is sent raw with `comp = 0`. This is the same control-byte scheme as our `ec_packbits` (byte granularity, observed in `E_JIRCG6`), so the clean-room encoder should generalise it to a pixel unit.

## Next for epsonctl
1. Add `ec_escpr_cmd_build` (`1B letter len32 name payload`) and `ec_escpr_dsnd_build` (the data command) plus a pixel-granular PackBits variant, with tests built from the reference rules above (derived vectors, labelled so).
2. Fill the `setj`/`sets`/`setq` field tables by reading the driver's setter code (still to do), then validate one job on the printer **only with explicit approval to print**.
