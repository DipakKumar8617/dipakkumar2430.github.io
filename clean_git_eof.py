from pathlib import Path

for name in ("index.html", "inventory.html"):
    p = Path(name)
    content = p.read_text(encoding="utf-8")
    p.write_text(content.rstrip() + "\n", encoding="utf-8")

print("Cleaned trailing blank lines.")
