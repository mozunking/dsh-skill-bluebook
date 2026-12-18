# -*- coding: utf-8 -*-
"""收敛式栅格化：多轮扫描，直到所有在范围内原件的 -打印版 都比原件新。"""
import glob, os, re, subprocess, time, json

import sys
D = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
SC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rasterize_300dpi.py')
EXCL = ['备份', '打印版', '作废', 'out22', 'test', '冲刺', '合册', 'U1U2', '插页', '样张']
PAT = [r'^七上.*-知识册-.*\.pdf$', r'^七上.*-题型库-.*\.pdf$',
       r'^三上.*-知识册-.*\.pdf$', r'^三上.*-题型库-.*\.pdf$']
LOG = open('/tmp/g7_conv.log', 'a', buffering=1)


def scope():
    out = []
    for p in sorted(glob.glob(D + '/*.pdf')):
        b = os.path.basename(p)
        if any(x in b for x in EXCL):
            continue
        if not any(re.match(x, b) for x in PAT):
            continue
        out.append(p)
    return out


def dst(p):
    return os.path.splitext(p)[0] + '-打印版.pdf'


def pages(p):
    r = subprocess.run(['pdfinfo', p], capture_output=True, text=True, errors='replace')
    for ln in r.stdout.splitlines():
        if ln.startswith('Pages:'):
            return ln.split(':', 1)[1].strip()
    return '?'


def stale():
    s = []
    for p in scope():
        e = dst(p)
        if not os.path.exists(e):
            s.append(p)
        elif os.path.getmtime(e) < os.path.getmtime(p):
            s.append(p)
        elif pages(e) != pages(p):
            s.append(p)
    return s


tries = {}
rounds = int(os.environ.get('ROUNDS', '5'))
for rnd in range(1, rounds + 1):
    todo = stale()
    LOG.write('--- round %d %s stale=%d %s\n' % (rnd, time.strftime('%H:%M:%S'), len(todo),
                                                 [os.path.basename(x) for x in todo]))
    if not todo:
        LOG.write('CONVERGED\n')
        break
    for p in todo:
        tries[p] = tries.get(p, 0) + 1
        if tries[p] > 3:
            LOG.write('GIVE-UP (超过3次) %s\n' % os.path.basename(p))
            continue
        LOG.write('RUN[%d] %s %s\n' % (tries[p], os.path.basename(p), time.strftime('%H:%M:%S')))
        r = subprocess.run(['python3', SC, p], capture_output=True, text=True, errors='replace')
        out = [l for l in (r.stdout + r.stderr).splitlines()
               if 'Syntax Error' not in l and l.strip()]
        LOG.write('   rc=%d %s\n' % (r.returncode, ' | '.join(out)[:300]))
    time.sleep(10)
else:
    LOG.write('MAX-ROUNDS reached\n')

left = stale()
LOG.write('FINAL %s stale_left=%d %s\n' % (time.strftime('%H:%M:%S'), len(left),
                                           [os.path.basename(x) for x in left]))
