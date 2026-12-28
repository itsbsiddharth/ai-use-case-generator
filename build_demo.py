"""Build the key-free browser demo from the same examples as Streamlit."""
import json
from pathlib import Path

from src.report import IDEAS, GENERAL, DRAFTING

root = Path(__file__).parent
output = root / "dist"
output.mkdir(exist_ok=True)
examples = json.dumps([IDEAS, GENERAL, DRAFTING], ensure_ascii=False).replace("<", r"\u003c")
template = (root / "web/index.html").read_text(encoding="utf8")
(output / "index.html").write_text(template.replace("/*EXAMPLES*/null", examples), encoding="utf8")
