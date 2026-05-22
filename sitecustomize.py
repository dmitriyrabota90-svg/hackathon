from pathlib import Path
import sys

vendor_dir = Path(__file__).resolve().parent / ".python_packages"
if vendor_dir.exists():
    sys.path.insert(0, str(vendor_dir))
