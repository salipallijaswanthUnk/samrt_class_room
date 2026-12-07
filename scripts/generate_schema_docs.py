from pathlib import Path
from docx import Document

root = Path(__file__).resolve().parents[1]
sql_path = root / 'schema_from_models.sql'
if not sql_path.exists():
    print('schema_from_models.sql not found at', sql_path)
    raise SystemExit(1)

text = sql_path.read_text(encoding='utf-8')

# write txt
txt_path = root / 'schema_from_models.txt'
with open(txt_path, 'w', encoding='utf-8') as f:
    f.write(text)
print('Wrote', txt_path)

# write docx
docx_path = root / 'schema_from_models.docx'
doc = Document()
doc.add_heading('Database schema (derived from models.py)', level=1)
doc.add_paragraph('This document contains the SQL DDL representation of the database schema generated from the SQLAlchemy models in models.py.')

# Add SQL as a code-like paragraph preserving newlines
for line in text.splitlines():
    p = doc.add_paragraph()
    run = p.add_run(line)

# Save
doc.save(docx_path)
print('Wrote', docx_path)
