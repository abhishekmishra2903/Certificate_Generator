from io import BytesIO
import os
from pathlib import Path
from typing import List

from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PyPDF2 import PdfReader, PdfWriter, PageObject

# --- CONFIG --- #
TEMPLATE_PATH = "Placeholder.pdf"        
NAMES_PATH = "names.txt"               
OUTPUT_DIR = "Certificates"            
FONT_PATH = "AlexBrush-Regular.ttf"   
FONT_NAME = "AlexBrush"               
FONT_SIZE = 65 
TEXT_COLOR = "#1d324f"                
X_COORD = 420                          
Y_COORD = 250                        
ALIGN = "center"                       
NAMES_LIST: List[str] = []             

def load_names_from_file(path: str) -> List[str]:
    with open(path, "r", encoding="utf-8") as f:
        names = [line.strip() for line in f if line.strip()]
    return names

def register_font_if_needed():
    if FONT_PATH:

        pdfmetrics.registerFont(TTFont(FONT_NAME, FONT_PATH))

def create_overlay_page(name: str, page_width: float, page_height: float) -> BytesIO:
    """
    Create a PDF in memory containing only the name text at the chosen location.
    Returns BytesIO of the created PDF.
    """
    packet = BytesIO()
    c = canvas.Canvas(packet, pagesize=(page_width, page_height))
    register_font_if_needed()
    c.setFillColor(HexColor(TEXT_COLOR))
    c.setFont(FONT_NAME, FONT_SIZE)


    if ALIGN == "center":
        text_x = X_COORD
        c.drawCentredString(text_x, Y_COORD, name)
    elif ALIGN == "right":
        text_x = X_COORD
        c.drawRightString(text_x, Y_COORD, name)
    else:  
        text_x = X_COORD
        c.drawString(text_x, Y_COORD, name)

    c.save()
    packet.seek(0)
    return packet

def merge_overlay_with_template(template_path: str, overlay_stream: BytesIO, out_path: str):

    tpl_reader = PdfReader(template_path)
    tpl_page = tpl_reader.pages[0]


    overlay_reader = PdfReader(overlay_stream)
    overlay_page = overlay_reader.pages[0]

    merged_page = PageObject.create_blank_page(width=tpl_page.mediabox.width, height=tpl_page.mediabox.height)

    merged_page.merge_page(tpl_page)

    merged_page.merge_page(overlay_page)

    writer = PdfWriter()
    writer.add_page(merged_page)


    with open(out_path, "wb") as f_out:
        writer.write(f_out)

def sanitize_filename(name: str) -> str:
\
    keep = "-_.() abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    return "".join(ch if ch in keep else "_" for ch in name).strip()

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    if NAMES_LIST:
        names = NAMES_LIST
    else:
        if not os.path.exists(NAMES_PATH):
            raise FileNotFoundError(f"Names file not found: {NAMES_PATH}")
        names = load_names_from_file(NAMES_PATH)

    if not names:
        print("No names found. Exiting.")
        return

    tpl = PdfReader(TEMPLATE_PATH)
    page = tpl.pages[0]
    page_width = float(page.mediabox.width)
    page_height = float(page.mediabox.height)
    print(f"Template size: {page_width} x {page_height} points")

    register_font_if_needed()

    for name in names:
        overlay = create_overlay_page(name, page_width, page_height)
        safe_name = sanitize_filename(name)
        out_file = Path(OUTPUT_DIR) / f"{safe_name}.pdf"
        merge_overlay_with_template(TEMPLATE_PATH, overlay, str(out_file))
        print(f"Saved: {out_file}")

if __name__ == "__main__":
    main()
