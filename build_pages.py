"""Build the isolated, read-only directory for a Pages deployment."""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
subprocess.run([sys.executable, str(root / "build_demo.py")], check=True)
html = (root / "docs" / "recorded.html").read_text(encoding="utf-8")
if "READ ONLY" not in html or any(word in html for word in
                                 ("__TOKEN__", "/recover", "/inject", "fetch(", "XMLHttpRequest", "WebSocket")):
    raise ValueError("Recorded output must be self-contained and read-only")
output = root / "public-demo"
output.mkdir(exist_ok=True)
if set(output.iterdir()) - {output / "index.html", output / "_headers"}:
    raise ValueError("Public output contains unexpected files")
(output / "index.html").write_text(html, encoding="utf-8")
(output / "_headers").write_text(
    "/*\n"
    "  Content-Security-Policy: default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; form-action 'none'; frame-ancestors 'none'; base-uri 'none'\n"
    "  X-Content-Type-Options: nosniff\n"
    "  Referrer-Policy: no-referrer\n",
    encoding="utf-8",
)
