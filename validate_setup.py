"""
Setup validation script.
Checks that all dependencies are installed and paths are configured correctly.
"""
import sys
from pathlib import Path


def check_python_version():
    """Check Python version."""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"  ✓ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"  ✗ Python {version.major}.{version.minor}.{version.micro} (requires 3.8+)")
        return False


def check_packages():
    """Check required packages."""
    print("\nChecking required packages...")
    required = {
        'pandas': 'pandas',
        'numpy': 'numpy',
        'pyfixest': 'pyfixest',
        'statsmodels': 'statsmodels',
        'wildboottest': 'wildboottest',
        'matplotlib': 'matplotlib'
    }
    
    all_installed = True
    for package_name, import_name in required.items():
        try:
            __import__(import_name)
            print(f"  ✓ {package_name}")
        except ImportError:
            print(f"  ✗ {package_name} (not installed)")
            all_installed = False
    
    return all_installed


def check_config():
    """Check config.py exists and paths are set."""
    print("\nChecking configuration...")
    
    try:
        import config
        print("  ✓ config.py found")
        
        # Check if paths exist
        paths_to_check = {
            'BASE_DATA_PATH': config.BASE_DATA_PATH,
            'OUTPUT_PATH': config.OUTPUT_PATH,
            'PLOT_PATH': config.PLOT_PATH
        }
        
        paths_exist = True
        for name, path in paths_to_check.items():
            if path.exists():
                print(f"  ✓ {name}: {path}")
            else:
                print(f"  ⚠ {name}: {path} (does not exist yet - will be created)")
        
        # Check if data files exist
        print("\nChecking data files...")
        data_files = {
            'PANEL_DATA_FILE': config.PANEL_DATA_FILE,
        }
        
        files_exist = True
        for name, filepath in data_files.items():
            if filepath.exists():
                print(f"  ✓ {name}: {filepath}")
            else:
                print(f"  ✗ {name}: {filepath} (NOT FOUND)")
                files_exist = False
        
        return files_exist
        
    except ImportError:
        print("  ✗ config.py not found")
        return False
    except Exception as e:
        print(f"  ✗ Error loading config: {e}")
        return False


def check_modules():
    """Check custom modules can be imported."""
    print("\nChecking custom modules...")
    modules = ['utils', 'bootstrap', 'models']
    
    all_imported = True
    for module in modules:
        try:
            __import__(module)
            print(f"  ✓ {module}.py")
        except ImportError as e:
            print(f"  ✗ {module}.py ({e})")
            all_imported = False
    
    return all_imported


def main():
    """Run all validation checks."""
    print("="*70)
    print("SETUP VALIDATION")
    print("="*70)
    
    checks = {
        'Python version': check_python_version(),
        'Required packages': check_packages(),
        'Custom modules': check_modules(),
        'Configuration': check_config()
    }
    
    print("\n" + "="*70)
    print("VALIDATION SUMMARY")
    print("="*70)
    
    for check_name, passed in checks.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{check_name:.<50} {status}")
    
    all_passed = all(checks.values())
    
    print("="*70)
    if all_passed:
        print("✓ All checks passed! You're ready to run the analysis.")
        print("\nNext steps:")
        print("  1. Review config.py to ensure paths are correct")
        print("  2. Run: python run_base_model.py")
    else:
        print("✗ Some checks failed. Please address the issues above.")
        print("\nCommon fixes:")
        print("  - Install packages: pip install -r requirements.txt")
        print("  - Update paths in config.py")
        print("  - Ensure data files are in the correct location")
    print("="*70)
    
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
