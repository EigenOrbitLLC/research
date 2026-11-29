"""s7: trifix.py (program P) for k=3 n=301..500, 14 parallel low-priority workers -> outP3.log (sorted, written as it goes to outP3.partial)."""
import os, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor
FL = (0x00004000 | 0x08000000) if os.name == 'nt' else 0  # low priority, no console window (Windows only)
import os, re
done = {int(re.search(r'n=(\d+)', l).group(1)) for l in open('outP3.partial') if 'n=' in l} if os.path.exists('outP3.partial') else set()
lock = threading.Lock(); part = open('outP3.partial', 'a')
def run(n):
    s = subprocess.run([sys.executable, 'trifix.py', str(n), '3'], capture_output=True, text=True, creationflags=FL).stdout.strip()
    with lock: part.write(s + '\n'); part.flush()
    return s
with ThreadPoolExecutor(14) as ex:
    list(ex.map(run, [n for n in range(500, 300, -1) if n not in done]))
res = sorted(set(l.strip() for l in open('outP3.partial') if 'n=' in l))
open('outP3.log', 'w').write('\n'.join(sorted(res, key=lambda s: int(s.split('n=')[1].split()[0]))) + '\n')
print('done', len(res))
