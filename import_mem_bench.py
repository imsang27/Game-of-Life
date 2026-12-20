# import_mem_bench.py
import os
import sys
import time
import gc
import subprocess
import textwrap

def run_case(code: str) -> str:
    """Run a fresh python process and return its stdout."""
    env = os.environ.copy()
    # Python이 시작 시 불필요한 import를 덜 하게(가능하면) 만드는 옵션
    env["PYTHONHASHSEED"] = "0"
    p = subprocess.run(
        [sys.executable, "-I", "-c", code],  # -I: isolated (site/user 설정 영향 최소화)
        capture_output=True,
        text=True,
        env=env,
    )
    if p.returncode != 0:
        raise RuntimeError(p.stderr.strip())
    return p.stdout.strip()

def main():
    cases = {
        "baseline (no heavy import)": r"""
import os, time, gc
import psutil
p = psutil.Process(os.getpid())
gc.collect()
time.sleep(0.1)
print(p.memory_info().rss)
""",
        "import numpy": r"""
import os, time, gc
import psutil
p = psutil.Process(os.getpid())
gc.collect()
time.sleep(0.1)
before = p.memory_info().rss
import numpy
gc.collect()
time.sleep(0.1)
after = p.memory_info().rss
print(before, after, after - before)
""",
        "from numpy import array": r"""
import os, time, gc
import psutil
p = psutil.Process(os.getpid())
gc.collect()
time.sleep(0.1)
before = p.memory_info().rss
from numpy import array
gc.collect()
time.sleep(0.1)
after = p.memory_info().rss
print(before, after, after - before)
""",
        "lazy import inside function (numpy)": r"""
import os, time, gc
import psutil
p = psutil.Process(os.getpid())
gc.collect()
time.sleep(0.1)
before = p.memory_info().rss

def f():
    import numpy
    return numpy.__version__

mid = p.memory_info().rss
_ = f()
gc.collect()
time.sleep(0.1)
after = p.memory_info().rss
print(before, mid, after, (after - before), (after - mid))
""",
    }

    print("== Setup ==")
    # psutil 없으면 설치 안내
    try:
        import psutil  # noqa
    except Exception:
        print("psutil이 필요합니다. 설치:  pip install psutil")
        return

    # 여러 번 반복 측정(잡음 감소)
    repeats = 5
    for name, code in cases.items():
        print(f"\n== {name} ==")
        for i in range(repeats):
            out = run_case(textwrap.dedent(code).strip())
            print(f"run {i+1}: {out}")

if __name__ == "__main__":
    main()
