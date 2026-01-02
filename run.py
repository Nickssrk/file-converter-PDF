#!/usr/bin/env python3
"""
File Converter - Run Script
Usage: python run.py
"""

import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def check_dependencies():
    """Check if required packages are installed"""
    required = [
        'Pillow',
        'img2pdf',
        'pdf2image',
        'python-docx',
        'pypdfium2',
        'PyPDF2',
        'reportlab'
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package.lower().replace('-', '_'))
        except ImportError:
            missing.append(package)
    
    return missing

def install_dependencies():
    """Install missing dependencies"""
    missing = check_dependencies()
    
    if missing:
        print("Installing missing dependencies...")
        import subprocess
        
        for package in missing:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        
        print("All dependencies installed successfully!")
    else:
        print("All dependencies are already installed.")

def main():
    print("=" * 50)
    print("FILE CONVERTER APPLICATION")
    print("=" * 50)
    print("\nThis application converts between:")
    print("  • JPG/PNG ↔ PDF")
    print("  • Word (DOC/DOCX) ↔ PDF")
    print("\nOptions:")
    print("  1. Check dependencies")
    print("  2. Install dependencies")
    print("  3. Run GUI application")
    print("  4. Exit")
    
    while True:
        try:
            choice = input("\nSelect option (1-4): ").strip()
            
            if choice == '1':
                missing = check_dependencies()
                if missing:
                    print(f"Missing: {', '.join(missing)}")
                else:
                    print("All dependencies are installed!")
            
            elif choice == '2':
                install_dependencies()
            
            elif choice == '3':
                print("Starting GUI application...")
                from converter import main as gui_main
                gui_main()
                break
            
            elif choice == '4':
                print("Goodbye!")
                break
            
            else:
                print("Invalid choice. Please try again.")
        
        except KeyboardInterrupt:
            print("\n\nExiting...")
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()