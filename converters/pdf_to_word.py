import os
import sys

class PDFToWordConverter:
    @staticmethod
    def convert_pdf_to_word(pdf_path, output_path=None):
        """
        Convert PDF to Word document
        """
        if output_path is None:
            output_path = os.path.splitext(pdf_path)[0] + ".docx"
        
        # Try multiple methods
        methods = [
            PDFToWordConverter._convert_with_pdf2docx,
            PDFToWordConverter._convert_with_pypdf2
        ]
        
        for method in methods:
            success, result = method(pdf_path, output_path)
            if success:
                return success, result
        
        return False, "All conversion methods failed"
    
    @staticmethod
    def _convert_with_pdf2docx(pdf_path, output_path):
        """Convert using pdf2docx (preserves formatting)"""
        try:
            from pdf2docx import Converter
            
            cv = Converter(pdf_path)
            cv.convert(output_path, start=0, end=None)
            cv.close()
            
            return True, output_path
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def _convert_with_pypdf2(pdf_path, output_path):
        """Basic text extraction using PyPDF2"""
        try:
            from docx import Document
            from PyPDF2 import PdfReader
            
            reader = PdfReader(pdf_path)
            doc = Document()
            
            for page in reader.pages:
                text = page.extract_text()
                if text.strip():
                    doc.add_paragraph(text)
                    doc.add_paragraph()  # Add empty paragraph between pages
            
            doc.save(output_path)
            return True, output_path
        except Exception as e:
            return False, str(e)