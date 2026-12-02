#!/usr/bin/env python3
"""Render decoded ENCM XML (from encm_to_xml.py) as a markdown field-layout table. Analysis aid."""
import sys, re
import xml.etree.ElementTree as ET
SZ = {'Byte': '1', 'UShort': '2', 'ULong': '4', 'MACAddress': '6', 'IPV4Address': '4'}
def load(p):
    s = open(p, encoding='latin1').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    return ET.fromstring(s)
for p in sys.argv[1:]:
    r = load(p); print(f"\n# {p}\n")
    print("## PacketLists (name -> functions)\n")
    for pl in r.iter('PacketList'):
        fs = [f"{f.get('packetType')}:{f.get('deviceType')}/{f.get('function')}" + (f"[{f.get('condition')}]" if f.get('condition') else '') for f in pl.iter('Function')]
        print(f"- `{pl.get('name')}`: " + ', '.join(fs))
    print("\n## PacketFormats\n")
    for pf in r.iter('PacketFormat'):
        print(f"### {pf.get('propertyPath')} (deviceType {pf.get('deviceType')}, function {pf.get('function')})\n")
        for e in pf:
            if e.tag == 'SendDataFormat':
                print(f"- Send packetType=`{e.get('packetType')}`" + (' fields: ' + ', '.join(f"{f.get('name')}:{f.get('type')}" for f in e.iter('Field')) if list(e.iter('Field')) else ''))
            elif e.tag == 'RecvDataFormat':
                print(f"- Recv packetType=`{e.get('packetType')}` result=`{e.get('result')}`")
                for f in e.iter('Field'):
                    t = f.get('type'); sz = f.get('size') or SZ.get(t, '?')
                    d = f" default={f.get('defaultValue')}" if f.get('defaultValue') is not None else ''
                    print(f"  - {f.get('name')}: {t}({sz}){d}")
        print()
