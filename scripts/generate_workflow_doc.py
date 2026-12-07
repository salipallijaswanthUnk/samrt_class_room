from pathlib import Path
from docx import Document

root = Path(__file__).resolve().parents[1]
text_path = root / 'workflow.txt'
if not text_path.exists():
    print('workflow.txt not found at', text_path)
    raise SystemExit(1)

text = text_path.read_text(encoding='utf-8')

doc = Document()
doc.add_heading('Smart Classroom Project Workflow', level=1)
for line in text.splitlines():
    if not line.strip():
        doc.add_paragraph()
    else:
        if line.startswith('- ') or line.startswith('  - '):
            p = doc.add_paragraph(line, style='List Bullet')
        elif line.startswith('1.') or line.startswith('2.') or line.startswith('3.'):
            p = doc.add_paragraph(line, style='List Number')
        else:
            doc.add_paragraph(line)

docx_path = root / 'workflow.docx'
doc.save(docx_path)
print('Wrote', docx_path)
