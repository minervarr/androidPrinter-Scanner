#!/usr/bin/env python3
"""Flat token dump of an ENCM container (analysis aid, not product code).
Format (observed, static): 'ENCM' magic; then length-prefixed strings. Schema/tag names are
plain ASCII; value strings are bitwise-NOT encoded. Tree structure NOT yet resolved.
usage: encm_dump.py <file> [start_offset]"""
import sys
d = open(sys.argv[1], 'rb').read()
i = int(sys.argv[2], 0) if len(sys.argv) > 2 else 0x50
pr = lambda b: all(0x20 <= c < 0x7f for c in b)
print(f"# {sys.argv[1]} size={len(d)} magic={d[:4]!r}")
while i < len(d):
    l = d[i]; b = d[i+1:i+1+l]
    if l and len(b) == l and pr(b): print(f"{i:06x} P {b.decode()}"); i += 1 + l; continue
    nb = bytes((~c) & 0xff for c in b)
    if l and len(b) == l and pr(nb): print(f"{i:06x} N {nb.decode()}"); i += 1 + l; continue
    print(f"{i:06x} ? {d[i]:02x}"); i += 1
