import os
from PIL import Image
import img2pdf

class ImageToPDFConverter:
    @staticmethod
    def convert_single_image(image_path, output_path=None):
        """
        Convert single image to PDF
        """
        if output_path is None:
            output_path = os.path.splitext(image_path)[0] + ".pdf"
        
        try:
            # Method 1: Using img2pdf (preserves quality)
            if image_path.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.tiff')):
                with open(output_path, "wb") as f:
                    f.write(img2pdf.convert([image_path]))
            else:
                # Method 2: Using PIL for other formats
                image = Image.open(image_path)
                if image.mode in ('RGBA', 'LA'):
                    # Convert RGBA to RGB for PDF compatibility
                    background = Image.new('RGB', image.size, (255, 255, 255))
                    background.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
                    image = background
                
                image.save(output_path, "PDF", resolution=100.0)
            
            return True, output_path
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def convert_multiple_images(image_paths, output_path="output.pdf"):
        """
        Convert multiple images to single PDF
        """
        try:
            images = []
            for img_path in image_paths:
                img = Image.open(img_path)
                if img.mode == 'RGBA':
                    rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                    rgb_img.paste(img, mask=img.split()[-1])
                    images.append(rgb_img)
                else:
                    images.append(img.convert('RGB'))
            
            if images:
                images[0].save(
                    output_path,
                    "PDF",
                    save_all=True,
                    append_images=images[1:],
                    resolution=100.0
                )
            
            return True, output_path
        except Exception as e:
            return False, str(e)