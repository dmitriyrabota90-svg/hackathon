from pathlib import Path
import sys


def add_local_packages() -> None:
    vendor_dir = Path(__file__).resolve().parents[1] / ".python_packages"
    if vendor_dir.exists():
        vendor_path = str(vendor_dir)
        if vendor_path not in sys.path:
            sys.path.insert(0, vendor_path)
