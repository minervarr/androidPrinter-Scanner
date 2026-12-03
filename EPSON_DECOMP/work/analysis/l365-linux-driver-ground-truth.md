# L365 Linux driver: ground-truth job stream (2026-12-03)

Source: `binariesAndMore/epson-inkjet-printer-201401w-1.0.2-1.src.rpm` (official Epson Linux driver for "L455_L456_L36x_L22x_L31x_L13x"; contains `EPSON_L365.ppd`, the closed core library `libEpson_201401w.so.1.0.1`, its resource data, the open CUPS filter source, and the `epcgapi.h` API). The rpm was extracted into a scratch directory only; `binariesAndMore/` is untouched.

Method (observed): a small harness (not in the repo) `dlopen`s the vendor core library exactly as the CUPS filter does (`epcgInitialize("L365 Series")`, `epcgSetResource(1, Epson_201401w.1.data)`, set options, `epcgStartJob`, `epcgStartPage`, `epcgRasterOut` per row of RGB, `epcgEndPage`, `epcgEndJob`) with a write callback to a file. No printer was involved. The library does the halftoning (it takes RGB rows, 3 bytes per pixel, `printable width x height` pixels).

## What the L365 print stream is (observed)
The L365 uses the **ESC/P raster language, not ESC/P-R**, in this driver. The `setq`/`dsnd` strings in the library belong to other models in the same binary. The stream is the same family as the Windows IRAC path (`ESC i` 9-byte row headers, PackBits). This resolves the "plane order and colour bytes" blocker of Pass 11x.

Job preamble (every job, observed):
`00 00 00 1B 01 "@EJL 1284.4\n@EJL     \n"` (leave packet mode), `ESC @` x2, `ESC ( R 08 00 00 "REMOTE1"`, then remote commands `name[2] len16-LE payload`:
`TI` len 8 `00 <year u16 BE> mon day hour min sec`; `JS` len 4 zeros; `JH` len N `00 00 00 00 00 00 + <job name>`; `HD` len 3 `00 03 04`; then `1B 00 00 00` (exit remote mode); then two `ESC ( d FF 7F` blocks of 32767 zero bytes (observed; purpose unknown, likely buffer flush); then a second `@EJL` / `ESC @` x2 / `REMOTE1` block with `TI`, `PM 00 00`, `DP 00 00`, `SN 00`, `MI 00 01 00 00`, `US 00 00 01`, `US 00 01 00`, `US 00 02 00`, `US 00 05 00`, `FP 00 00 00`, `PP 00 01 00`, `1B 00 00 00`.
Page header (standard quality, plain, A4, colour): `ESC ( A 09 00 <9 zero bytes>`, `ESC ( G 01 00 01`, `ESC ( U 05 00 04 04 04 A0 05`, `ESC U 00`, `ESC ( i 01 00 00`, `ESC ( C 04 00 <u32 LE page length>`, `ESC ( c 08 00 <i32 LE top> <i32 LE bottom>`, `ESC ( S 08 00 <u32 LE paper width> <u32 LE paper length>`, `ESC ( K 02 00 00 02`, `ESC ( K 02 00 02 02`, `ESC ( D 04 00 40 38 50 28`, `ESC ( m 01 00 <mode>`, `ESC ( e 02 00 00 <dot>`, then repeated: `ESC ( v 04 00 <u32 LE relative advance>`, `ESC i <colour> <comp=1> <bits=2> <u16 LE bytesPerRow> <u16 LE rows>` + PackBits data, `0D`. Page end: `0D 0C`, `ESC @`, `ESC ( R REMOTE1 "LD"` block, `1B 00 00 00`, `ESC @`, `REMOTE1 "JE 01 00 00"`, `1B 00 00 00`.

## Field values seen when varying options (observed; labels inferred)
| Setting | Effect |
| --- | --- |
| A4 / Letter / 4x6in | `ESC ( C` = 4209 / 3960 / 2160 (360 dpi lines); `ESC ( S` width/length = 2976x4209 / 3060x3960 / 1440x2160 |
| Standard / Draft / High quality | `ESC ( U` `04 04 04` / `08 08 04` / `02 02 04`; `ESC ( m` `20` / `10` / `30` |
| Epson Matte, Premium Glossy | `ESC ( U` `02 02 02`; `ESC ( m` `52`; `ESC ( e` `00 12` instead of `00 11` |
| Envelope #10 | `ESC U 01` (unidirectional) |
| Grayscale | `ESC ( K` `00 01` / `02 01`; `ESC ( m` `21` |
| Borderless | extra `ESC ( d` blocks and a different `ESC ( c` / `ESC ( v` |
Printable area reported by the library for A4 bordered: 2892 x 4125 (equals the ESC/P-R reference table's A4 row).

## Colour bytes and plane order (observed counts, derived mapping)
`ESC i` colour byte values seen: 0, 1, 2, 4 (never 3). In a test page of a red band, a green band and a grey ramp, 1 and 4 co-occur in the red band, 2 and 4 in the green band, and 0 only in the grey ramp. Derived mapping: **0 = black, 1 = magenta, 2 = cyan, 4 = yellow**. Within a pass the library emits M then Y, with C and K at other positions of the interlace; the first 40 headers read `1 1 1 4 1 4 1 4 ... 2 1` (the band arrangement is the library's interlace schedule, not a fixed plane order).
Row data is PackBits (`ESC i` comp=1): control `0x00..0x7F` = n+1 literals, `0x81..0xFF` = repeat 257-c times; `0x80` not seen. Bits per pixel byte = 2 in all jobs seen. Bands are 60 rows of up to 724 bytes (about 2896 pixels at 2 bits).

Not yet decoded: the exact meaning of `ESC ( c`, `ESC ( D`, `ESC ( v` values and the interlace schedule. Not validated on the printer.

## Live print results (2026-12-03, vendor-library streams sent to TCP 9100, user-observed)
- A4 plain Draft and Standard jobs printed. Bands appeared in the expected colours (red, green, black ramp), which supports colour bytes 0 = black, 1 = magenta, 2 = cyan, 4 = yellow (observed on paper, user-reported). Standard was more vivid than Draft.
- Faint horizontal lines about every 1 cm appeared in both Draft and Standard (user-reported). Not stream-specific as far as known; candidates are dried nozzles or feed calibration. Not yet resolved.
- Margins as measured by the user: 3 mm left/top/bottom, 4 to 5 mm on the other side, consistent with the 2892 x 4125 printable area plus a paper guide offset. A Borderless=On job (3048 x 4322 printable) was sent afterwards.
- Measured after the restart: the bordered A4 Standard page printed 20.4 cm x 29.1 cm on 21.1 cm x 29.6 cm paper, equal to the library's 2892 x 4125 printable area at 360 dpi (204.0 x 291.0 mm). Side margins 3 mm and 4 mm.
- Borderless (Borderless=On, 3048 x 4322 printable, A4 plain) was sent three times and never printed (observed: printer status 4 for about 6 to 10 s, then 3, SNMP error state clear). Bordered jobs from the same harness printed. Working hypothesis (inferred, not verified): the firmware drops borderless on plain paper; photo/matte media not yet tested.
- A printer that was left in a bad state after the dropped borderless jobs needed a power cycle before bordered jobs printed again.

## Band / interlace schedule probes (2026-12-03, observed from vendor-library streams; no printer involved)
Method: the harness fed a page that is white except one full-width line of a chosen RGB at page row `y`, then located the `ESC i` band (60 rows, PackBits) that holds non-zero data and the cumulative `ESC ( v` advance `pos` before it.
- Whole-job structure (A4 Standard colour, observed): after the first advance (272) each pass is: `ESC ( v <adv>`, then per colour one band header (optionally preceded by `ESC ( $ <u32 16·k>`, an x start offset with the band width reduced accordingly), data, `0D`. Colour order inside a pass: 2 (C), 1 (M), 4 (Y), 0 (K), bands 60 rows tall, width 724 bytes max. Advances alternate 3 and 113 (two passes = 116 rows, 58 rows per pass on average; 72 yellow passes x 58 = 4179, about the 4125-row page plus ramp-up/ramp-down). Passes at the start carry only magenta (ramp-up) and at the end only yellow.
- Interlace (derived from the single-line probes): band row `n` (0..59) of a pass at cumulative advance `pos` prints page row `y = pos + 2n - c`, i.e. the nozzle pitch is 2 rows and two consecutive passes (advance 3 apart) fill the even and odd rows. Probes: K plane (colour 0): `c = 161` for rows 200..205, 1500, 1501, 4000; C (2) `c = 2070+90-2000 = 160`; M (1) `c = 2186+94-2000 = 280`; Y (4) `c = 2302+98-2000 = 400`. Offsets between colours are multiples of 120, consistent with the physical head layout (colour nozzle arrays offset by whole bands), within one row of measurement error for C (a 160 vs 161 difference needs a recheck).
- **Unexplained, matters for printing pure black:** a full-width pure black (0,0,0) line is emitted under colour byte **5** (page row 1000..1003) or **6** (rows 2000, 3000), and under byte **0** at rows 200..205, 1500, 1501, 4000. A mid-grey (128,128,128) line is emitted as 0 + 2 + 1 + 4 (K plus CMY). So the colour byte is not simply the ink plane; 5/6 appear to be additional black bands (offsets `c = 281` / `401` = 161 + 120 or + 240). This must be resolved before a clean-room scheduler is written; `escp.h` exposes colour as a free byte for that reason.

### Resolution of the colour-byte 5/6 puzzle (same day, observed + derived)
Printing a single black line shows that a pass emits the bands `c6 c5 c0` at the same advance position (observed, dumped with empty bands included). So the black head is three 60-nozzle segments, carried as colour bytes **0, 5, 6** (derived: 180 black nozzles, three 60-row bands), and a pure-black row lands in whichever segment its page row falls into. Row mapping (derived, K): `y = pos + 2n - (161 + 120*s)` with segment `s` = 0 for byte 0, 1 for byte 5, 2 for byte 6; the colour planes use `160` (C, byte 2), `280` (M, byte 1), `400` (Y, byte 4), the same 120-row steps, with a possible 1-row discrepancy between K and the colours that needs a live check. This explains why the colour-test pages never showed bytes 5 or 6 (no pure black rows) and why the first jobs used 0, 1, 2, 4 only. Not validated on the printer.

### Caveat on the scheduler model (same day)
In the full colour job the cumulative advance positions follow the lattice `272 + 116*m (+3)`. In the single-black-line jobs the observed positions (1235, 1238, 2309, 3383, ...) are **off that lattice** (for example 1235 - 272 = 963, not a multiple of 116 plus 0 or 3), so blank passes are skipped and their advances merged, and the per-segment constants `c` derived above are only valid relative to the observed cumulative position. A clean-room scheduler must therefore be validated against a full-page vendor stream (byte-level, row by row) rather than from the single-line probes alone. Not built yet.
