#!/bin/bash
# Minimal installation for Debian 13

sudo apt update
sudo apt install -y \
    python3 \
    python3-pip \
    python3-venv \
    poppler-utils \
    libreoffice \
    unoconv

python3 -m venv venv
source venv/bin/activate

pip install --upgrade pip
pip install Pillow img2pdf python-docx PyPDF2 reportlab pypdfium2 pdf2docx unoconv