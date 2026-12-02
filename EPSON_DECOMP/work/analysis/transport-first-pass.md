# Transport first pass (strings and imports only; no disassembly yet)

Observed (strings in the shipped DLLs, sha256 of enstrma.dll x86 = c635c465...25b3):
- `enstrma.dll` (WINX86): imports WS2_32 (25 funcs), IPHLPAPI, WINSPOOL.DRV. Strings: `SNMP`, `IODataSNMP`, `IODataENPCSNMP`, `MIB.prtMediaPathDescription`, `SuppliesDescription/Class/ColorantIndex`, `SupportProtocol`, registry keys for `Standard TCP/IP Port`, `LPR Port`, `EpsonNet Print Port`, `ProbeEpsonNetPort`, `ShareAgentPort`, `USB`. Evidence ev_0fd91200...
- `ebpnet6.dll`: `CErisXml::SetXmlDataSNMPData: OID(%s)`, `ESCPAGE;`, `CPrinterInf::GetPortName` (spooler port lookup).
- `IZENSTRMAPI.dll` (scanner, EsNet.cab): `SNMPv1.epPrtDeviceId`, `SNMPv1.hrDeviceName`, `SNMPv1.GetSupportDevice`, `IZERR_PORT_*`, `IZERR_PROTOCOL_NOT_SUPPORT`, same three port-monitor registry keys, `USB`.

Derived (not yet confirmed by code):
- Device discovery and status/ink use SNMPv1 (standard Printer MIB + Epson enterprise OIDs, XML-wrapped).
- The stream layer resolves the port type (TCP/IP, LPR, EpsonNet, USB) and talks through it.

Open (unknown): actual TCP ports, OIDs, ESC/I-2 framing, ESC/P-R command set. Next: Ghidra on `enstrma.dll` (find `connect`/`sendto` callers), extract OID strings.
