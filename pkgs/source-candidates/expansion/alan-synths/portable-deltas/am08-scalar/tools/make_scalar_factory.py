#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
# Local scalar-only data generator. No BQ_PTN files or original mixed generator used.
from pathlib import Path
import json
root=Path(__file__).resolve().parent.parent
out=[]
for kind,count,macro in [('PATCH',64,'AM_FACTORY_PATCHES'),('PATPRE',8,'AM_FACTORY_PRESETS')]:
    out.append('#ifdef '+macro)
    for idx in range(1,count+1):
        b=(root/'patches'/f'JP08_{kind}{idx}.PRM').read_bytes()
        t=b.decode('ascii')
        out.append(json.dumps(t,ensure_ascii=True)+',')
    out.append('#endif')
(root/'dsp/ScalarFactoryData.inc').write_text('\n'.join(out)+'\n')
