import os
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from tkinter.font import Font
from converters.image_to_pdf import ImageToPDFConverter
from converters.pdf_to_image import PDFToImageConverter
from converters.word_to_pdf import WordToPDFConverter
from converters.pdf_to_word import PDFToWordConverter

class FileConverterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("File Converter - JPG/Word/PDF")
        self.root.geometry("800x600")
        self.root.minsize(700, 500)
        
        # Configure style
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Variables
        self.input_files = []
        self.output_dir = os.path.expanduser("~/Desktop")
        
        self.setup_ui()
    
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(5, weight=1)
        
        # Title
        title_font = Font(family="Helvetica", size=16, weight="bold")
        title_label = ttk.Label(main_frame, text="📁 File Converter", font=title_font)
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Conversion Type
        ttk.Label(main_frame, text="Conversion Type:").grid(row=1, column=0, sticky=tk.W, pady=5)
        
        self.conversion_type = tk.StringVar(value="jpg_to_pdf")
        conversion_frame = ttk.Frame(main_frame)
        conversion_frame.grid(row=1, column=1, sticky=tk.W, pady=5)
        
        conversions = [
            ("JPG/PNG → PDF", "jpg_to_pdf"),
            ("PDF → JPG/PNG", "pdf_to_jpg"),
            ("Word → PDF", "word_to_pdf"),
            ("PDF → Word", "pdf_to_word")
        ]
        
        for i, (text, value) in enumerate(conversions):
            rb = ttk.Radiobutton(conversion_frame, text=text, variable=self.conversion_type, 
                                value=value, command=self.on_conversion_change)
            rb.grid(row=0, column=i, padx=10)
        
        # Input Files
        ttk.Label(main_frame, text="Input Files:").grid(row=2, column=0, sticky=tk.W, pady=5)
        
        input_frame = ttk.Frame(main_frame)
        input_frame.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)
        input_frame.columnconfigure(0, weight=1)
        
        self.input_listbox = tk.Listbox(input_frame, height=4, selectmode=tk.EXTENDED)
        self.input_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        btn_frame = ttk.Frame(input_frame)
        btn_frame.grid(row=0, column=1, sticky=tk.E)
        
        ttk.Button(btn_frame, text="Add Files", command=self.add_files).grid(row=0, column=0, pady=2)
        ttk.Button(btn_frame, text="Clear All", command=self.clear_files).grid(row=1, column=0, pady=2)
        
        # Output Directory
        ttk.Label(main_frame, text="Output Folder:").grid(row=3, column=0, sticky=tk.W, pady=5)
        
        output_frame = ttk.Frame(main_frame)
        output_frame.grid(row=3, column=1, sticky=(tk.W, tk.E), pady=5)
        output_frame.columnconfigure(0, weight=1)
        
        self.output_var = tk.StringVar(value=self.output_dir)
        ttk.Entry(output_frame, textvariable=self.output_var, state='readonly').grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        ttk.Button(output_frame, text="Browse", command=self.browse_output).grid(row=0, column=1)
        
        # Options Frame
        self.options_frame = ttk.LabelFrame(main_frame, text="Options", padding="10")
        self.options_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        self.options_frame.columnconfigure(1, weight=1)
        
        self.setup_options()
        
        # Progress/Log
        ttk.Label(main_frame, text="Progress:").grid(row=5, column=0, sticky=tk.NW, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(main_frame, height=10, width=70)
        self.log_text.grid(row=5, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # Convert Button
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=6, column=0, columnspan=3, pady=20)
        
        self.convert_btn = ttk.Button(btn_frame, text="🚀 Convert Files", command=self.convert_files,
                                     style="Accent.TButton")
        self.convert_btn.pack()
        
        # Configure styles
        self.style.configure("Accent.TButton", font=('Helvetica', 10, 'bold'))
        
        # Initial update
        self.on_conversion_change()
    
    def setup_options(self):
        # Clear previous options
        for widget in self.options_frame.winfo_children():
            widget.destroy()
        
        conv_type = self.conversion_type.get()
        
        if conv_type == "jpg_to_pdf":
            ttk.Label(self.options_frame, text="Output PDF Name:").grid(row=0, column=0, sticky=tk.W, pady=5)
            self.output_name = ttk.Entry(self.options_frame, width=30)
            self.output_name.insert(0, "output.pdf")
            self.output_name.grid(row=0, column=1, sticky=tk.W, pady=5)
            
            self.single_pdf = tk.BooleanVar(value=True)
            ttk.Checkbutton(self.options_frame, text="Combine all images into single PDF",
                           variable=self.single_pdf).grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        elif conv_type == "pdf_to_jpg":
            ttk.Label(self.options_frame, text="DPI (Quality):").grid(row=0, column=0, sticky=tk.W, pady=5)
            self.dpi_var = tk.StringVar(value="200")
            ttk.Combobox(self.options_frame, textvariable=self.dpi_var, 
                        values=["100", "150", "200", "300", "600"], width=10).grid(row=0, column=1, sticky=tk.W, pady=5)
            
            ttk.Label(self.options_frame, text="Format:").grid(row=1, column=0, sticky=tk.W, pady=5)
            self.format_var = tk.StringVar(value="JPEG")
            ttk.Combobox(self.options_frame, textvariable=self.format_var,
                        values=["JPEG", "PNG", "BMP"], width=10).grid(row=1, column=1, sticky=tk.W, pady=5)
        
        elif conv_type in ["word_to_pdf", "pdf_to_word"]:
            ttk.Label(self.options_frame, text="Output File Name:").grid(row=0, column=0, sticky=tk.W, pady=5)
            default_name = "output.pdf" if conv_type == "word_to_pdf" else "output.docx"
            self.doc_output_name = ttk.Entry(self.options_frame, width=30)
            self.doc_output_name.insert(0, default_name)
            self.doc_output_name.grid(row=0, column=1, sticky=tk.W, pady=5)
    
    def on_conversion_change(self):
        self.setup_options()
        self.clear_files()
    
    def add_files(self):
        conv_type = self.conversion_type.get()
        
        filetypes = []
        if conv_type == "jpg_to_pdf":
            filetypes = [("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff *.gif")]
        elif conv_type == "pdf_to_jpg":
            filetypes = [("PDF files", "*.pdf")]
        elif conv_type == "word_to_pdf":
            filetypes = [("Word files", "*.docx *.doc")]
        elif conv_type == "pdf_to_word":
            filetypes = [("PDF files", "*.pdf")]
        
        files = filedialog.askopenfilenames(filetypes=filetypes)
        
        for file in files:
            if file not in self.input_files:
                self.input_files.append(file)
                self.input_listbox.insert(tk.END, os.path.basename(file))
    
    def clear_files(self):
        self.input_files.clear()
        self.input_listbox.delete(0, tk.END)
    
    def browse_output(self):
        folder = filedialog.askdirectory(initialdir=self.output_dir)
        if folder:
            self.output_dir = folder
            self.output_var.set(folder)
    
    def log(self, message):
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update()
    
    def convert_files(self):
        if not self.input_files:
            messagebox.showwarning("No Files", "Please select input files first!")
            return
        
        conv_type = self.conversion_type.get()
        output_dir = self.output_dir
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        self.log("=" * 50)
        self.log(f"Starting conversion: {conv_type}")
        self.log(f"Input files: {len(self.input_files)}")
        self.log(f"Output directory: {output_dir}")
        
        try:
            if conv_type == "jpg_to_pdf":
                self.convert_images_to_pdf(output_dir)
            elif conv_type == "pdf_to_jpg":
                self.convert_pdf_to_images(output_dir)
            elif conv_type == "word_to_pdf":
                self.convert_word_to_pdf(output_dir)
            elif conv_type == "pdf_to_word":
                self.convert_pdf_to_word(output_dir)
            
            self.log("✅ Conversion completed successfully!")
            messagebox.showinfo("Success", "Conversion completed successfully!")
            
        except Exception as e:
            self.log(f"❌ Error: {str(e)}")
            messagebox.showerror("Error", f"Conversion failed:\n{str(e)}")
    
    def convert_images_to_pdf(self, output_dir):
        single_pdf = self.single_pdf.get()
        output_name = self.output_name.get()
        
        if not output_name.endswith('.pdf'):
            output_name += '.pdf'
        
        output_path = os.path.join(output_dir, output_name)
        
        if single_pdf and len(self.input_files) > 1:
            self.log(f"Combining {len(self.input_files)} images into single PDF...")
            success, result = ImageToPDFConverter.convert_multiple_images(self.input_files, output_path)
        else:
            for i, img_path in enumerate(self.input_files):
                self.log(f"Converting {os.path.basename(img_path)}...")
                
                if len(self.input_files) == 1:
                    out_path = output_path
                else:
                    base_name = os.path.splitext(os.path.basename(img_path))[0]
                    out_path = os.path.join(output_dir, f"{base_name}.pdf")
                
                success, result = ImageToPDFConverter.convert_single_image(img_path, out_path)
                
                if success:
                    self.log(f"  → Saved as {os.path.basename(result)}")
                else:
                    self.log(f"  ❌ Failed: {result}")
    
    def convert_pdf_to_images(self, output_dir):
        dpi = int(self.dpi_var.get())
        fmt = self.format_var.get()
        
        for pdf_path in self.input_files:
            self.log(f"Converting {os.path.basename(pdf_path)} to {fmt}...")
            
            # Create subdirectory for each PDF
            pdf_name = os.path.splitext(os.path.basename(pdf_path))[0]
            pdf_output_dir = os.path.join(output_dir, pdf_name)
            
            success, result = PDFToImageConverter.convert_pdf_to_images(
                pdf_path, pdf_output_dir, dpi, fmt
            )
            
            if success:
                self.log(f"  → Created {len(result)} image(s) in {pdf_name}/")
            else:
                self.log(f"  ❌ Failed: {result}")
    
    def convert_word_to_pdf(self, output_dir):
        output_name = self.doc_output_name.get()
        if not output_name.endswith('.pdf'):
            output_name += '.pdf'
        
        for doc_path in self.input_files:
            self.log(f"Converting {os.path.basename(doc_path)} to PDF...")
            
            if len(self.input_files) == 1:
                out_path = os.path.join(output_dir, output_name)
            else:
                base_name = os.path.splitext(os.path.basename(doc_path))[0]
                out_path = os.path.join(output_dir, f"{base_name}.pdf")
            
            success, result = WordToPDFConverter.convert_docx_to_pdf(doc_path, out_path)
            
            if success:
                self.log(f"  → Saved as {os.path.basename(result)}")
            else:
                self.log(f"  ❌ Failed: {result}")
    
    def convert_pdf_to_word(self, output_dir):
        output_name = self.doc_output_name.get()
        if not output_name.endswith('.docx'):
            output_name += '.docx'
        
        for pdf_path in self.input_files:
            self.log(f"Converting {os.path.basename(pdf_path)} to Word...")
            
            if len(self.input_files) == 1:
                out_path = os.path.join(output_dir, output_name)
            else:
                base_name = os.path.splitext(os.path.basename(pdf_path))[0]
                out_path = os.path.join(output_dir, f"{base_name}.docx")
            
            success, result = PDFToWordConverter.convert_pdf_to_word(pdf_path, out_path)
            
            if success:
                self.log(f"  → Saved as {os.path.basename(result)}")
            else:
                self.log(f"  ❌ Failed: {result}")

def main():
    root = tk.Tk()
    app = FileConverterGUI(root)
    
    # Center window
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    root.mainloop()

if __name__ == "__main__":
    main()