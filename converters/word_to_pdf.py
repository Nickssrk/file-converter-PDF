import os
import subprocess
import sys

class WordToPDFConverter:
    @staticmethod
    def convert_docx_to_pdf(input_path, output_path=None):
        """
        Convert DOCX to PDF using available methods
        """
        if output_path is None:
            output_path = os.path.splitext(input_path)[0] + ".pdf"
        
        # Try multiple methods
        methods = [
            WordToPDFConverter._convert_with_libreoffice,
            WordToPDFConverter._convert_with_word_com,
            WordToPDFConverter._convert_with_reportlab  # Basic text only
        ]
        
        for method in methods:
            success, result = method(input_path, output_path)
            if success:
                return success, result
        
        return False, "All conversion methods failed"
    
    @staticmethod
    def _convert_with_libreoffice(input_path, output_path):
        """Convert using LibreOffice (cross-platform)"""
        try:
            # Check if LibreOffice is installed
            cmd = ['soffice', '--version']
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                output_dir = os.path.dirname(output_path)
                cmd = [
                    'soffice', '--headless', '--convert-to', 'pdf',
                    '--outdir', output_dir, input_path
                ]
                subprocess.run(cmd, capture_output=True, check=True)
                
                # LibreOffice saves with same name but .pdf extension
                expected_output = os.path.join(
                    output_dir, 
                    os.path.splitext(os.path.basename(input_path))[0] + '.pdf'
                )
                
                if os.path.exists(expected_output) and output_path != expected_output:
                    os.rename(expected_output, output_path)
                
                return True, output_path
        except Exception as e:
            pass
        
        return False, "LibreOffice not available"
    
    @staticmethod
    def _convert_with_word_com(input_path, output_path):
        """Convert using Microsoft Word COM (Windows only)"""
        if sys.platform != 'win32':
            return False, "Windows only"
        
        try:
            import win32com.client
            
            word = win32com.client.Dispatch("Word.Application")
            word.visible = False
            
            # Convert to absolute paths
            input_path = os.path.abspath(input_path)
            output_path = os.path.abspath(output_path)
            
            doc = word.Documents.Open(input_path)
            doc.SaveAs(output_path, FileFormat=17)  # 17 = PDF format
            doc.Close()
            word.Quit()
            
            return True, output_path
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def _convert_with_reportlab(input_path, output_path):
        """Basic conversion using reportlab (text only)"""
        try:
            from docx import Document
            from reportlab.lib.pagesizes import letter
            from reportlab.pdfgen import canvas
            
            doc = Document(input_path)
            c = canvas.Canvas(output_path, pagesize=letter)
            width, height = letter
            
            y_position = height - 50
            for paragraph in doc.paragraphs:
                if y_position < 50:
                    c.showPage()
                    y_position = height - 50
                
                c.drawString(50, y_position, paragraph.text)
                y_position -= 20
            
            c.save()
            return True, output_path
        except Exception as e:
            return False, str(e)