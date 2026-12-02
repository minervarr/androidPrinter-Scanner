#!/usr/bin/env python3
"""Decode an ENCM container to XML (analysis aid; format inferred statically, unvalidated).
Layout (inferred): 0x00 'ENCM'; 0x50: string table of 1-byte-length strings ending with a 0-length
entry; then 0x02 decl version (u16 len,str), 0x03 encoding (u16 len,str); node stream:
0x10 u16 name-idx = start element, 0x11 u16 idx = end element, 0x20 u16 name u16 value = attribute, 0x22 u16 name = attribute with empty value (inferred),
0x30 u16 len + bytes = text. Attribute values are stored bitwise-NOT encoded."""
import sys
from xml.sax.saxutils import escape, quoteattr
d = open(sys.argv[1], 'rb').read()
i = int(sys.argv[2], 0) if len(sys.argv) > 2 else 0x50
tab = []
while d[i] != 0:
    n = d[i]; tab.append(d[i+1:i+1+n]); i += 1 + n
i += 1
nt = lambda b: bytes((~c) & 0xff for c in b).decode('latin1')
pl = lambda b: b.decode('latin1')
print(f"<!-- table={len(tab)} entries, stream@0x{i:x} -->", file=sys.stderr)
u16 = lambda p: int.from_bytes(d[p:p+2], 'big')
out = []; stack = []; pending = None; errors = 0
def flush():
    global pending
    if pending is not None:
        tag, attrs = pending
        out.append('<' + tag + ''.join(f' {k}={quoteattr(v)}' for k, v in attrs) + '>')
        pending = None
while i < len(d):
    t = d[i]
    if t == 0x02 or t == 0x03:
        l = u16(i+1); out.append(f"<!-- decl {t}: {d[i+3:i+3+l].decode('latin1')} -->"); i += 3 + l
    elif t == 0x10:
        flush(); pending = (pl(tab[u16(i+1)]), []); stack.append(u16(i+1)); i += 3
    elif t == 0x20:
        pending[1].append((pl(tab[u16(i+1)]), nt(tab[u16(i+3)]))); i += 5
    elif t == 0x22:
        pending[1].append((pl(tab[u16(i+1)]), '')); i += 3
    elif t == 0x30:
        flush(); l = u16(i+1); out.append(escape(d[i+3:i+3+l].decode('latin1'))); i += 3 + l
    elif t == 0x11:
        flush(); idx = u16(i+1)
        if not stack or stack[-1] != idx: errors += 1
        else: stack.pop()
        out.append('</' + pl(tab[idx]) + '>'); i += 3
    else:
        print(f"<!-- stop at 0x{i:x} byte {t:02x}; stack={len(stack)} errors={errors} -->", file=sys.stderr); break
print(''.join(out))
