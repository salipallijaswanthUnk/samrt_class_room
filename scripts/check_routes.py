import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app

for r in sorted(app.url_map.iter_rules(), key=str):
    print(r)
