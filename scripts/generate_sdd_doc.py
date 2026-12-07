import re
from pathlib import Path
from docx import Document

root = Path(__file__).resolve().parents[1]
text_path = root / 'project_sdd.txt'
if not text_path.exists():
    print('project_sdd.txt not found at', text_path)
    raise SystemExit(1)

text = text_path.read_text(encoding='utf-8')

doc = Document()
doc.add_heading('Smart Classroom Software Design Document', level=1)
for line in text.splitlines():
    if not line.strip():
        doc.add_paragraph()
    elif line.startswith('- '):
        p = doc.add_paragraph(line[2:], style='List Bullet')
    elif re.match(r'^[0-9]+\.', line):
        p = doc.add_paragraph(line, style='List Number')
    else:
        doc.add_paragraph(line)

docx_path = root / 'project_sdd.docx'
doc.save(docx_path)
print('Wrote', docx_path)
