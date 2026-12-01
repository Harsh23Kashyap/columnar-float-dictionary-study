"""Launch the sealed run once and keep a gzip receipt of it."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity

name = sys.argv[1] if len(sys.argv) > 1 else "sealed-1"
run_dir = os.path.join(PKG, "results", "runs", name)
rc = integrity.run_with_receipt([sys.executable, os.path.join(PKG, "scripts", "run_sealed.py"), run_dir],
                                os.path.join(PKG, "results", "runs", f"{name}.receipt.json.gz"), cwd=PKG, timeout=1800)
print(rc["returncode"], rc["seconds"])
