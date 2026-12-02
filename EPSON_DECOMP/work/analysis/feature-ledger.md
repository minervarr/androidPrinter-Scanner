# Feature ledger (static, observed from file names and layout; behavior unverified)

Source tree: `extracted/zip` (outer ZIP), `extracted/cab` (inner CABs). Status: triage only.

| Area | Evidence (path) | Meaning | Confidence |
|---|---|---|---|
| Print driver (Unidrv GDI) | `Driver/Printer/Driver/WINX86|WINX64/*` (`E_*.DL_`, `e0g*.dll`, `.gpd`) | Raster rendering goes through Windows GDI to Epson modules; ESC/P-R stream is produced inside the `E_*` DLLs | inferred |
| Printer comms / status | `EBAPI7.DL_`, `EBPNET6.DL_`, `ENSTRMA.DL_`, `ENSTRMAPI.dll`, `EPSET32.DL_` | Epson Bi-directional API, network port, status streaming. Prime targets for status/ink/maintenance and network protocol | inferred |
| Network agent | `ENAGENT.EX_`, `ENSETAG*.DL_` | Network setup agent | inferred |
| Scan driver (TWAIN) | `Driver/Scanner/Driver/L365.cab/L365.ds`, `EsCore.cab`, `EsNet.cab` (`IZENSTRMAPI.dll`), `EsciRes.dll` | TWAIN data source plus ESC/I core and network transport | inferred |
| Scan WIA/USB | `ModUsd.cab`: `esw2ud.dll`, `eswiaud.dll`, `esxw*ud.dll` | WIA minidrivers | inferred |
| Network setup | `Network/EpsonNetSetup/ENEasyApp.exe`, `ENWLS.exe`, `ENWSD*.exe`, `ENSF.dll`, `EPDEVMGR.DLL` | Wi-Fi setup and device discovery (WSD = Web Services for Devices) | inferred |
| Network print | `Network/EpsonNetPrint/Setupx86/x64.msi` | EpsonNet Print port monitor | inferred |
| Wireless setup pages | `res/WAC/` | Wireless auto-configuration UI (HTML) | inferred |
| Updater / Download Navigator | `Apps/DownloadNavigator/` | Software updater | inferred |
| Event Manager | `Apps/EventManager/MSI/EEM.msi` | Scan-button event handling | inferred |
| Registration, Usage panel | `Apps/Register/`, `Apps/UsagePanel/` | Product registration, usage panel | inferred |
| Manuals | `Manual/Package/` | Docs only | observed layout |

## First analysis targets (highest protocol value)
1. `ENSTRMAPI.dll`, `ebapi7.dll`, `ebpnet6.dll` (status and network transport)
2. `IZENSTRMAPI.dll`, `L365.ds`, `EsciRes.dll` (scan: ESC/I, port, USB)
3. `ENWSD.exe`, `ENEasyApp.exe`, `EPDEVMGR.DLL` (discovery)
4. `E_*` print modules and `e0g*.dll` (ESC/P-R)
