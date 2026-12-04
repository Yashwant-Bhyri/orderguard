"""Block until a file exists (another lane's output), then exit 0. python wait_for.py <path> [timeout_min]"""
import sys, time, os
p, lim = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 120
t = time.time()
while not os.path.exists(p):
    if time.time() - t > lim * 60:
        sys.exit(f"timeout waiting for {p}")
    time.sleep(20)
