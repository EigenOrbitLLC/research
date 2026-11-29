"""Run trifix.py over all targets, 8 parallel low-priority workers; output outP.log (sorted)."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
R = {3: range(2, 301), 4: range(3, 79), 5: range(4, 43), 6: range(4, 28)}
jobs = sorted(((n, k) for k, ns in R.items() for n in ns), key=lambda t: -t[0])
FL = (0x00004000 | 0x08000000) if os.name == 'nt' else 0  # low priority, no console window (Windows only)
def run(nk):
    return subprocess.run([sys.executable, 'trifix.py', str(nk[0]), str(nk[1])], capture_output=True, text=True,
                          creationflags=FL).stdout.strip()
with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(run, jobs))
open('outP.log', 'w').write('\n'.join(sorted(res, key=lambda s: (int(s.split('k=')[1].split()[0]), int(s.split('n=')[1].split()[0])))) + '\n')
print('done', len(res))
