#!/usr/bin/env python3
"""Idempotent text patches for index.html. usage: apply_patches.py index.html
Each patch: (name, old, new). If old is present -> replace; if new already present -> skip; else fail."""
import sys

PATCHES = [
    ("crossfader starts centered (value)",
     "xf=(616-532)/190,syncOn=false",
     "xf=.5,syncOn=false"),
    ("crossfader handle starts centered (position)",
     "#xfh{left:594px;top:539px;transform:rotate(90deg)}",
     "#xfh{left:605px;top:539px;transform:rotate(90deg)}"),
]

path = sys.argv[1]
s = open(path, encoding='utf-8').read()
bad = 0
for name, old, new in PATCHES:
    if old in s:
        if s.count(old) != 1:
            print('FAIL (not unique):', name); bad += 1; continue
        s = s.replace(old, new); print('applied:', name)
    elif new in s:
        print('already applied:', name)
    else:
        print('FAIL (not found):', name); bad += 1
if bad:
    sys.exit(1)
open(path, 'w', encoding='utf-8').write(s)
