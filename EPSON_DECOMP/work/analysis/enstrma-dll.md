# enstrma.dll (EPSON Network Stream DLL), static analysis

Target: `extracted/cab/Driver/Printer/Driver/WINX86/ENSTRMA.DL_/enstrma.dll`
sha256 `c635c4658ccc91231ff761eec926fbfee92895972360d438f3068e20719525b3`, PE32 x86, 2,744,320 bytes.
Tool: Ghidra 12.2 via REA. 23,815 procedures, 2,804 defined strings. Static only; nothing was executed.
Version resource: "EPSON Network Stream DLL", (C) SEIKO EPSON 2010-2013.
Labels: **observed** (read from bytes or decompiler), **derived** (inferred from observed data), **unknown**.

## Observed

| # | Claim | Evidence |
|---|-------|----------|
| 1 | Status request community string is `epson`, wrapped in an XML envelope: `<SNMP><PDU community="epson" type="DIRECT"><PacketList name="OIDDirect"><OID name="oiddirect" oid="hoge" type="oidType" propertyPath="MIB.OIDDirect"/>`. `hoge` is a placeholder that is replaced at run time. | strings @0x101efafc, 0x101efe0c, 0x101eff68, 0x101eff74; bytes @0x101efa00 (ev_587bb4b6...) |
| 2 | Epson enterprise OID `1.3.6.1.4.1.1248.1.2.2.1.1.1.4` is substituted for `hoge` when the function name is `EBGetStatus`; the type becomes `octetString`. | FUN_1000d300, call site 0x1000d4ca (ev_2c61bbf3...) |
| 3 | The same builder fills `MIB.OIDDirect` fields `DirectNextOID`, `DirectContentsTag`, `DirectContentsLength`, `DirectErrorIndex`, `DirectErrorStatus`. | FUN_1000d300 and bytes @0x101efa00 |
| 4 | Function names visible next to the OID: `EBGetStatus`, `ExecSendRecv`, `LocalGetStatus`. | bytes @0x101efa00 |
| 5 | The DLL bundles an SNMP library with SNMPv3 (USM report OIDs `1.3.6.1.6.3.15.1.1.1-6.0`, `1.3.6.1.6.3.1.1.5.x`, snmpTarget `1.3.6.1.6.3.18.1.2.1.4.0`, error strings such as `UnknownEngineID report.`). | strings @0x101f769c..0x101f7cd0 (ev_e4bbf238...) |
| 6 | Module engine: classes `CENMDENPC`/`CENPC` (packet/field/function lists), `CENMDHTTPUDP`/`CENHTTPUDP` (HTTP messages over UDP), `CENSock`/`CENSocket`/`CENSocketAddress`. Module-parameter names: `socketMode`, `multicast`, `broadcast`, `Retry`, `RetryInterval`, `TimeOut`, `IPV4_Address`, `IPv4:IPv6`. | strings @0x101ef404..0x101ef7d8, 0x101f8320, 0x101fa2e0..0x101faa00 (ev_66ab7061...) |
| 7 | Socket layer is a thin C++ wrapper (`ENSocket.cpp`) over WS2_32 imported **by ordinal**: 4 connect, 19 send, 20 sendto, 17 recvfrom, 21 setsockopt, 23 socket, 2 bind, 7 getsockopt, 115 WSAStartup, plus others. Call sites: sendto 0x101818cd, recvfrom 0x10181a1c, connect 0x101808dc and 0x101814ff. The address and port come from the caller, so no port constant sits in the wrapper. | PE imports (ev_0b4953fa...), xrefs, FUN_10181790 and FUN_10180800 |
| 8 | Port discovery and enumeration use the registry: `Standard TCP/IP Port\Ports`, `LPR Port\Ports`, `EpsonNet Print Port\Ports`, `\\EPSON_TCPIP_PRINTERS\`, `ProbeEpsonNetPort`, `ShareAgentPort`, plus WINSPOOL `XcvDataW`, `EnumPortsA`. | strings @0x101f0374..0x101f0488; imports |
| 9 | Product scripts and flags are embedded (`IsSupportTCPIP`, `IsSupportIPX`, `IsSupportAppleTalk`, `IsSupportBonjour`, `Prooerties.ENPC.00_0000...` etc.). | bytes @0x1026cf00 |

## Derived (not confirmed by a live device)
- The status path is a vendor SNMP GET (community `epson`) on one OID, `1.3.6.1.4.1.1248.1.2.2.1.1.1.4`, whose octet-string value carries an Epson command block (the "EB" in `EBGetStatus` matches `ebapi7.dll`/EBAPI). Ink levels and other status are probably decoded from the reply by the Epson status parser, not read as separate Printer-MIB OIDs.
- Packet layouts (`CENPCPacketFormat`, `CENPCField`, `CENPCFunction`) are loaded from data at run time. The command layouts, ports and timeouts are therefore most likely in definition files shipped in the package (`.dat`/`.sif`/XML), not in the DLL code.
- `CENHTTPUDP` suggests an HTTP-over-UDP discovery or control path (WS-Discovery or similar), unconfirmed.

## Unknown / next
- Where are the ENPC/SNMP definition files that supply UDP ports (3289 is the usual EpsonNet ENPC port but was not found as a constant) and packet layouts? Next: grep the extracted tree for `EpsonNet/DeviceControl`, `ENPCVersion`, `OIDDirect`.
- What is inside the `DirectContents*` octet string? The decoder is in `ebapi7.dll` / the `EBGetStatus` implementation.
- How is `hoge` replaced (the exact substitution function)?
- SNMPv3 is present in the library, but whether it is used for the L365 is unknown.

## Update: definition files located (observed)
- The ENPC/SNMP/HTTP-UDP command definitions are **not** in the DLL code. They ship as `ENCM` containers: `zip/Network/EpsonNetSetup/Resources/Framework/enres200.dat` (68,211 bytes), `enres300..315.dat`, and `zip/res/E_UPNFL0.DAT` (63,421 bytes). The same markers also occur in `enagent.exe`, `enstrma6.dll`, `ENSTRMAPI.dll`, `IZENSTRMAPI.dll` (scanner side) and `EPSDNLMW32.exe`, so the scanner shares this engine.
- `enres200.dat` header: magic `ENCM`, version `01 00 00 00`, then a tag tree stored as length-prefixed plain names (`ENPC`, `KeyProperty`, `PacketList`, `Function`, `PacketFormat`, `SendDataFormat`, `RecvDataFormat`, `Field`, `size`, `type`, `defaultValue`, `version`, `forceEncrypts`, `onTimeout`, `onErrorWithData`, `sendUnencryption`). Value strings are stored **bitwise NOT**-encoded (`ba b1 af bc` is `ENPC`). Observed by decoding strings with a throwaway script (scratchpad, not product code).
- Function names defined there: `CheckUnicast_Unicast`, `CheckUnicast_Broadcast`, `GetSupportInformation_Unicast/_Broadcast`, `GetListInfo_Unicast/_Broadcast`, `GetPowerMgmtState_*`, `ExecutePowerMgmtCommand_*`, `GetDetail_Unicast`, plus `EncryptionMode`, `CipherType`, `MACAddress`. Capability flags: `IsSupportPrinter`, `IsSupportScannerAndScanServer`, `IsSupportWirelessLAN`, `IsSupportWSDFunction`, `IsSupportBonjour`, `IsSupportPowerMgmtFunction`.
- Derived: ENPC is Epson's UDP broadcast/unicast discovery and management protocol, with encryption support. The L365's frame layouts live in these containers as typed `Field` lists.

## Next step (decode the container)
1. Reverse the ENCM loader in `enstrma.dll` (callers of the `ENMDENPC` module init) to document the header, tag-table, value encoding and the NOT obfuscation.
2. Write a clean-room parser in `epsonctl` tooling (spec, not the original code) and dump all `PacketFormat` field lists to `EPSON_DECOMP/work/protocol/enpc-formats.md`.
3. That yields the UDP port, magic bytes and field layout for discovery and status without needing a printer.
