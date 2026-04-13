#!/usr/bin/env python3
"""
Test script to verify all dependencies are installed
"""

print("Testing Black Hole Visualization Setup...")
print("=" * 50)

required_packages = {
    'numpy': None,
    'matplotlib': None,
    'scipy': '(optional, for bloom effects)'
}

all_good = True

for package, note in required_packages.items():
    try:
        if package == 'numpy':
            import numpy
            version = numpy.__version__
        elif package == 'matplotlib':
            import matplotlib
            version = matplotlib.__version__
        elif package == 'scipy':
            import scipy
            version = scipy.__version__

        note_str = f" {note}" if note else ""
        print(f"✓ {package} {version}{note_str}")
    except ImportError:
        note_str = f" {note}" if note else " - REQUIRED"
        print(f"✗ {package} - NOT FOUND{note_str}")
        if note != '(optional, for bloom effects)':
            all_good = False

print("=" * 50)

if all_good:
    print("✓ All required packages installed!")
    print("\nYou can now run:")
    print("  python blackhole_fast.py    (fast, ~10 seconds)")
    print("  python blackhole.py         (detailed, ~1-2 minutes)")
else:
    print("✗ Missing required packages!")
    print("\nPlease run: pip install -r requirements.txt")

print()
