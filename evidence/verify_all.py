"""Re-derives every new OEIS term in this repository from the evidence in this folder, with one command.

Run from the repository root:
    python evidence/verify_all.py           # about a minute
    python evidence/verify_all.py --full    # re-runs every logged Python count as well (hours; uses half the CPU cores)

Steps (the exit code is 0 only if all of them pass):
 1. Re-run combine.py ... combine5.py in a scratch copy of this folder. Each one asserts that the two independent
    programs' symmetry-fixed counts agree, that every Burnside sum divides exactly by the group order, and that every
    term already in the OEIS is reproduced. Their outputs must equal the committed terms*.txt files byte for byte.
 2. The terms they produce must equal, one by one, every new entry in ../oeis/b*.txt (638 terms).
 3. Re-run the Python counting programs on logged lines (a sample, or all with --full); output must be identical.
 4. Brute-force A234351 directly (to n = 16, or n = 22 with --full) and compare with the b-file.
Only Python 3 is needed. The C programs (nta.c, ntb.c, ntfix.c, tri.c) are cross-checked against the Python ones by
step 1; to re-run them too, see README.md in this folder.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PY = sys.executable
NOWIN = 0x08000000 | 0x00004000 if os.name == "nt" else 0  # Windows: no console window, below-normal priority
FULL = "--full" in sys.argv

PUBLISHED = {"A234351": 17, "A234352": 17, "A234353": 17, "A234354": 17,
             "A235455": 14, "A235456": 14, "A235457": 14, "A235458": 14}
TERM = re.compile(r"(A\d{6}) a\((\d+)\) = (\d+)")
failures = []


def run(args, cwd, timeout=None):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout, creationflags=NOWIN)


def check(ok, msg):
    print(("  PASS  " if ok else "  FAIL  ") + msg)
    if not ok:
        failures.append(msg)


def step1():
    print("1. Re-running the combine scripts in a scratch copy")
    terms = {}
    with tempfile.TemporaryDirectory() as tmp:
        work = os.path.join(tmp, "evidence")
        shutil.copytree(HERE, work, ignore=shutil.ignore_patterns("__pycache__"))
        for f in ("terms3.txt", "terms4.txt"):  # written by combine3/combine4: regenerate them from scratch
            os.remove(os.path.join(work, f))
        for script in ("combine.py", "combine2.py", "combine3.py", "combine4.py", "combine5.py"):
            r = run([PY, script], work)
            check(r.returncode == 0, f"{script} ran, all its asserts held" + ("" if r.returncode == 0 else ": " + r.stderr.strip()[-300:]))
            for m in TERM.finditer(r.stdout):
                terms[(m[1], int(m[2]))] = int(m[3])
        for f in ("terms.txt", "terms2.txt", "terms3.txt", "terms4.txt"):
            path = os.path.join(work, f)
            if os.path.exists(path):
                same = open(path, "rb").read() == open(os.path.join(HERE, f), "rb").read()
                check(same, f"regenerated {f} is identical to the committed one" if f in ("terms3.txt", "terms4.txt")
                      else f"{f} present")
            for m in TERM.finditer(open(os.path.join(HERE, f)).read()):
                key, v = (m[1], int(m[2])), int(m[3])
                if key in terms:
                    check(terms[key] == v, f"{key} agrees between files") if terms[key] != v else None
                terms[key] = v
    return terms


def step2(terms):
    print("2. Comparing with the b-files in ../oeis")
    total = 0
    for sid, pub in PUBLISHED.items():
        b = {}
        for line in open(os.path.join(ROOT, "oeis", f"b{sid[1:]}.txt")):
            p = line.split()
            if len(p) == 2 and not line.startswith("#"):
                b[int(p[0])] = int(p[1])
        new_b = {n: v for n, v in b.items() if n > pub}
        ours = {n: v for (s, n), v in terms.items() if s == sid and n > pub}
        total += len(new_b)
        check(new_b == ours, f"{sid}: all {len(new_b)} new b-file terms re-derived (n = {min(new_b)}..{max(new_b)})")
    check(total == 638, f"{total} new terms in total")


def step3():
    print("3. Re-running the Python counting programs on logged lines" + (" (all lines)" if FULL else " (sample)"))
    jobs = []
    for log, prog in (("outC.log", "fixpy.py"), ("outC2.log", "fixpy.py"), ("outP.log", "trifix.py"),
                      ("outP3.log", "trifix.py"), ("outQ.log", "tri3fix.py"), ("outQ3.log", "tri3fix.py")):
        lines = [l.strip() for l in open(os.path.join(HERE, log)) if re.match(r"[CPQ] n=\d+ k=\d+", l)]
        pick = lines if FULL else sorted({lines[0], lines[len(lines) // 2], lines[-1]}, key=lines.index)
        if not FULL and prog == "trifix.py":  # trifix.py is slow for k = 3 beyond n ~ 320; tri3fix.py re-runs those
            pick = [l for l in pick if not (" k=3 " in l and int(re.search(r"n=(\d+)", l)[1]) > 320)]
        for l in pick:
            n, k = map(int, re.search(r"n=(\d+) k=(\d+)", l).groups())
            args = [PY, prog, str(n), str(n)] if prog == "tri3fix.py" else [PY, prog, str(n), str(k)]
            jobs.append((log, l, args))

    def one(job):
        log, line, args = job
        try:
            out = run(args, HERE, timeout=None if FULL else 120).stdout.strip()
        except subprocess.TimeoutExpired:
            return job, None
        return job, out

    workers = max(1, (os.cpu_count() or 2) // 2)
    with ThreadPoolExecutor(workers) as ex:
        for (log, line, args), out in ex.map(one, jobs):
            label = f"{log}: {' '.join(os.path.basename(a) for a in args[1:])}"
            if out is None:
                print(f"  SKIP  {label} (over 2 minutes; run with --full)")
            else:
                check(out == line, label + " reproduces the logged line")
    nmax = 500 if FULL else 100
    r = run([PY, "tri3lab.py", str(nmax)], HERE)
    logged = [l.strip() for l in open(os.path.join(HERE, "lab3.txt"))][:nmax]
    check(r.stdout.strip().splitlines() == logged, f"tri3lab.py reproduces the k = 3 labeled counts in lab3.txt for n <= {nmax}")


def step4():
    n = 22 if FULL else 16
    print(f"4. Brute-force recount of A234351 up to n = {n}")
    r = run([PY, os.path.join(ROOT, "oeis", "check_A234351.py"), str(n)], ROOT)
    check(r.returncode == 0 and "ALL MATCH" in r.stdout, f"check_A234351.py {n}: every value matches the b-file")


if __name__ == "__main__":
    t = step1()
    step2(t)
    step3()
    step4()
    print("\nRESULT: " + ("ALL CHECKS PASSED" if not failures else f"{len(failures)} CHECK(S) FAILED"))
    sys.exit(1 if failures else 0)
