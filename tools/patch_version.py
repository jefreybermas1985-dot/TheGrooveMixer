#!/usr/bin/env python3
"""Read or bump versionCode inside a binary AndroidManifest.xml (AXML).
usage: patch_version.py read  AndroidManifest.xml
       patch_version.py write AndroidManifest.xml NEW_CODE"""
import struct, sys

def u16(b, o): return struct.unpack_from('<H', b, o)[0]
def u32(b, o): return struct.unpack_from('<I', b, o)[0]

def strings(b):
    off = 8
    while off < len(b):
        t, hs, size = u16(b, off), u16(b, off + 2), u32(b, off + 4)
        if t == 0x0001:
            cnt, _, flags, sstart = u32(b, off + 8), u32(b, off + 12), u32(b, off + 16), u32(b, off + 20)
            utf8 = bool(flags & 0x100)
            out = []
            for i in range(cnt):
                so = off + sstart + u32(b, off + hs + 4 * i)
                if utf8:
                    p = so
                    l = b[p]; p += 2 if l & 0x80 else 1
                    bl = b[p]; p += 1
                    if bl & 0x80:
                        bl = ((bl & 0x7f) << 8) | b[p]; p += 1
                    out.append(b[p:p + bl].decode('utf-8', 'replace'))
                else:
                    n = u16(b, so); so += 2
                    if n & 0x8000: n = ((n & 0x7fff) << 16) | u16(b, so); so += 2
                    out.append(b[so:so + 2 * n].decode('utf-16le', 'replace'))
            return out
        off += size
    return []

def find_attr(b, name):
    s = strings(b)
    idx = s.index(name)
    off = 8
    while off < len(b):
        t, hs, size = u16(b, off), u16(b, off + 2), u32(b, off + 4)
        if t == 0x0102:
            if s[u32(b, off + 20)] == 'manifest':
                astart, asize, acount = u16(b, off + 24), u16(b, off + 26), u16(b, off + 28)
                base = off + 16 + astart
                for i in range(acount):
                    a = base + i * asize
                    if u32(b, a + 4) == idx:
                        return a + 16  # offset of data field
        off += size
    raise SystemExit('attribute not found: ' + name)

if __name__ == '__main__':
    mode, path = sys.argv[1], sys.argv[2]
    b = bytearray(open(path, 'rb').read())
    d = find_attr(b, 'versionCode')
    if mode == 'read':
        print(u32(b, d))
    else:
        struct.pack_into('<I', b, d, int(sys.argv[3]))
        open(path, 'wb').write(b)
        print(int(sys.argv[3]))
