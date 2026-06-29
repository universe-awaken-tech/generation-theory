# replace_symbols.py
from pathlib import Path

root = Path(__file__).parent
ex_dir = root / "examples"

mapping = [
    (r"\u2705", "[OK]"),
    (r"\u274c", "[FAIL]"),
    (r"\u2283", "包含"),
    (r"\u21d4", "等价于"),
]

for pyfile in ex_dir.glob("*.py"):
    text = pyfile.read_text(encoding="utf-8")
    for old, new in mapping:
        text = text.replace(old, new)
    pyfile.write_text(text, encoding="utf-8")
print("全部示例Unicode符号替换完成")