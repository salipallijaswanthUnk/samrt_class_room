import re
from pathlib import Path
from docx import Document

root = Path(__file__).resolve().parents[1]
text_path = root / 'project_sdd_ieee.txt'
if not text_path.exists():
    print('project_sdd_ieee.txt not found at', text_path)
    raise SystemExit(1)

text = text_path.read_text(encoding='utf-8')

# Create document

doc = Document()
doc.add_heading('Smart Classroom Application - IEEE Software Design Document (SDD)', level=1)
for line in text.splitlines():
    if not line.strip():
        doc.add_paragraph()
    elif line.startswith('1.') or line.startswith('2.') or line.startswith('3.') or line.startswith('4.') or line.startswith('5.') or line.startswith('6.') or line.startswith('7.') or line.startswith('8.') or line.startswith('9.') or line.startswith('10.'):
        doc.add_paragraph(line, style='Heading 2')
    elif re.match(r'^\d+\.\d+ ', line):
        doc.add_paragraph(line, style='Heading 3')
    elif line.startswith('- '):
        doc.add_paragraph(line[2:], style='List Bullet')
    elif line.startswith('  - '):
        doc.add_paragraph(line[4:], style='List Bullet 2')
    else:
        doc.add_paragraph(line)

docx_path = root / 'project_sdd_ieee.docx'
doc.save(docx_path)
print('Wrote', docx_path)
