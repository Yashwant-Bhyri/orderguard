"""Run every test_* function in the given test files. No dependencies.   python3 run_tests.py tests/test_*.py"""
import importlib.util, sys, traceback
bad = ok = 0
sys.path.insert(0, ".")
for path in sys.argv[1:] or ["tests/test_accountability.py"]:
    spec = importlib.util.spec_from_file_location("t_" + str(abs(hash(path))), path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    for n, f in list(vars(m).items()):
        if n.startswith("test_") and callable(f):
            try:
                f(); ok += 1
            except Exception:
                bad += 1; print("FAILED", path, n); traceback.print_exc(limit=-2)
print(f"{ok} passed, {bad} failed")
sys.exit(bool(bad))
