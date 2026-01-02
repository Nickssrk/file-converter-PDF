import os
from pdf2image import convert_from_path
from PyPDF2 import PdfReader
import pypdfium2 as pdfium

class PDFToImageConverter:
    @staticmethod
    def convert_pdf_to_images(pdf_path, output_dir=None, dpi=200, format='JPEG'):
        """
        Convert PDF pages to images
        """
        try:
            if output_dir is None:
                output_dir = os.path.splitext(pdf_path)[0] + "_pages"
            
            os.makedirs(output_dir, exist_ok=True)
            
            # Method 1: Using pdf2image (requires poppler on Linux/Mac)
            images = convert_from_path(pdf_path, dpi=dpi)
            
            saved_files = []
            for i, image in enumerate(images):
                output_path = os.path.join(output_dir, f"page_{i+1:03d}.{format.lower()}")
                image.save(output_path, format)
                saved_files.append(output_path)
            
            return True, saved_files
        except Exception as e:
            try:
                # Fallback method using pypdfium2
                return PDFToImageConverter._convert_with_pypdfium(pdf_path, output_dir, dpi, format)
            except Exception as e2:
                return False, f"{str(e)}; Fallback also failed: {str(e2)}"
    
    @staticmethod
    def _convert_with_pypdfium(pdf_path, output_dir, dpi=200, format='JPEG'):
        """Alternative method using pypdfium2"""
        import pypdfium2 as pdfium
        from PIL import Image
        
        pdf = pdfium.PdfDocument(pdf_path)
        saved_files = []
        
        for i in range(len(pdf)):
            page = pdf.get_page(i)
            bitmap = page.render(scale=dpi/72)
            image = bitmap.to_pil()
            
            output_path = os.path.join(output_dir, f"page_{i+1:03d}.{format.lower()}")
            image.save(output_path, format)
            saved_files.append(output_path)
        
        return True, saved_files
    
    @staticmethod
    def get_pdf_info(pdf_path):
        """Get PDF information"""
        try:
            reader = PdfReader(pdf_path)
            return {
                'pages': len(reader.pages),
                'encrypted': reader.is_encrypted,
                'metadata': reader.metadata
            }
        except:
            return None