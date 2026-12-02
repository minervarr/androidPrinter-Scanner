
# protocol/enres200.dat.xml

## PacketLists (name -> functions)

- `Probe`: P:00/0000
- `CheckUnicast_Unicast`: Q:00/0000, Q:00/0010
- `CheckUnicast_Broadcast`: P:00/0000, P:00/0010
- `GetSupportInformation_Unicast`: S:00/0100[IsExtendENPCVersionCheck]
- `GetSupportInformation_Broadcast`: I:00/0100[IsExtendENPCVersionCheck]
- `GetListInfo_Unicast`: Q:00/0005, Q:00/0008, Q:00/0010, Q:00/0017[IsSupportIPConflict], Q:00/0040[IsSupportStorage], Q:00/0110[IsSupportPowerMgmtFunction], Q:02/0000[IsSupportPrinter], Q:03/0001[IsSupportPOSPrinter], Q:03/0000[IsSupportPOSPrinter], Q:04/0000[IsSupportScannerAndScanServer], Q:05/0000[IsSupportStorage]
- `GetListInfo_Broadcast`: P:00/0007, P:00/0008, P:00/0010, P:00/0017[IsSupportIPConflict], P:00/0041[IsSupportStorage], P:00/0110[IsSupportPowerMgmtFunction], P:02/0001[IsSupportPrinter], P:03/0001[IsSupportPOSPrinter], P:04/0000[IsSupportScannerAndScanServer], P:05/0000[IsSupportStorage]
- `GetPowerMgmtState_Unicast`: Q:00/0110[IsSupportPowerMgmtFunction]
- `GetPowerMgmtState_Broadcast`: P:00/0110[IsSupportPowerMgmtFunction]
- `ExecutePowerMgmtCommand_Unicast`: C:00/0111[IsSupportPowerMgmtCommand]
- `ExecutePowerMgmtCommand_Broadcast`: C:00/0111[IsSupportPowerMgmtCommand]
- `GetDetail_Unicast`: Q:00/0000, Q:00/0008, Q:00/0010, Q:00/0017[IsSupportIPConflict], Q:00/0040[IsSupportStorage], Q:00/0064[IsSupportWirelessLAN], Q:00/0069[IsWLanSetting], Q:00/006B[IsSetupInfo], Q:00/0093[IsSupportWirelessLAN], Q:00/0094[IsSupportWirelessLAN], Q:00/0096[IsSupportWirelessLAN], Q:00/0080[IsSupportWindowsRallyFunction], Q:00/0081[IsSupportWSDFunction], Q:05/0011[IsSupportNotExtendStorage], Q:05/0013[IsSupportExtendStorage], Q:01/0001[IsSupportPrintServer]
- `GetDetail_Broadcast`: P:00/0000, P:00/0008, P:00/0010, P:00/0017[IsSupportIPConflict], P:00/0041[IsSupportStorage], P:00/0064[IsSupportWirelessLAN], P:00/0069[IsWLanSetting], P:00/006B[IsSetupInfo], P:00/0093[IsSupportWirelessLAN], P:00/0094[IsSupportWirelessLAN], P:00/0096[IsSupportWirelessLAN], P:00/0080[IsSupportWindowsRallyFunction], P:00/0081[IsSupportWSDFunction], P:05/0011[IsSupportNotExtendStorage], P:05/0013[IsSupportExtendStorage], P:01/0001[IsSupportPrintServer]
- `RefreshSSIDList_Unicast`: C:00/005A[IsSupportSSIDList_Refresh]
- `RefreshSSIDList_Broadcast`: C:00/005A[IsSupportSSIDList_Refresh]
- `GetWirelessLANInfo_Unicast`: Q:00/0056[IsSupportSSIDList_Infrastracture], Q:00/0057[IsSupportSSIDList_Infrastracture], Q:00/0058[IsSupportSSIDList_Adhoc], Q:00/0059[IsSupportSSIDList_Adhoc]
- `GetWirelessLANInfo_Broadcast`: P:00/0056[IsSupportSSIDList_Infrastracture], P:00/0057[IsSupportSSIDList_Infrastracture], P:00/0058[IsSupportSSIDList_Adhoc], P:00/0059[IsSupportSSIDList_Adhoc]
- `SetDetail_Unicast`: S:00/0010, S:00/0094[IsSupportWirelessLAN], S:00/0096[IsSupportWirelessLAN], S:00/0064[IsSupportWirelessLAN], S:00/0069[IsWLanSetting], S:00/006C[IsSupportWirelessLAN], S:00/0052[IsSupportWirelessLAN], S:05/0011[IsSupportNotExtendStorage], S:05/0013[IsSupportExtendStorage], S:01/0001[IsSupportPrintServer]
- `SetDetail_Broadcast`: I:00/0010, I:00/0094[IsSupportWirelessLAN], I:00/0096[IsSupportWirelessLAN], I:00/0064[IsSupportWirelessLAN], I:00/0069[IsWLanSetting], I:00/006C[IsSupportWirelessLAN], I:00/0052[IsSupportWirelessLAN], I:05/0011[IsSupportNotExtendStorage], I:05/0013[IsSupportExtendStorage], I:01/0001[IsSupportPrintServer]
- `CheckPassword_Unicast`: Q:00/0100
- `CheckPassword_Broadcast`: P:00/0100
- `Unlock_Unicast`: S:00/0100
- `Unlock_Broadcast`: I:00/0100
- `Lock_Unicast`: S:00/0100
- `Lock_Broadcast`: I:00/0100
- `RebootPolling`: I:00/0100
- `GetNetworkDiagnosis_Unicast`: S:00/0100
- `GetNetworkDiagnosis_Broadcast`: I:00/0100
- `CablelessSetupProbe`: I:07/0000
- `CablelessGetSimpleAPInfo_Unicast`: P:07/0030
- `CablelessGetSimpleAPInfo_Broadcast`: P:07/0030
- `CablelessSetupUnlock_Unicast`: I:07/0100
- `CablelessSetupUnlock_Broadcast`: I:07/0100
- `CablelessSetupLock_Unicast`: I:07/0100
- `CablelessSetupLock_Broadcast`: I:07/0100
- `CablelessSetupSetDetailWirelessLAN_Unicast`: I:07/0010
- `CablelessSetupSetDetailWirelessLAN_Broadcast`: I:07/0010
- `CablelessSetupSetDetailStorage_Unicast`: I:07/0020[IsSupportCablelessStorage]
- `CablelessSetupSetDetailStorage_Broadcast`: I:07/0020[IsSupportCablelessStorage]

## PacketFormats

### ENPC.00_0000 (deviceType 00, function 0000)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`E000`
  - NICName: String(32)
  - NICTYPE: ULong(4)
  - NICVersionH: UShort(2)
  - NICVersionF: UShort(2)
  - MACAddress: MACAddress(6)
  - NICProtocol: ULong(4)
  - NICEnableProtocol: ULong(4)
  - ENPCVersion: Byte(1)
  - NICPhysicalType: Byte(1)
  - EncryptionMode: Byte(1)
  - EncryptionType: Byte(1)
  - SupportDevice: ULong(4)
- Recv packetType=`pq` result=`0000`
  - NICName: String(32)
  - NICTYPE: ULong(4)
  - NICVersionH: UShort(2)
  - NICVersionF: UShort(2)
  - MACAddress: MACAddress(6)
  - NICProtocol: ULong(4)
  - NICEnableProtocol: ULong(4)
  - ENPCVersion: Byte(1) default=0
  - NICPhysicalType: Byte(1) default=0
  - EncryptionMode: Byte(1) default=0
  - EncryptionType: Byte(1) default=0
  - SupportDevice: ULong(4) default=0

### ENPC.00_0005 (deviceType 00, function 0005)

- Send packetType=`IS`
- Recv packetType=`pq` result=`0000`
  - HardwareType: ULong(4)
  - SoftwareType: ULong(4)
  - WebAssistType: ULong(4)
  - UpdateProtcol: UShort(2)
  - NICSupportOperation: ULong(4)
  - NICEnableOperation: ULong(4)
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - HardwareType: ULong(4)
  - SoftwareType: ULong(4)
  - WebAssistType: ULong(4)
  - UpdateProtcol: UShort(2)

### ENPC.00_0007 (deviceType 00, function 0007)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - HardwareType: ULong(4)
  - SoftwareType: ULong(4)
  - WebAssistType: ULong(4)
  - UpdateProtcol: UShort(2)
  - NICSupportOperation: ULong(4)
  - NICEnableOperation: ULong(4)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - HardwareType: ULong(4)

### ENPC.00_0008 (deviceType 00, function 0008)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - CurrentTopology: ULong(4)
  - SupportTopology: ULong(4)
  - SupportTopologyType0: ULong(4)
  - SupportTopologyType1: ULong(4)
  - SupportTopologyType2: ULong(4)
  - SupportTopologyType3: ULong(4) default=11

### ENPC.00_0010 (deviceType 00, function 0010)

- Send packetType=`IS` fields: EnableIP:Byte, MACAddress:MACAddress, NICAutoIP:UShort, IPAddress:IPV4Address, SubnetMask:IPV4Address, Gateway:IPV4Address
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - EnableIP: Byte(1)
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - EnableIP: Byte(1)
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - EnableIP: Byte(1)
  - MACAddress: MACAddress(6)
  - NICAutoIP: UShort(2)
  - IPAddress: IPV4Address(4)
  - SubnetMask: IPV4Address(4)
  - Gateway: IPV4Address(4)
  - NICSupportIP: UShort(2) default=32783

### ENPC.00_0017 (deviceType 00, function 0017)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - ConflictIPAddress: IPV4Address(4)

### ENPC.00_0040 (deviceType 00, function 0040)

- Send packetType=`IS` fields: EnableMSNetwork:Byte, DomainName:String, NodeName:String
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - EnableMSNetwork: Byte(1)
  - DomainName: String(15)
  - NodeName: String(15)
  - GroupName: String(15)

### ENPC.00_0041 (deviceType 00, function 0041)

- Send packetType=`IS` fields: EnableMSNetwork:Byte, DomainName:String, NodeName:String, reserved:String, MACAddress:MACAddress
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - EnableMSNetwork: Byte(1)
  - DomainName: String(15)
  - NodeName: String(15)
  - reserved: String(15)
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - EnableMSNetwork: Byte(1)
  - DomainName: String(15)
  - NodeName: String(15)
  - reserved: String(15)
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - EnableMSNetwork: Byte(1)
  - DomainName: String(15)
  - NodeName: String(15)
  - GroupName: String(15)
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`FFFF`
  - EnableMSNetwork: Byte(1) default=0
  - DomainName: String(15) default=
  - NodeName: String(15) default=
  - GroupName: String(15) default=
  - MACAddress: MACAddress(6)

### ENPC.00_0052 (deviceType 00, function 0052)

- Send packetType=`IS` fields: MACAddress:MACAddress, WEPKeyInfo:WEPKeyInfo
- Send packetType=`IS` fields: MACAddress:MACAddress, CommunityType:Byte, RCThreshold:UShort, FragmentTreshold:UShort, APDensity:Byte
- Recv packetType=`pq` result=``
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - CommunityType: Byte(1)
  - RCThreshold: UShort(2)
  - FragmentTreshold: UShort(2)
  - APDensity: Byte(1)

### ENPC.00_0056 (deviceType 00, function 0056)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - ESSIDCount: Byte(1)
  - PacketID: Byte(1)
  - SignalLevelType: Byte(1)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)

### ENPC.00_0057 (deviceType 00, function 0057)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - ESSIDCount: Byte(1)
  - PacketID: Byte(1)
  - SignalLevelType: Byte(1)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)

### ENPC.00_0058 (deviceType 00, function 0058)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - IBSSIDCount: Byte(1)
  - PacketID: Byte(1)
  - SignalLevelType: Byte(1)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)

### ENPC.00_0059 (deviceType 00, function 0059)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - IBSSIDCount: Byte(1)
  - PacketID: Byte(1)
  - SignalLevelType: Byte(1)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)

### ENPC.00_005A (deviceType 00, function 005A)

- Send packetType=`C` fields: MACAddress:MACAddress, SSIDListRefresh:Byte
- Recv packetType=`c` result=`0000`
  - MACAddress: MACAddress(6)
  - SSIDListRefreshReply: Byte(1)

### ENPC.00_0064 (deviceType 00, function 0064)

- Send packetType=`IS` fields: MACAddress:MACAddress, AuthenticationAlgorithm:Byte, SecurityMode:Byte, DefaultWEPKey:Byte
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - SupportSecurity: UShort(2)
  - SupportWEPKeyNum: ByteArray(8)
  - SupportAuthenticationAuto: Byte(1)
  - AuthenticationAlgorithm: Byte(1)
  - SecurityMode: Byte(1)
  - DefaultWEPKey: Byte(1)
  - AdhocSupportSecurity: UShort(2) default=65535

### ENPC.00_0065 (deviceType 00, function 0065)

- Send packetType=`IS` fields: MACAddress:MACAddress, PasswordLength:Byte, Password:String
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=``

### ENPC.00_0069 (deviceType 00, function 0069)

- Send packetType=`IS` fields: MACAddress:MACAddress, EnableWirelessLAN:Byte
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - EnableWirelessLAN: Byte(1)

### ENPC.00_006B (deviceType 00, function 006B)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - LastSetupType: Byte(1)

### ENPC.00_006C (deviceType 00, function 006C)

- Send packetType=`IS` fields: MACAddress:MACAddress, SecurityPassword:VarByteArrayBytePrefix
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=``

### ENPC.00_0093 (deviceType 00, function 0093)

- Send packetType=`IS`
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - STAMode: Byte(1)
  - SendDataRate: UShort(2)
  - ReceiveDataRate: UShort(2)
  - Channel: UShort(2)
  - Channel2: UShort(2)
  - ConnectAPAddress: MACAddress(6)
  - SSID: String(32)
  - PhysicalType: Byte(1)
  - ModeName: String(32)
  - SignalStatus: Byte(1)
  - SendMCSIndex: Byte(1)
  - RecvMCSIndex: Byte(1)
  - Bandwidth: Byte(1)
  - GuardInterval: Byte(1)

### ENPC.00_0094 (deviceType 00, function 0094)

- Send packetType=`IS` fields: MACAddress:MACAddress, 802_11Mode:Byte, STAMode:Byte, SSID:String, Channel:UShort, DataRateType:Byte, DataRateParam1:UShort, DataRateParam2:UShort
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - 802_11Mode: Byte(1)
  - STAMode: Byte(1)
  - SSID: String(32)
  - Channel: UShort(2)
  - DataRateType: Byte(1)
  - DataRateParam1: UShort(2)
  - DataRateParam2: UShort(2)
  - SetupModeNum: Byte(1)
  - PacketID: Byte(1)
  - ModeNumber: Byte(1)
  - ModeName: String(32)
  - ModeNumber: Byte(1)
  - ModeName: String(32)
  - SupportSTAMode: Byte(1)
  - SupportChannel: Byte(1)
  - SupportSendDataRate: ULong(4)
  - SupportRecvDataRate: ULong(4)
  - SetupModeOption: UShort(2)
  - ModeNumber: Byte(1)
  - ModeName: String(32)
  - SupportSTAMode: Byte(1)
  - SupportChannel: Byte(1)
  - SupportSendDataRate: ULong(4)
  - SupportRecvDataRate: ULong(4)
  - SetupModeOption: UShort(2)
  - ModeNumber: Byte(1)
  - ModeName: String(32)
  - SupportSTAMode: Byte(1)
  - SupportChannel: Byte(1)
  - SupportSendDataRate: ULong(4)
  - SupportRecvDataRate: ULong(4)
  - SetupModeOption: UShort(2)
  - ModeNumber: Byte(1)
  - ModeName: String(32)
  - SupportSTAMode: Byte(1)
  - SupportChannel: Byte(1)
  - SupportSendDataRate: ULong(4)
  - SupportRecvDataRate: ULong(4)
  - SetupModeOption: UShort(2)
  - ModeNumber: Byte(1)
  - ModeName: String(32)
  - SupportSTAMode: Byte(1)
  - SupportChannel: Byte(1)
  - SupportSendDataRate: ULong(4)
  - SupportRecvDataRate: ULong(4)
  - SetupModeOption: UShort(2)
  - ModeNumber: Byte(1)
  - ModeName: String(32)
  - SupportSTAMode: Byte(1)
  - SupportChannel: Byte(1)
  - SupportSendDataRate: ULong(4)
  - SupportRecvDataRate: ULong(4)
  - SetupModeOption: UShort(2)
  - ModeNumber: Byte(1)
  - ModeName: String(32)
  - SupportSTAMode: Byte(1)
  - SupportChannel: Byte(1)
  - SupportSendDataRate: ULong(4)
  - SupportRecvDataRate: ULong(4)
  - SetupModeOption: UShort(2)
  - ModeNumber: Byte(1)
  - ModeName: String(32)
  - SupportSTAMode: Byte(1)
  - SupportChannel: Byte(1)
  - SupportSendDataRate: ULong(4)
  - SupportRecvDataRate: ULong(4)
  - SetupModeOption: UShort(2)
  - ModeNumber: Byte(1)
  - ModeName: String(32)
  - SupportSTAMode: Byte(1)
  - SupportChannel: Byte(1)
  - SupportSendDataRate: ULong(4)
  - SupportRecvDataRate: ULong(4)
  - SetupModeOption: UShort(2)

### ENPC.00_0096 (deviceType 00, function 0096)

- Send packetType=`IS` fields: MACAddress:MACAddress, PowerManagement:Byte, CommunityType:Byte, HiddenStationMode:Byte, RTSThreshold:UShort, FragmentThresholdMode:Byte, FragmentThreshold:UShort, RoamingMode:Byte, APDensity:Byte, WMM:Byte, AMPDU:Byte, AMSDU:Byte, Bandwidth:UShort
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - PowerManagement: Byte(1)
  - CommunityType: Byte(1)
  - HiddenStationMode: Byte(1)
  - RTSThreshold: UShort(2)
  - FragmentThresholdMode: Byte(1)
  - FragmentThreshold: UShort(2)
  - RoamingMode: Byte(1)
  - APDensity: Byte(1)
  - WMM: Byte(1)
  - AMPDU: Byte(1)
  - AMSDU: Byte(1)
  - SupportBandwidth: ULong(4)
  - Bandwidth: UShort(2)

### ENPC.00_0080 (deviceType 00, function 0080)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - NICSupportRally: UShort(2)

### ENPC.00_0081 (deviceType 00, function 0081)

- Send packetType=`IS` fields: MACAddress:MACAddress, EnableWSD:Byte, WSDDeviceName:String, WSDLocation:String
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - EnableWSD: Byte(1)
  - EnableWSDAttribute: Byte(1)
  - WSDDeviceName: String(127)
  - WSDLocation: String(127)

### ENPC.00_0100 (deviceType 00, function 0100)

- Send packetType=`IS` fields: MACAddress:MACAddress, LockMode:Byte, Timeout:UShort, Password:PasswordHash
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`3000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - LockStatus: Byte(1)
  - CipherType: UShort(2)
  - CipherKey: CipherKey(?)
- Recv packetType=`is` result=`E000`
  - MACAddress: MACAddress(6)
  - ENPCType: Byte(1)
  - SupportIPInformation: UShort(2)
  - SupportESSIDList: Byte(1)
  - SupportIBSSIDList: Byte(1)
  - SupportSetupInfo: Byte(1)
  - SupportWLanSettings: UShort(2)
  - SupportWindowsRallyFunction: Byte(1)
  - SupportCommonDeviceFunction: UShort(2)
  - SupportStrageDeviceFunction: UShort(2)
  - SupportPowerMgmtFunction: UShort(2) default=0
  - SupportSecurityFunction: UShort(2)
  - SupportFactoryResetFunction: UShort(2)
  - SupportPasswordAuthType: UShort(2)
- Recv packetType=`is` result=`E000`
  - MACAddress: MACAddress(6)
  - ENPCType: Byte(1)
  - SupportIPInformation: UShort(2)
  - SupportESSIDList: Byte(1)
  - SupportIBSSIDList: Byte(1)
  - SupportSetupInfo: Byte(1)
  - SupportWLanSettings: UShort(2)
  - SupportWindowsRallyFunction: Byte(1)
  - SupportCommonDeviceFunction: UShort(2)

### ENPC.00_0110 (deviceType 00, function 0110)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - CurrentPowerState: Byte(1)
  - PowerMgmtCommandSupport: UShort(2)
  - WakeupTime: UShort(2)

### ENPC.00_0111 (deviceType 00, function 0111)

- Send packetType=`C` fields: MACAddress:MACAddress, PowerMgmtCommand:Byte
- Recv packetType=`c` result=`0000`
  - MACAddress: MACAddress(6)
  - PowerMgmtCommandReply: Byte(1)

### ENPC.01_0001 (deviceType 01, function 0001)

- Send packetType=`IS` fields: MACAddress:MACAddress, PrinterService:Byte
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - PrinterService: Byte(1)

### ENPC.02_0000 (deviceType 02, function 0000)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - ConnectType: Byte(1)
  - ChannelInfo: UShort(2)
  - DeviceID: LengthString(?)
  - ModelName: NullString(?)

### ENPC.02_0001 (deviceType 02, function 0001)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`None` result=`0000`
  - MACAddress: MACAddress(6)
  - ConnectType: Byte(1)
  - ChannelInfo: UShort(2)
  - DeviceID: LengthString(?)
  - ModelName: NullString(?)

### ENPC.03_0000 (deviceType 03, function 0000)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - InterfaceType: Byte(1)
  - ConnectType: Byte(1)
  - PrinterID: Byte(1)
  - PrinterType: Byte(1)
  - PrinterVer: Byte(1)
  - ModelName: String(128)

### ENPC.03_0001 (deviceType 03, function 0001)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - InterfaceName: String(32)
  - ConnectType: Byte(1)
  - PrinterID: Byte(1)
  - PrinterType: Byte(1)
  - PrinterVer: Byte(1)
  - ModelName: String(128)

### ENPC.04_0000 (deviceType 04, function 0000)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - ConnectType: Byte(1)
  - ChannelInfo: UShort(2)
  - DeviceID: LengthString(?)
  - ModelName: NullString(?)

### ENPC.05_0000 (deviceType 05, function 0000)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - ConnectType: Byte(1)
  - SupportVersion: Byte(1)
  - DeviceID: LengthString(?)
  - ModelName: NullString(?)

### ENPC.05_0011 (deviceType 05, function 0011)

- Send packetType=`IS` fields: MACAddress:MACAddress, EnableShared:Byte, SharedName:String, AccessAttribute:Byte
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - EnableShared: Byte(1)
  - SharedName: String(12)
  - AccessAttribute: Byte(1)
  - SupportAccessAttribute: UShort(2)
  - StorageType: Byte(1) default=0
  - ShaerdStorageNum: Byte(1) default=1

### ENPC.05_0013 (deviceType 05, function 0013)

- Send packetType=`IS` fields: MACAddress:MACAddress, EnableShared:Byte, ShaerdStorageNum:Byte, SharedName:String, AccessAttribute:Byte
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - EnableShared: Byte(1)
  - AccessAttributeType: Byte(1)
  - ShaerdNameSize: Byte(1)
  - ShaerdStorageNum: Byte(1)
  - SharedName: String(80)
  - AccessAttribute: Byte(1)
  - SupportAccessAttribute: UShort(2)
  - StorageType: Byte(1)

### ENPC.07_0000 (deviceType 07, function 0000)

- Send packetType=`I` fields: MACAddress:ByteArray, HardwareType:ULong
- Recv packetType=`i` result=`0000`
  - MACAddress: MACAddress(6)
  - HardwareType: ULong(4)
  - CablelessSetupType: UShort(2)
  - CablelessSetupCapability: UShort(2)
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`3000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`7000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`7FFF`
  - MACAddress: MACAddress(6)

### ENPC.07_0010 (deviceType 07, function 0010)

- Send packetType=`I` fields: MACAddress:MACAddress, STAMode:Byte, Channel:Byte, SSID:String, SecurityMode:Byte, SecurityPassword:VarByteArrayBytePrefix
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)

### ENPC.07_0020 (deviceType 07, function 0020)

- Send packetType=`I` fields: MACAddress:MACAddress, EnableShared:Byte, Reserved:Byte
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)

### ENPC.07_0030 (deviceType 07, function 0030)

- Recv packetType=`p` result=`0000`
  - MACAddress: MACAddress(6)
  - SSID: String(32)
  - SupportClientCount: Byte(1)
  - ClientCount: Byte(1)
  - SecurityMode: Byte(1)
  - SecurityPassword: VarByteArrayBytePrefix(255)

### ENPC.07_0100 (deviceType 07, function 0100)

- Send packetType=`I` fields: MACAddress:MACAddress, LockMode:Byte, Timeout:UShort
- Recv packetType=`i` result=`0000`
  - MACAddress: MACAddress(6)
  - LockStatus: Byte(1)
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)


# protocol/E_UPNFL0.DAT.xml

## PacketLists (name -> functions)

- `Probe`: P:00/0000
- `CheckUnicast_Unicast`: Q:00/0000
- `CheckUnicast_Broadcast`: P:00/0000
- `GetListInfo_Unicast`: Q:00/0005, Q:00/0008, P:00/0050, P:00/0053, P:00/0060, P:00/0061, P:00/0093, P:00/0098, Q:02/0000[IsSupportPrinter], Q:04/0000[IsSupportScannerAndScanServer], Q:05/0000[IsSupportStorage]
- `GetListInfo_Broadcast`: P:00/0007, P:00/0008, P:00/0050, P:00/0053, P:00/0060, P:00/0061, P:00/0093, P:00/0098, P:02/0001[IsSupportPrinter], P:04/0000[IsSupportScannerAndScanServer], P:05/0000[IsSupportStorage]
- `GetDetail_Unicast`: Q:00/0000, Q:00/0008, Q:00/0010, Q:01/0001
- `GetDetail_Broadcast`: P:00/0000, P:00/0008, P:00/0010, P:01/0001
- `SetDetail_Unicast`: S:00/0010, S:01/0001
- `SetDetail_Broadcast`: I:00/0010, I:01/0001
- `GetLockStatus_Unicast`: Q:00/0100
- `GetLockStatus_Broadcast`: P:00/0100
- `GetSupportInformation_Unicast`: S:00/0100[IsExtendENPCVersionCheck]
- `GetSupportInformation_Broadcast`: I:00/0100[IsExtendENPCVersionCheck]
- `Unlock_Unicast`: S:00/0100
- `Unlock_Broadcast`: I:00/0100
- `Lock_Unicast`: S:00/0100
- `Lock_Broadcast`: I:00/0100
- `RebootPolling`: I:00/0100

## PacketFormats

### ENPC.00_0000 (deviceType 00, function 0000)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`E000`
  - NICName: String(32)
  - NICTYPE: ULong(4)
  - NICVersionH: UShort(2)
  - NICVersionF: UShort(2)
  - MACAddress: MACAddress(6)
  - NICProtocol: ULong(4)
  - NICEnableProtocol: ULong(4)
  - ENPCVersion: Byte(1)
  - NICPhysicalType: Byte(1)
  - EncryptionMode: Byte(1)
  - EncryptionType: Byte(1)
  - SupportDevice: ULong(4)
- Recv packetType=`pq` result=`0000`
  - NICName: String(32)
  - NICTYPE: ULong(4)
  - NICVersionH: UShort(2)
  - NICVersionF: UShort(2)
  - MACAddress: MACAddress(6)
  - NICProtocol: ULong(4)
  - NICEnableProtocol: ULong(4)
  - ENPCVersion: Byte(1) default=0
  - NICPhysicalType: Byte(1) default=0
  - EncryptionMode: Byte(1) default=0
  - EncryptionType: Byte(1) default=0
  - SupportDevice: ULong(4) default=0

### ENPC.00_0005 (deviceType 00, function 0005)

- Send packetType=`IS`
- Recv packetType=`pq` result=`0000`
  - HardwareType: ULong(4)
  - SoftwareType: ULong(4)
  - WebAssistType: ULong(4)
  - UpdateProtcol: UShort(2)
  - NICSupportOperation: ULong(4)
  - NICEnableOperation: ULong(4)
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - HardwareType: ULong(4)
  - SoftwareType: ULong(4)
  - WebAssistType: ULong(4)
  - UpdateProtcol: UShort(2)

### ENPC.00_0007 (deviceType 00, function 0007)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - HardwareType: ULong(4)
  - SoftwareType: ULong(4)
  - WebAssistType: ULong(4)
  - UpdateProtcol: UShort(2)
  - NICSupportOperation: ULong(4)
  - NICEnableOperation: ULong(4)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - HardwareType: ULong(4)

### ENPC.00_0008 (deviceType 00, function 0008)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - CurrentTopology: ULong(4)
  - SupportTopology: ULong(4)
  - SupportTopologyType0: ULong(4)
  - SupportTopologyType1: ULong(4)
  - SupportTopologyType2: ULong(4)
  - SupportTopologyType3: ULong(4) default=11

### ENPC.00_0010 (deviceType 00, function 0010)

- Send packetType=`IS` fields: EnableIP:Byte, MACAddress:MACAddress, NICAutoIP:UShort, IPAddress:IPV4Address, SubnetMask:IPV4Address, Gateway:IPV4Address
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - EnableIP: Byte(1)
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - EnableIP: Byte(1)
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - EnableIP: Byte(1)
  - MACAddress: MACAddress(6)
  - NICAutoIP: UShort(2)
  - IPAddress: IPV4Address(4)
  - SubnetMask: IPV4Address(4)
  - Gateway: IPV4Address(4)
  - NICSupportIP: UShort(2) default=32783

### ENPC.00_0017 (deviceType 00, function 0017)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - ConflictIPAddress: IPV4Address(4)

### ENPC.00_0040 (deviceType 00, function 0040)

- Send packetType=`IS` fields: EnableMSNetwork:Byte, DomainName:String, NodeName:String
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - EnableMSNetwork: Byte(1)
  - DomainName: String(15)
  - NodeName: String(15)
  - GroupName: String(15)

### ENPC.00_0041 (deviceType 00, function 0041)

- Send packetType=`IS` fields: EnableMSNetwork:Byte, DomainName:String, NodeName:String, reserved:String, MACAddress:MACAddress
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - EnableMSNetwork: Byte(1)
  - DomainName: String(15)
  - NodeName: String(15)
  - reserved: String(15)
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - EnableMSNetwork: Byte(1)
  - DomainName: String(15)
  - NodeName: String(15)
  - reserved: String(15)
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - EnableMSNetwork: Byte(1)
  - DomainName: String(15)
  - NodeName: String(15)
  - GroupName: String(15)
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`FFFF`
  - EnableMSNetwork: Byte(1) default=0
  - DomainName: String(15) default=
  - NodeName: String(15) default=
  - GroupName: String(15) default=
  - MACAddress: MACAddress(6)

### ENPC.00_0050 (deviceType 00, function 0050)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - PhysicalType: UShort(2)

### ENPC.00_0052 (deviceType 00, function 0052)

- Send packetType=`IS` fields: MACAddress:MACAddress, WEPKeyInfo:WEPKeyInfo
- Send packetType=`IS` fields: MACAddress:MACAddress, CommunityType:Byte, RCThreshold:UShort, FragmentTreshold:UShort, APDensity:Byte
- Recv packetType=`pq` result=``
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - CommunityType: Byte(1)
  - RCThreshold: UShort(2)
  - FragmentTreshold: UShort(2)
  - APDensity: Byte(1)

### ENPC.00_0053 (deviceType 00, function 0053)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - STAMode: Byte(1)
  - DataRate: Byte(1)
  - Channel: Byte(1)
  - NoiseLevel: Byte(1)
  - SignalLevel: Byte(1)
  - ConnectAPAddress: MACAddress(6)
  - SSID: String(32)

### ENPC.00_0056 (deviceType 00, function 0056)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - ESSIDCount: Byte(1)
  - PacketID: Byte(1)
  - SignalLevelType: Byte(1)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)

### ENPC.00_0057 (deviceType 00, function 0057)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - ESSIDCount: Byte(1)
  - PacketID: Byte(1)
  - SignalLevelType: Byte(1)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)
  - ESSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - ESSIDOption: String(13)

### ENPC.00_0058 (deviceType 00, function 0058)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - IBSSIDCount: Byte(1)
  - PacketID: Byte(1)
  - SignalLevelType: Byte(1)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)

### ENPC.00_0059 (deviceType 00, function 0059)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - IBSSIDCount: Byte(1)
  - PacketID: Byte(1)
  - SignalLevelType: Byte(1)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)
  - IBSSIDName: String(32)
  - ChannelNum: Byte(1)
  - SecurityType: Byte(1)
  - DisplayString: String(16)
  - SignalLevel: Byte(1)
  - PhysicalType: UShort(2)
  - Bandwidth: Byte(1)
  - IBSSIDOption: String(13)

### ENPC.00_0060 (deviceType 00, function 0060)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - STAMode: Byte(1)
  - PowerManagement: Byte(1)
  - HiddenStationMode: Byte(1)
  - RTSThreshold: Byte(1)
  - FragmentThresholdMode: Byte(1)
  - FragmentThreshold: Byte(1)
  - RoamingMode: Byte(1)
  - APDensity: Byte(1)
  - SignalStatus: Byte(1)
  - WPSSupported: Byte(1)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - STAMode: Byte(1)
  - PowerManagement: Byte(1)
  - HiddenStationMode: Byte(1)
  - RTSThreshold: Byte(1)
  - FragmentThresholdMode: Byte(1)
  - FragmentThreshold: Byte(1)
  - RoamingMode: Byte(1)
  - APDensity: Byte(1)
  - SignalStatus: Byte(1)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - STAMode: Byte(1)
  - PowerManagement: Byte(1)
  - HiddenStationMode: Byte(1)
  - RTSThreshold: Byte(1)
  - FragmentThresholdMode: Byte(1)
  - FragmentThreshold: Byte(1)
  - RoamingMode: Byte(1)
  - APDensity: Byte(1)

### ENPC.00_0061 (deviceType 00, function 0061)

- Send packetType=`IS`
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`p` result=`4000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - STAMode: Byte(1)
  - DataRate: UShort(2)
  - Channel: Byte(1)
  - NoiseLevel: Byte(1)
  - SignalLevel: Byte(1)
  - ConnectAPAddress: MACAddress(6)
  - SSID: String(32)
  - PhysicalType: Byte(1)
  - ModeName: String(32)
  - SignalStatus: Byte(1)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - STAMode: Byte(1)
  - DataRate: UShort(2)
  - Channel: Byte(1)
  - NoiseLevel: Byte(1)
  - SignalLevel: Byte(1)
  - ConnectAPAddress: MACAddress(6)
  - SSID: String(32)
  - PhysicalType: Byte(1)
  - ModeName: String(32)

### ENPC.00_0064 (deviceType 00, function 0064)

- Send packetType=`IS` fields: MACAddress:MACAddress, AuthenticationAlgorithm:Byte, SecurityMode:Byte, DefaultWEPKey:Byte
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - SupportSecurity: UShort(2)
  - SupportWEPKeyNum: ByteArray(8)
  - SupportAuthenticationAuto: Byte(1)
  - AuthenticationAlgorithm: Byte(1)
  - SecurityMode: Byte(1)
  - DefaultWEPKey: Byte(1)
  - AdhocSupportSecurity: UShort(2) default=65535

### ENPC.00_0065 (deviceType 00, function 0065)

- Send packetType=`IS` fields: MACAddress:MACAddress, PasswordLength:Byte, Password:String
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=``

### ENPC.00_0069 (deviceType 00, function 0069)

- Send packetType=`IS` fields: MACAddress:MACAddress, EnableWirelessLAN:Byte
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - EnableWirelessLAN: Byte(1)

### ENPC.00_006B (deviceType 00, function 006B)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - LastSetupType: Byte(1)

### ENPC.00_006C (deviceType 00, function 006C)

- Send packetType=`IS` fields: MACAddress:MACAddress, SecurityPassword:VarByteArrayBytePrefix
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=``

### ENPC.00_0093 (deviceType 00, function 0093)

- Send packetType=`IS`
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - STAMode: Byte(1)
  - SendDataRate: UShort(2)
  - ReceiveDataRate: UShort(2)
  - Channel: UShort(2)
  - Channel2: UShort(2)
  - ConnectAPAddress: MACAddress(6)
  - SSID: String(32)
  - PhysicalType: Byte(1)
  - ModeName: String(32)
  - SignalStatus: Byte(1)
  - SendMCSIndex: Byte(1)
  - RecvMCSIndex: Byte(1)
  - Bandwidth: Byte(1)
  - GuardInterval: Byte(1)

### ENPC.00_0094 (deviceType 00, function 0094)

- Send packetType=`IS` fields: MACAddress:MACAddress, 802_11Mode:Byte, STAMode:Byte, SSID:String, Channel:UShort, DataRateType:Byte, DataRateParam1:UShort, DataRateParam2:UShort
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - 802_11Mode: Byte(1)
  - STAMode: Byte(1)
  - SSID: String(32)
  - Channel: UShort(2)
  - DataRateType: Byte(1)
  - DataRateParam1: UShort(2)
  - DataRateParam2: UShort(2)
  - SetupModeNum: Byte(1)
  - PacketID: Byte(1)
  - ModeNumber: Byte(1)
  - ModeName: String(32)
  - ModeNumber: Byte(1)
  - ModeName: String(32)
  - SupportSTAMode: Byte(1)
  - SupportChannel: Byte(1)
  - SupportSendDataRate: ULong(4)
  - SupportRecvDataRate: ULong(4)
  - SetupModeOption: UShort(2)
  - ModeNumber: Byte(1)
  - ModeName: String(32)
  - SupportSTAMode: Byte(1)
  - SupportChannel: Byte(1)
  - SupportSendDataRate: ULong(4)
  - SupportRecvDataRate: ULong(4)
  - SetupModeOption: UShort(2)
  - ModeNumber: Byte(1)
  - ModeName: String(32)
  - SupportSTAMode: Byte(1)
  - SupportChannel: Byte(1)
  - SupportSendDataRate: ULong(4)
  - SupportRecvDataRate: ULong(4)
  - SetupModeOption: UShort(2)
  - ModeNumber: Byte(1)
  - ModeName: String(32)
  - SupportSTAMode: Byte(1)
  - SupportChannel: Byte(1)
  - SupportSendDataRate: ULong(4)
  - SupportRecvDataRate: ULong(4)
  - SetupModeOption: UShort(2)
  - ModeNumber: Byte(1)
  - ModeName: String(32)
  - SupportSTAMode: Byte(1)
  - SupportChannel: Byte(1)
  - SupportSendDataRate: ULong(4)
  - SupportRecvDataRate: ULong(4)
  - SetupModeOption: UShort(2)
  - ModeNumber: Byte(1)
  - ModeName: String(32)
  - SupportSTAMode: Byte(1)
  - SupportChannel: Byte(1)
  - SupportSendDataRate: ULong(4)
  - SupportRecvDataRate: ULong(4)
  - SetupModeOption: UShort(2)
  - ModeNumber: Byte(1)
  - ModeName: String(32)
  - SupportSTAMode: Byte(1)
  - SupportChannel: Byte(1)
  - SupportSendDataRate: ULong(4)
  - SupportRecvDataRate: ULong(4)
  - SetupModeOption: UShort(2)
  - ModeNumber: Byte(1)
  - ModeName: String(32)
  - SupportSTAMode: Byte(1)
  - SupportChannel: Byte(1)
  - SupportSendDataRate: ULong(4)
  - SupportRecvDataRate: ULong(4)
  - SetupModeOption: UShort(2)
  - ModeNumber: Byte(1)
  - ModeName: String(32)
  - SupportSTAMode: Byte(1)
  - SupportChannel: Byte(1)
  - SupportSendDataRate: ULong(4)
  - SupportRecvDataRate: ULong(4)
  - SetupModeOption: UShort(2)

### ENPC.00_0096 (deviceType 00, function 0096)

- Send packetType=`IS` fields: MACAddress:MACAddress, PowerManagement:Byte, CommunityType:Byte, HiddenStationMode:Byte, RTSThreshold:UShort, FragmentThresholdMode:Byte, FragmentThreshold:UShort, RoamingMode:Byte, APDensity:Byte, WMM:Byte, AMPDU:Byte, AMSDU:Byte, Bandwidth:UShort
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - PowerManagement: Byte(1)
  - CommunityType: Byte(1)
  - HiddenStationMode: Byte(1)
  - RTSThreshold: UShort(2)
  - FragmentThresholdMode: Byte(1)
  - FragmentThreshold: UShort(2)
  - RoamingMode: Byte(1)
  - APDensity: Byte(1)
  - WMM: Byte(1)
  - AMPDU: Byte(1)
  - AMSDU: Byte(1)
  - SupportBandwidth: ULong(4)
  - Bandwidth: UShort(2)

### ENPC.00_0100 (deviceType 00, function 0100)

- Send packetType=`IS` fields: MACAddress:MACAddress, LockMode:Byte, Timeout:UShort, Password:PasswordHash
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`3000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - LockStatus: Byte(1)
  - CipherType: UShort(2)
  - CipherKey: CipherKey(?)
- Recv packetType=`is` result=`E000`
  - MACAddress: MACAddress(6)
  - ENPCType: Byte(1)
  - SupportIPInformation: UShort(2) default=0
  - SupportESSIDList: Byte(1) default=0
  - SupportIBSSIDList: Byte(1) default=0
  - SupportSetupInfo: Byte(1) default=0
  - SupportWLanSettings: UShort(2) default=0
  - SupportWindowsRallyFunction: Byte(1) default=0
  - SupportCommonDeviceFunction: UShort(2) default=0
  - SupportStrageDeviceFunction: UShort(2) default=0
  - SupportPowerMgmtFunction: UShort(2) default=0
  - SupportSecurityFunction: UShort(2) default=0
  - SupportFactoryResetFunction: UShort(2) default=0
  - SupportPasswordAuthType: UShort(2) default=0

### ENPC.01_0001 (deviceType 01, function 0001)

- Send packetType=`IS` fields: MACAddress:MACAddress, PrinterService:Byte
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - PrinterService: Byte(1)

### ENPC.02_0000 (deviceType 02, function 0000)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - ConnectType: Byte(1)
  - ChannelInfo: UShort(2)
  - DeviceID: LengthString(?)
  - ModelName: NullString(?)

### ENPC.02_0001 (deviceType 02, function 0001)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`None` result=`0000`
  - MACAddress: MACAddress(6)
  - ConnectType: Byte(1)
  - ChannelInfo: UShort(2)
  - DeviceID: LengthString(?)
  - ModelName: NullString(?)

### ENPC.04_0000 (deviceType 04, function 0000)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - ConnectType: Byte(1)
  - ChannelInfo: UShort(2)
  - DeviceID: LengthString(?)
  - ModelName: NullString(?)

### ENPC.05_0000 (deviceType 05, function 0000)

- Send packetType=`IS`
- Recv packetType=`is` result=``
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - ConnectType: Byte(1)
  - SupportVersion: Byte(1)
  - DeviceID: LengthString(?)
  - ModelName: NullString(?)

### ENPC.05_0011 (deviceType 05, function 0011)

- Send packetType=`IS` fields: MACAddress:MACAddress, EnableShared:Byte, SharedName:String, AccessAttribute:Byte
- Recv packetType=`s` result=``
- Recv packetType=`i` result=`0000`
- Recv packetType=`i` result=`1000`
  - MACAddress: MACAddress(6)
- Recv packetType=`i` result=`2000`
  - MACAddress: MACAddress(6)
- Recv packetType=`pq` result=`0000`
  - MACAddress: MACAddress(6)
  - EnableShared: Byte(1)
  - SharedName: String(12)
  - AccessAttribute: Byte(1)
  - SupportAccessAttribute: UShort(2)

