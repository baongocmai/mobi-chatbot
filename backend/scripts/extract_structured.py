from pathlib import Path
import sys

# Thiết lập đường dẫn động
PROJECT_ROOT = Path(__file__).parent.parent.parent
LOG_FILE = PROJECT_ROOT / "log.txt"
import traceback
import time
from xml.etree.ElementTree import Element, SubElement, ElementTree

def debug_log(msg):
    with open(str(PROJECT_ROOT / "log.txt"), "a", encoding="utf-8") as f:
        f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")

debug_log("=== Script Started ===")

def extract_docx_to_xml(file_path):
    from docx import Document
    doc = Document(file_path)
    root = Element("Document")
    para_id = 1
    table_id = 1

    for para in doc.paragraphs:
        if para.text.strip():
            p = SubElement(root, "Paragraph", id=str(para_id))
            p.text = para.text.strip()
            para_id += 1

    for table in doc.tables:
        t = SubElement(root, "Table", id=str(table_id))
        for row in table.rows:
            r = SubElement(t, "Row")
            for cell in row.cells:
                c = SubElement(r, "Cell")
                c.text = cell.text.strip()
        table_id += 1

    return root

def extract_pdf_to_xml(file_path):
    import pdfplumber
    root = Element("Document")
    para_id = 1
    table_id = 1

    with pdfplumber.open(file_path) as pdf:
        for i, page in enumerate(pdf.pages):
            page_text = page.extract_text()
            if page_text:
                p = SubElement(root, "Paragraph", id=str(para_id), page=str(i + 1))
                p.text = page_text.strip()
                para_id += 1

            tables = page.extract_tables()
            for table in tables:
                t = SubElement(root, "Table", id=str(table_id), page=str(i + 1))
                for row in table:
                    r = SubElement(t, "Row")
                    for cell in row:
                        c = SubElement(r, "Cell")
                        c.text = str(cell).strip() if cell else ""
                table_id += 1

    return root

import re

def extract_txt_to_xml(file_path):
    root = Element("Document")
    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    blocks = []
    current_block = []

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        if re.match(r"CLOUD\s*\d+", stripped, re.IGNORECASE):
            if current_block:
                blocks.append("\n".join(current_block))
                current_block = []
        current_block.append(stripped)

    if current_block:
        blocks.append("\n".join(current_block))

    for i, block in enumerate(blocks, 1):
        p = SubElement(root, "Paragraph", id=str(i))
        p.text = block

    return root

def extract_csv_to_xml(file_path):
    import csv
    root = Element("Document")
    t = SubElement(root, "Table", id="1")
    with open(file_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            r = SubElement(t, "Row")
            for cell in row:
                c = SubElement(r, "Cell")
                c.text = cell.strip()
    return root

def extract_html_to_xml(file_path):
    from bs4 import BeautifulSoup
    root = Element("Document")
    with open(file_path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f, "html.parser")
        paragraphs = soup.get_text(separator="\n").split("\n\n")
        for i, para in enumerate(paragraphs, 1):
            if para.strip():
                p = SubElement(root, "Paragraph", id=str(i))
                p.text = para.strip()
    return root

def extract_file_to_xml(file_path):
    ext = file_path.suffix.lower()
    if ext == ".pdf":
        return extract_pdf_to_xml(file_path)
    elif ext == ".docx":
        return extract_docx_to_xml(file_path)
    elif ext in [".txt", ".md"]:
        return extract_txt_to_xml(file_path)
    elif ext == ".html":
        return extract_html_to_xml(file_path)
    elif ext == ".csv":
        return extract_csv_to_xml(file_path)
    else:
        raise ValueError(f"[Unsupported file format: {file_path}]")

if __name__ == "__main__":
    try:
        # Ưu tiên tham số dòng lệnh, nếu không có thì dùng mặc định
        if len(sys.argv) >= 2:
            file_path = Path(sys.argv[1])
            debug_log(f"[CLI] File received: {file_path}")
        else:
            file_path = PROJECT_ROOT / "data" / "drive/raw"  # fallback
            debug_log(f"[DEFAULT] File received: {file_path}")

        if not file_path.exists():
            debug_log(f"[ERROR] File not found: {file_path}")
            print(f"[Error] File not found: {file_path}")
            sys.exit(1)

        root = extract_file_to_xml(file_path)

        output_dir = PROJECT_ROOT / "data" / "xml/extracted"
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / f"{file_path.stem}.xml"

        tree = ElementTree(root)
        tree.write(output_file, encoding="utf-8", xml_declaration=True)

        debug_log(f"[Success] XML saved to {output_file}")
        print(f"[Saved] XML structured text saved to {output_file}")

    except Exception as e:
        debug_log("[Exception]")
        debug_log(str(e))
        debug_log(traceback.format_exc())
        print(f"[ERROR] {e}")
        sys.exit(1)
