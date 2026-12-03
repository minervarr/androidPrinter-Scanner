# ESC/P-R from Epson's open-source Linux driver (independent reference)

Source: `epson-inkjet-printer-escpr` 1.8.10 (GPL, Seiko Epson), fetched from the Debian pool (`epson-inkjet-printer-escpr_1.8.10.orig.tar.gz`) into the session scratchpad only; **not stored in this repo, no code copied**. It is a reference, like SANE epsonds. Facts below were read from `lib/epson-escpr-api.c`; each is *reference-observed* (what that driver does), not yet validated on the wire against the L365. The driver ships a PPD for the L364 family (`Epson-L364_Series-epson-escpr-en.ppd`); the L365 is not listed by name.

## Why this matters
The L365 advertises `CMD:ESCPL2,BDC,D4,D4PX,ESCPR1`: two print languages. The Windows driver path analysed so far (ECHOAPI2 + IRAC, host halftoning, colour planes whose order lives in an unlocated descriptor) is the ESC/P-style `ESCPL2` stream. The open driver instead uses **ESCPR1**: the host sends **24-bit RGB** and the printer does colour conversion and halftoning. **That path needs no plane order or colour-byte table.** For epsonctl this removes the plane-table blocker by design (pending a live check that the L365 accepts ESCPR1 jobs).

## ESC/P-R command framing (reference-observed)
`1B <class letter> <u32 LE paramLen> <4-char name> <params>`: `ESCPR_HEADER_LENGTH = 10` = ESC + class + 4-byte length + 4-byte name, and **`paramLen` counts only the parameter bytes after the name** (reference constants `ESCPR_HEADER_LENGTH 10`, `ESCPR_SEND_DATA_LENGTH 7`; total command size = 10 + paramLen). Command table in the driver:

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

Check against the table: `1B 'j' 16 00 00 00 "setj"` + 22 parameter bytes, i.e. paramLen `0x16` excludes the name (confirmed by the header constant).

## Raster data command `ESC d "dsnd"` (reference-observed, `epsonctl` target)
`1B 'd' <u32 LE paramSize> 'd' 's' 'n' 'd' <u16 BE xOffset> <u16 BE yOffset> <u8 comp> <u16 BE dataSize> <data>`; `paramSize = 7 + compressedSize` (the 7 fixed parameter bytes are xOffset 2, yOffset 2, comp 1, dataSize 2; the name is not counted), one line per command, lines sent in packets of 4090 bytes max when `LCOMSW_PACKET_4KB` is set. `comp`: 0 = none, 1 = RLE (the driver's `EPS_COMP_NON` / `EPS_COMP_RLE`).

## Run-length coding (reference-observed): PackBits at pixel granularity
Unit = one pixel of `bpp` bytes (3 for RGB). Repeat group: control byte `0xFF - rep + 2` (`rep` 2..128 -> `0xFF`..`0x81`), then **one pixel**. Literal group: control byte `n - 1` (`n` 1..128 -> `0x00`..`0x7F`), then `n` pixels. A run starts when the next pixel equals the current one; a literal run stops before two equal neighbours. If the encoded size would exceed the raw size, the line is sent raw with `comp = 0`. This is the same control-byte scheme as our `ec_packbits` (byte granularity, observed in `E_JIRCG6`), so the clean-room encoder should generalise it to a pixel unit.

## Next for epsonctl
1. Add `ec_escpr_cmd_build` (`1B letter len32 name payload`) and `ec_escpr_dsnd_build` (the data command) plus a pixel-granular PackBits variant, with tests built from the reference rules above (derived vectors, labelled so).
2. Fill the `setj`/`sets`/`setq` field tables by reading the driver's setter code (still to do), then validate one job on the printer **only with explicit approval to print**.

## Job layout (reference-observed from `SendStartJob`, `MakeQualityCmd`, `MakeJobCmd`, `MakeSizeCmd`)
Order of a job start (RGB path): `ESC ( R 08 00 00 "REMOTE1"` (enter remote mode) -> remote commands `JS` (job start), `TI` (timestamp), `HD`, `JH` (job header, ends with `"ESCPRLib"`), `US` quiet mode x2 (ids 0x05 and 0x08), `PP` (paper path), optional `DP` duplex -> `1B 00 00 00` (exit remote mode) -> `ESC ( R 06 00 00 "ESCPR"` (switch to ESC/P-R; JPEG jobs use `ESC ( R 07 00 00 "ESCPRJ"`) -> `setq` -> `seti` -> `chku` (or a printer-specific block) -> `setj` -> `sttp` (start page) -> per line `dsnd` ... -> end page -> end job (`JE` in remote mode + `ExitPacketMode`).
- The **`ESC ( R 08 00 00 REMOTE1` envelope and the 2-letter remote commands (`ST`, `SM`, `JS`, `JH`) are the same bytes we observed independently in `ebpmon25.dll` (roadmap Pass 4d second pass)**: the Windows driver and the open driver share this layer, which supports that both talk to the same firmware. The Windows ECHOAPI2 stream also contains the `ESC ( R` language switch; only the print-data language differs (ESCPL2 planes vs ESCPR RGB).
- Remote commands: `name[2] len16-LE payload`. `JS` = `4A 53 04 00 00 00 00 00` (len 4, zero payload); `TI` len 8: `00, year u16 BE, month, day, hour, minute, second`; `HD` len 3: `03 FF`; `JH` len 0x0e: 5 zero bytes + `"ESCPRLib"` (as built by the reference); `US` len 3: `05|08 00 <mode>` with mode 0 off, 1 on, 2 low, 0xFF printer setting; `PP` len 3: `00 <src> <sub>` with auto select = `01 FF`, manual = `02 00`, manual2 = `02 02`; `DP` len 2: `00 02`-style (duplex); `JE` len 1: `00`.
- **`setq` (param len 9 + palette)**: mediaType u8, quality u8 (0 draft, 1 normal, 2 high), colorMode u8, brightness u8, contrast u8, saturation u8, colorPlane u8, paletteSize u16 BE, palette bytes. Total param len = 9 + paletteSize.
- **`setj` (param len 0x16 = 22)**: paperWidth u32 BE, paperHeight u32 BE, topMargin u16 BE, leftMargin u16 BE, printableWidth u32 BE, printableHeight u32 BE, inputResolution u8 (0 = 360 dpi, 1 = 720, 2 = 300, 3 = 600), printDirection u8.
- **`sets` (param len 5)**: mediaSize u8, layout u8 (0 fixed, 1 borderless, 0x0A CD label, 0x90 divide-16), cdDimIn u8, cdDimOut u8, printDirection u8.
- `seti` (len 10): all zero except the last byte = binding position (0 none, 1 short edge, 2 long edge); other bytes unknown. `chku` (len 2): `01 01` (printers with pmData version >= 3). `seta` (len 4): colorMode, apfAutoCorrect, sharpness, redeye (JPEG path).
- Media / quality / colour-mode ids are small integers defined in the driver's header (`epson-escpr-def.h`, `epson-escpr-media.h`); the exact values for the L365's paper sizes still need the PPD/ID tables (per-model data: not yet extracted).

## Media id tables (reference-observed)
`epson-escpr-media.h` gives media size ids (A4 = 0, Letter = 1, A6 = 4, 4x6 = 10, L = 15, Postcard = 16 ...) with 360 dpi pixel rows (A4 paper 2976 x 4209, bordered area 2892 x 4125, borderless 3048 x 4321 at offset -36/-42) and media type ids (Plain = 0, Matte = 5, Premium Glossy = 11, Envelope = 37 ...). Extracted by `epsonctl/tools/escpr_media_to_spec.py` into `spec/escpr_media.json` and generated into `generated/escpr_media.h`. These are generic driver tables, not L365-specific: which ids the L365 accepts comes from its PPD/ENPC data (not yet mapped). The L364 PPD media types (PLAIN/PMMATT/PMPHOTO/ENV x quality) map onto these ids.

## L364 PPD page sizes mapped to media size ids (derived by matching PPD point sizes to the header's mm sizes; L364 is the nearest shipped sibling of the L365, not the L365 itself)
A4 = 0, Letter = 1, Legal = 2, A5 = 3, A6 = 4, B5 = 5, 4x6 (PPD `4X6FULL`, 101.6 x 152.4 mm) = 10, 5x8 (`INDEX5`) = 11, L (89 x 127 mm) = 15, Postcard (100 x 148) = 16, 2L (127 x 177.8) = 28 (name match; PALBUM_2L ties on size), Envelope #10 portrait = 29, Envelope C6 portrait = 30 (name match; YOKEI_2 ties on size), 16:9 wide 102 x 181 mm = 43 (`HIVISION`).
Unresolved: PPD `8x10` is 203.2 x 254 mm, but the header's `8X10` (id 12) is 203.2 x 203.2 and `8X10_5` (id 104) is 203.2 x 266.7; neither matches, so that id stays unknown. Media types in that PPD: plain, Matte, Premium Glossy (3 qualities) and Envelope, each Standard/High, matching ids 0, 5, 11, 37 (inferred from labels). Quality byte: 0 draft, 1 normal, 2 high (observed in `MakeQualityCmd`). Whether the L365 accepts the same ids is unvalidated.
