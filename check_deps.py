#!/usr/bin/env python3
"""
Dependency checker for File Converter on Linux
"""

import sys
import subprocess
import platform
import os

def check_system():
    print("=" * 60)
    print("File Converter - System Dependency Check")
    print("=" * 60)
    
    # Check OS
    system = platform.system()
    print(f"OS: {system}")
    
    if system != "Linux":
        print("⚠️  Warning: This is optimized for Linux")
    
    # Check distribution
    try:
        with open('/etc/os-release', 'r') as f:
            for line in f:
                if line.startswith('PRETTY_NAME'):
                    print(f"Distribution: {line.split('=')[1].strip().strip('\"')}")
                    break
    except:
        print("Distribution: Unknown")
    
    # Check Python
    python_version = platform.python_version()
    print(f"Python: {python_version}")
    
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required!")
        return False
    
    return True

def check_system_packages():
    print("\n" + "-" * 60)
    print("Checking System Packages")
    print("-" * 60)
    
    packages = {
        'poppler-utils': ['pdftoppm', 'pdfinfo'],
        'libreoffice': ['soffice'],
        'python3': ['python3'],
        'python3-pip': ['pip3'],
    }
    
    all_ok = True
    for pkg, commands in packages.items():
        found = False
        for cmd in commands:
            try:
                subprocess.run([cmd, '--version'], capture_output=True, check=True)
                found = True
                print(f"✅ {pkg}: {cmd} found")
                break
            except:
                continue
        
        if not found:
            print(f"❌ {pkg}: Not found")
            all_ok = False
    
    return all_ok

def check_python_packages():
    print("\n" + "-" * 60)
    print("Checking Python Packages")
    print("-" * 60)
    
    packages = [
        ('PIL', 'Pillow'),
        ('img2pdf', 'img2pdf'),
        ('docx', 'python-docx'),
        ('PyPDF2', 'PyPDF2'),
        ('reportlab', 'reportlab'),
        ('pypdfium2', 'pypdfium2'),
        ('pdf2docx', 'pdf2docx'),
        ('unoconv', 'unoconv'),
    ]
    
    all_ok = True
    for import_name, package_name in packages:
        try:
            __import__(import_name)
            print(f"✅ {package_name}")
        except ImportError:
            print(f"❌ {package_name}: Missing")
            all_ok = False
    
    return all_ok

def generate_install_commands():
    print("\n" + "-" * 60)
    print("Installation Commands")
    print("-" * 60)
    
    print("\n1. System packages (Debian/Ubuntu):")
    print("sudo apt update")
    print("sudo apt install -y \\")
    print("    python3 python3-pip python3-venv \\")
    print("    poppler-utils libreoffice unoconv")
    
    print("\n2. Python packages:")
    print("python3 -m venv venv")
    print("source venv/bin/activate")
    print("pip install --upgrade pip")
    print("pip install Pillow img2pdf python-docx PyPDF2 \\")
    print("            reportlab pypdfium2 pdf2docx unoconv")
    
    print("\n3. Run application:")
    print("source venv/bin/activate")
    print("python converter.py")

def main():
    print("\n🔍 Starting dependency check...\n")
    
    # Run checks
    system_ok = check_system()
    sys_pkg_ok = check_system_packages()
    py_pkg_ok = check_python_packages()
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    if system_ok and sys_pkg_ok and py_pkg_ok:
        print("✅ All dependencies are satisfied!")
        print("\nYou can run the application with:")
        print("  python converter.py")
    else:
        print("⚠️  Some dependencies are missing")
        generate_install_commands()
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()