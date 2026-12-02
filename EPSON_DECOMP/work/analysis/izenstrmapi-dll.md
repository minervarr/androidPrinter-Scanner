# IZENSTRMAPI.dll (scanner network transport), static analysis

Target: `extracted/cab/Driver/Scanner/Driver/EsNet.cab/IZENSTRMAPI.dll`, sha256 `6f1cf272ec6410cc967513fb26d722422e075ef4a6bd76a18b195614dcdaf2af`, PE32 x86. Ghidra 12.2 via REA. Static only.
Labels: **observed**, **derived**, **unknown**.

## Observed
| # | Claim | Evidence |
|---|-------|----------|
| 1 | Scanner discovery has three mechanisms, named by templated functions `SupportENPC`, `SupportSNMPv1`, `SupportEpsonSLP` (plus `SupportUDP`), and an `IZERR_*` error enum (OPERATION_*, PROTOCOL_*, PORT_*, TIMEOUT, ...). | strings 0x101729c4..0x10172c38, RTTI at 0x101cf488..0x101cfd28 (ev_9ba516a2...) |
| 2 | A plain-text (not ENCM) XML `PacketFormat` at 0x101b46d0 (5,564 bytes, carved to `protocol/izenstrmapi-packetformat.xml`) defines: ENPC functions `00-0000`, `00-0010`, `00-0011`, `02-0000`, `04-0000` (probe and info replies; same layout as the ENCM definitions, e.g. NICName String(32)...), SNMPv1 request PDUs with community `epson`, and EpsonSLP. | same evidence; file offset in note |
| 3 | SNMPv1 requests and OIDs: `epPrtDeviceId` 1.3.6.1.4.1.1248.1.2.2.1.1.1.1; `epPrinterName` ...1.1.1.2; `hrDeviceName` 1.3.6.1.2.1.25.3.2.1.3; `GetSupportDevice` 1.3.6.1.4.1.1248.1.1.3.1.1.44 (INTEGER); `NICAutoIP` 1.3.6.1.4.1.1248.1.1.3.1.1.21; `epPrinterStatus` 1.3.6.1.4.1.1248.1.2.2.1.1.1.4 (same status OID as `enstrma.dll`). PDU `type` 0 = GET (Default), 1 = GETNEXT-style walk per the names `Default_Get`/`Default_GetNext` (inferred). | embedded XML |
| 4 | EpsonSLP (Service Location Protocol) probe: `AttrRqst name="Probe" flags="2000" language="en" url="service:p-nd.1248"` asking tags `x-1248-p-nd:*`, `x-1248-p-ver`, `x-1248-p-dev:*`. Reply attributes include MAC, IP (v4/v6), hostname, protocol lists and per-device `sn`/`srv`/`pn`/`did` (device id). | embedded XML |
| 5 | Uses the Poco C++ libraries (HTTP, sockets, redirect handling) and a datagram port class `CDatagramSocketPort`, `CIZPortCreator` (enumerates `Print\Monitors\{EpsonNet Print Port, Standard TCP/IP Port, LPR Port}` in the registry). | strings 0x101739d0..0x10173a88, 0x101748f0, 0x10175fc8 |
| 6 | Same capability flags as `enstrma.dll`: `IsSupportScannerAndScanServer`, `IsSupportBonjour`, `IsSupportPrinter`, ... | strings 0x101cdXXX..0x101ce9f4 |

## Derived
- ENPC `02-0000q` / `04-0000q` replies carry a `DeviceID` (LengthString, 500) and `ModeName` (NullString, 501): the IEEE-1284-style device-id and the mode string, useful to identify a scanner model. Derived from the field list only.
- The Windows scanner stack finds a device by ENPC broadcast, SNMPv1, or SLP, then talks to it through a separate path (network scan protocol, likely port 1865 as in SANE epsonds; **not yet seen** in this DLL).

## Unknown / next
- The scan data channel (TCP port, handshake) is not in this DLL's strings. Next: `L365.ds` and `EsciRes.dll`, then `EsCore.cab` contents.
- SLP transport details (UDP 427 / multicast address) and the flags value 0x2000.
- Whether `type="1"` is GETNEXT or GETBULK.
