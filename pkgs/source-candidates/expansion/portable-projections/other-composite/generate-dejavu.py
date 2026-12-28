#!/usr/bin/env python3
"""Generate the exact reviewed DPF DejaVuSans font from its pinned C array, offline.
No other array or arbitrary binary is accepted; input and output SHA are fixed.
"""
import argparse,hashlib,pathlib,re
p=argparse.ArgumentParser();p.add_argument('source',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
data=a.source.read_bytes()
if hashlib.sha256(data).hexdigest()!= 'fd6548c41db01e44ff1d0ec2830a81c5b3c2baf8609811effa95c795bcdd9f4e': raise SystemExit("wrong pinned Resources.cpp")
text=data.decode('utf-8')
m=re.search(r"static const unsigned char temp1\[\]\s*=\s*\{([0-9,\s]+)\};",text)
if m is None: raise SystemExit("missing pinned font array")
payload=bytes(int(n) for n in re.findall(r"\d+",m.group(1)))
if len(payload)!=741538 or payload[-2:]!=b'\0\0': raise SystemExit('wrong font payload size or padding')
font=payload[:-2]
if hashlib.sha256(font).hexdigest()!='08ca98e69d9d8fa1065584b4f9ab7d49b6205abea6572b90e171b254845bb990': raise SystemExit('font SHA256 mismatch')
if hashlib.sha1(b'blob '+str(len(font)).encode()+b'\0'+font).hexdigest()!='9d40c325694b3bfb8cdd4c0146ad44379d5c4ade': raise SystemExit('font Git blob mismatch')
with a.output.open('xb') as f:f.write(font)
print('verified exact DPF DejaVuSans.ttf')
