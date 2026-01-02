# build_exe.py - perbaiki path
import os
import PyInstaller.__main__

# Dapatkan path absolut
current_dir = os.path.dirname(os.path.abspath(__file__))
icon_path = os.path.join(current_dir, "icon.ico")

print(f"Looking for icon at: {icon_path}")
print(f"Icon exists: {os.path.exists(icon_path)}")

# Jika icon tidak ada, buat yang sederhana
if not os.path.exists(icon_path):
    print("Icon not found. Creating a simple one...")
    try:
        from PIL import Image, ImageDraw
        
        # Buat icon sederhana
        img = Image.new('RGB', (64, 64), (74, 144, 226))  # Warna biru
        draw = ImageDraw.Draw(img)
        
        # Gambar icon file
        draw.rectangle([10, 10, 54, 54], fill=(255, 255, 255), outline=(0, 0, 0))
        draw.text((22, 22), "FC", fill=(0, 0, 0))  # FC = File Converter
        
        # Simpan sebagai ICO dengan multiple sizes
        img.save(icon_path, format='ICO', sizes=[(64, 64), (32, 32), (16, 16)])
        print(f"Created icon at: {icon_path}")
        
    except ImportError:
        print("PIL not installed. Building without icon...")
        icon_path = None

# Siapkan argumen untuk PyInstaller
args = [
    'converter.py',
    '--onefile',
    '--windowed',
    '--name=FileConverter',
    '--add-data=converters;converters',
    '--clean'
]

# Tambahkan icon jika ada
if icon_path and os.path.exists(icon_path):
    args.append(f'--icon={icon_path}')
else:
    print("Building without custom icon...")

print(f"\nBuilding with {len(args)} arguments...")
PyInstaller.__main__.run(args)

print("\n✅ Build completed!")
print("Check the 'dist' folder for FileConverter.exe")