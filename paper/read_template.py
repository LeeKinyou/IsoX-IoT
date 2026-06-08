"""Read and analyze the paper template structure."""

from docx import Document
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
template_path = os.path.join(BASE_DIR, "论文模板.docx")

doc = Document(template_path)

print("=== Document Sections ===")
for i, section in enumerate(doc.sections):
    print(f"Section {i}: page_width={section.page_width}, page_height={section.page_height}")
    print(f"  margins: top={section.top_margin}, bottom={section.bottom_margin}, left={section.left_margin}, right={section.right_margin}")

print("\n=== Paragraphs ===")
for i, para in enumerate(doc.paragraphs):
    style = para.style.name if para.style else "None"
    alignment = para.alignment
    text_preview = para.text[:100] if para.text else "(empty)"
    # Get font info from first run
    font_info = ""
    if para.runs:
        r = para.runs[0]
        font_info = f"font={r.font.name}, size={r.font.size}, bold={r.bold}"
    print(f"P[{i}] style='{style}' align={alignment} {font_info}")
    if para.text.strip():
        print(f"    text: {text_preview}")

print("\n=== Tables ===")
for i, table in enumerate(doc.tables):
    print(f"Table {i}: {len(table.rows)} rows x {len(table.columns)} cols")
    for j, row in enumerate(table.rows):
        cells = [cell.text[:30] for cell in row.cells]
        print(f"  Row {j}: {cells}")

print("\n=== Styles Used ===")
styles_used = set()
for para in doc.paragraphs:
    if para.style:
        styles_used.add(para.style.name)
for s in sorted(styles_used):
    print(f"  - {s}")
