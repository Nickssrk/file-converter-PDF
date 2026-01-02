#!/bin/bash

# File Converter - Installation Script for Debian 13
# Save as: install_debian.sh
# Run: chmod +x install_debian.sh && ./install_debian.sh

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_header() {
    echo -e "${BLUE}"
    echo "╔══════════════════════════════════════════════════════╗"
    echo "║           File Converter - Debian 13 Setup           ║"
    echo "╚══════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

print_step() {
    echo -e "${YELLOW}[*] $1${NC}"
}

print_success() {
    echo -e "${GREEN}[✓] $1${NC}"
}

print_error() {
    echo -e "${RED}[✗] $1${NC}"
}

check_root() {
    if [ "$EUID" -eq 0 ]; then
        print_error "Don't run as root! Run as normal user."
        exit 1
    fi
}

check_system() {
    print_step "Checking system..."
    
    # Check if Debian
    if [ ! -f /etc/debian_version ]; then
        print_error "This script is for Debian systems only!"
        exit 1
    fi
    
    DEBIAN_VERSION=$(cat /etc/debian_version)
    print_success "Debian $DEBIAN_VERSION detected"
    
    # Check Python
    if command -v python3 &>/dev/null; then
        PYTHON_VERSION=$(python3 --version | awk '{print $2}')
        print_success "Python $PYTHON_VERSION found"
    else
        print_error "Python3 not found!"
        print_step "Installing Python3..."
        sudo apt update
        sudo apt install -y python3 python3-pip python3-venv
    fi
    
    # Check pip
    if ! command -v pip3 &>/dev/null; then
        print_step "Installing pip..."
        sudo apt install -y python3-pip
    fi
}

install_system_deps() {
    print_step "Installing system dependencies..."
    
    sudo apt update
    
    # Essential system packages
    SYSTEM_DEPS=(
        "poppler-utils"      # For pdf2image (pdfinfo, pdftoppm)
        "libpoppler-cpp-dev" # PDF processing
        "libgl1"             # For GUI applications
        "libxcb-xinerama0"   # X11 support
        "libxcb-cursor0"     # Cursor support
        "libxkbcommon-x11-0" # Keyboard support
        "libxcb-icccm4"      # ICCCM support
        "libxcb-keysyms1"    # Key symbols
        "libxcb-image0"      # Image support
        "libxcb-randr0"      # RandR extension
        "libxcb-render-util0"
        "libxcb-shape0"      # Shape extension
        "libxcb-sync1"       # Sync extension
        "libxcb-xfixes0"     # XFixes extension
        "libxcb-xkb1"        # XKB extension
        "libxcb-xv0"         # XVideo extension
        "libxcb-shm0"        # Shared memory
        "ffmpeg"             # For image processing
        "libjpeg-dev"        # JPEG support
        "libpng-dev"         # PNG support
        "libtiff-dev"        # TIFF support
        "zlib1g-dev"         # Compression
        "libfreetype6-dev"   # Font support
    )
    
    # Install each package
    for pkg in "${SYSTEM_DEPS[@]}"; do
        print_step "Installing $pkg..."
        sudo apt install -y "$pkg" 2>/dev/null || print_error "Failed to install $pkg"
    done
    
    # Install LibreOffice for Word conversion (optional but recommended)
    print_step "Checking for LibreOffice..."
    if ! command -v soffice &>/dev/null; then
        print_step "LibreOffice not found. Installing..."
        sudo apt install -y libreoffice libreoffice-writer
        
        # Install unoconv for command line conversion
        sudo apt install -y unoconv
        
        # Start LibreOffice listener
        print_step "Starting LibreOffice listener..."
        /usr/bin/soffice --headless --accept="socket,host=localhost,port=2002;urp;" --nofirststartwizard &
        sleep 3
    else
        print_success "LibreOffice already installed"
    fi
    
    print_success "System dependencies installed"
}

setup_virtualenv() {
    print_step "Setting up Python virtual environment..."
    
    # Create venv if not exists
    if [ ! -d "venv" ]; then
        python3 -m venv venv
        print_success "Virtual environment created"
    else
        print_success "Virtual environment already exists"
    fi
    
    # Activate venv
    source venv/bin/activate
    
    # Upgrade pip
    pip install --upgrade pip setuptools wheel
    
    print_success "Virtual environment activated"
}

install_python_deps() {
    print_step "Installing Python dependencies..."
    
    # Create requirements file for Linux
    cat > requirements_linux.txt << 'EOF'
# Core dependencies for Linux
Pillow==10.1.0
img2pdf==0.4.4
python-docx==1.1.0
PyPDF2==3.0.1
reportlab==4.0.4
pypdfium2==4.25.0
pdf2docx==0.5.8
unoconv==0.9.0

# GUI
tkinter  # Usually included

# Optional but recommended
pdf2image==1.16.3
python-apt==2.6.0
dbus-python==1.3.2

# Development
pip==24.0
setuptools==69.0.3
wheel==0.42.0
EOF
    
    # Install from requirements
    pip install -r requirements_linux.txt
    
    # Install PyInstaller if needed
    pip install pyinstaller==6.2.0
    
    print_success "Python dependencies installed"
}

configure_environment() {
    print_step "Configuring environment..."
    
    # Create .env file
    cat > .env << 'EOF'
# File Converter Environment Configuration
OS=linux
VERSION=1.0
CONVERSION_METHOD=libreoffice
PDF_TO_IMAGE_BACKEND=poppler
WORD_CONVERSION=true
EOF
    
    # Create run script
    cat > run_converter.sh << 'EOF'
#!/bin/bash
# Run script for File Converter

# Activate virtual environment
source venv/bin/activate

# Check if LibreOffice listener is running
if ! pgrep -f "soffice.*2002" > /dev/null; then
    echo "Starting LibreOffice listener..."
    /usr/bin/soffice --headless --accept="socket,host=localhost,port=2002;urp;" --nofirststartwizard &
    sleep 3
fi

# Run the converter
python converter.py
EOF
    
    chmod +x run_converter.sh
    
    # Create desktop entry
    if [ -d "$HOME/.local/share/applications" ]; then
        cat > "$HOME/.local/share/applications/file-converter.desktop" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=File Converter
Comment=Convert between images, PDF, and Word documents
Exec=$PWD/run_converter.sh
Icon=$PWD/icon.png
Terminal=false
Categories=Utility;Office;
StartupNotify=true
EOF
        print_success "Desktop entry created"
    fi
    
    print_success "Environment configured"
}

create_build_script() {
    print_step "Creating build script for Linux..."
    
    cat > build_linux.sh << 'EOF'
#!/bin/bash
# Build script for Linux

set -e

echo "Building File Converter for Linux..."

# Check if in virtual environment
if [ -z "$VIRTUAL_ENV" ]; then
    echo "Please activate virtual environment first:"
    echo "source venv/bin/activate"
    exit 1
fi

# Install build dependencies
pip install pyinstaller==6.2.0

# Clean previous builds
rm -rf build dist __pycache__

# Build with PyInstaller
pyinstaller \
    --onefile \
    --windowed \
    --name FileConverter \
    --add-data "converters:converters" \
    --hidden-import=PIL._imaging \
    --hidden-import=pkg_resources.py2_warn \
    --hidden-import=docx \
    --hidden-import=reportlab \
    --hidden-import=img2pdf \
    --hidden-import=pdf2image \
    --hidden-import=PyPDF2 \
    --hidden-import=pypdfium2 \
    --hidden-import=pdf2docx \
    converter.py

echo "Build complete! Executable is in dist/ folder"
EOF
    
    chmod +x build_linux.sh
    print_success "Build script created"
}

run_tests() {
    print_step "Running tests..."
    
    # Test Python installation
    python3 -c "
import sys
print('Python version:', sys.version)

try:
    from PIL import Image
    print('✓ PIL installed')
except ImportError as e:
    print('✗ PIL error:', e)

try:
    import img2pdf
    print('✓ img2pdf installed')
except ImportError as e:
    print('✗ img2pdf error:', e)

try:
    from docx import Document
    print('✓ python-docx installed')
except ImportError as e:
    print('✗ python-docx error:', e)

try:
    import PyPDF2
    print('✓ PyPDF2 installed')
except ImportError as e:
    print('✗ PyPDF2 error:', e)

print('\\nSystem check completed.')
"
    
    # Test LibreOffice
    if command -v soffice &>/dev/null; then
        print_success "LibreOffice: $(soffice --version | head -1)"
    fi
    
    # Test poppler
    if command -v pdftoppm &>/dev/null; then
        print_success "Poppler utils installed"
    fi
}

show_instructions() {
    echo -e "${GREEN}"
    echo "╔══════════════════════════════════════════════════════╗"
    echo "║                INSTALLATION COMPLETE                 ║"
    echo "╚══════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    
    echo ""
    echo "📁 Project Location: $(pwd)"
    echo ""
    echo "🚀 HOW TO RUN:"
    echo "   1. Activate virtual environment:"
    echo "      source venv/bin/activate"
    echo "   2. Run the application:"
    echo "      ./run_converter.sh"
    echo "      OR"
    echo "      python converter.py"
    echo ""
    echo "🔧 BUILD EXECUTABLE (Optional):"
    echo "      ./build_linux.sh"
    echo ""
    echo "📝 IMPORTANT NOTES:"
    echo "   • LibreOffice is installed for Word ↔ PDF conversion"
    echo "   • Poppler utils installed for PDF ↔ Image conversion"
    echo "   • Desktop entry created in applications menu"
    echo ""
    echo "🛠️  TROUBLESHOOTING:"
    echo "   If Word conversion doesn't work:"
    echo "     1. Check LibreOffice: soffice --version"
    echo "     2. Start listener: ./run_converter.sh"
    echo ""
    echo -e "${YELLOW}Press Enter to test the application...${NC}"
    read -r
}

test_application() {
    print_step "Testing application..."
    
    if [ -f "converter.py" ]; then
        # Quick test
        python3 -c "
import sys
sys.path.insert(0, '.')
try:
    from converters.image_to_pdf import ImageToPDFConverter
    print('✓ Converter modules imported successfully')
    
    # Test basic functionality
    import os
    if os.path.exists('requirements_linux.txt'):
        print('✓ Requirements file exists')
    else:
        print('✗ Requirements file missing')
        
except Exception as e:
    print('✗ Error:', e)
"
    else
        print_error "converter.py not found!"
    fi
}

main() {
    print_header
    check_root
    check_system
    install_system_deps
    setup_virtualenv
    install_python_deps
    configure_environment
    create_build_script
    run_tests
    test_application
    show_instructions
}

# Run main function
main