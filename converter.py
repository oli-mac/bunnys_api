import os
import subprocess
import tempfile
import shutil
from enum import Enum
from pathlib import Path
from pdf2image import convert_from_path
import img2pdf
from PIL import Image

class ConversionFormat(str, Enum):
    PDF = "pdf"
    DOCX = "docx"
    PPTX = "pptx"
    JPEG = "jpeg"
    PNG = "png"
    # Add others as needed

async def convert_file(input_path: str, target_format: str, output_temp_dir: str) -> str:
    """
    Convert the input file to the target format.
    Returns the path to the output file.
    """
    input_ext = Path(input_path).suffix.lower().lstrip(".")
    
    try:
        if target_format == "pdf":
            if input_ext in ["docx", "doc", "pptx", "ppt", "xlsx", "xls"]:
                return _convert_office_to_pdf(input_path, output_temp_dir)
            elif input_ext in ["jpeg", "jpg", "png"]:
                return _convert_image_to_pdf(input_path, output_temp_dir)
        
        elif target_format in ["jpeg", "png"]:
            if input_ext == "pdf":
                return _convert_pdf_to_image(input_path, output_temp_dir, target_format)
        
        elif target_format == "docx":
            if input_ext == "pdf":
                 # Attempt PDF to Docx using LibreOffice (experimental)
                 return _convert_pdf_to_office(input_path, output_temp_dir, "docx")

        # Fallback or error if not supported
        raise NotImplementedError(f"Conversion from {input_ext} to {target_format} is not supported.")

    except Exception as e:
        # Cleanup handled by caller
        raise e

def _convert_office_to_pdf(input_path: str, output_dir: str) -> str:
    # libreoffice --headless --convert-to pdf --outdir <dir> <file>
    cmd = [
        "libreoffice",
        "--headless",
        "--convert-to",
        "pdf",
        "--outdir",
        output_dir,
        input_path
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    # Find the output file
    input_name = Path(input_path).stem
    output_path = Path(output_dir) / f"{input_name}.pdf"
    
    if not output_path.exists():
        raise RuntimeError("LibreOffice conversion failed to produce an output file.")
    
    return str(output_path)

def _convert_image_to_pdf(input_path: str, output_dir: str) -> str:
    output_path = Path(output_dir) / "output.pdf"
    
    # If it's a PNG with alpha, we might need to handle transparency
    with Image.open(input_path) as img:
        if img.mode == "RGBA":
            img = img.convert("RGB")
            temp_jpg = Path(output_dir) / "temp.jpg"
            img.save(temp_jpg)
            with open(output_path, "wb") as f:
                f.write(img2pdf.convert(str(temp_jpg)))
        else:
            with open(output_path, "wb") as f:
                f.write(img2pdf.convert(input_path))
                
    return str(output_path)

def _convert_pdf_to_image(input_path: str, output_dir: str, fmt: str) -> str:
    # Converts PDF to images. If multiple pages, we might need to decide what to return.
    # For now, let's zip them if multiple, or just return the first page?
    # The prompt expects "a base64 string". Usually implies a single file.
    # Let's convert all pages and if > 1 return a ZIP, if 1 return the image.
    
    images = convert_from_path(input_path)
    
    if not images:
        raise RuntimeError("No images extracted from PDF.")
        
    if len(images) == 1:
        output_path = Path(output_dir) / f"output.{fmt}"
        images[0].save(output_path, fmt.upper())
        return str(output_path)
    else:
        # Save all images
        zip_path = Path(output_dir) / "output.zip"
        img_paths = []
        for i, img in enumerate(images):
            p = Path(output_dir) / f"page_{i+1}.{fmt}"
            img.save(p, fmt.upper())
            img_paths.append(p)
            
        # Create zip
        # We need to zip these files.
        # shutil.make_archive expects a base_name and root_dir
        # We want to zip JUST the images.
        # Simplest is to zip the whole temp dir content
        import zipfile
        with zipfile.ZipFile(zip_path, 'w') as zf:
            for p in img_paths:
                zf.write(p, p.name)
        
        return str(zip_path)

def _convert_pdf_to_office(input_path: str, output_dir: str, fmt: str) -> str:
    # libreoffice --headless --infilter="writer_pdf_import" --convert-to docx --outdir <dir> <file>
    # Note: This is not perfect OCR, but it converts text-based PDFs reasonably well.
    cmd = [
        "libreoffice",
        "--headless",
        "--infilter=writer_pdf_import",
        "--convert-to",
        fmt,  # e.g. docx
        "--outdir",
        output_dir,
        input_path
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    input_name = Path(input_path).stem
    output_path = Path(output_dir) / f"{input_name}.{fmt}"
    
    if not output_path.exists():
        raise RuntimeError(f"LibreOffice conversion to {fmt} failed.")
        
    return str(output_path)
