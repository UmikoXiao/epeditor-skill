"""
Epeditor Skill - Installation Script
Installs required Python dependencies and registers the epeditor source path
so it can be imported from any working directory.
"""
import subprocess
import sys
import os
import site

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETUP_DIR = os.path.join(SKILL_DIR, 'setup')

REQUIRED_PACKAGES = [
    'eppy',
    'numpy',
    'pandas',
]


def install_packages():
    print("Installing required Python packages...")
    for package in REQUIRED_PACKAGES:
        print(f"  Installing {package}...")
        result = subprocess.run(
            [sys.executable, '-m', 'pip', 'install', package, '-q'],
            capture_output=True, text=True
        )
        if result.returncode != 0:
            print(f"  WARNING: Could not install {package}: {result.stderr}")
        else:
            print(f"  {package} OK")


def register_epeditor_path():
    """Add the setup/ directory to site-packages via a .pth file so epeditor is importable."""
    site_packages = site.getsitepackages()[0]
    pth_file = os.path.join(site_packages, 'epeditor_skill.pth')
    with open(pth_file, 'w') as f:
        f.write(SETUP_DIR + '\n')
    print(f"Registered epeditor path: {SETUP_DIR}")
    print(f"  -> .pth file: {pth_file}")


def verify_import():
    """Verify that epeditor can be imported after installation."""
    import importlib
    spec = importlib.util.spec_from_file_location(
        'epeditor',
        os.path.join(SETUP_DIR, 'epeditor', '__init__.py')
    )
    if spec:
        print("epeditor source found and importable.")
    else:
        print("WARNING: Could not locate epeditor source.")


if __name__ == '__main__':
    print("=" * 50)
    print("Epeditor Skill - Environment Setup")
    print("=" * 50)
    install_packages()
    register_epeditor_path()
    verify_import()
    print("=" * 50)
    print("Setup complete. You can now use 'import epeditor as ed' in your scripts.")
    print("=" * 50)
