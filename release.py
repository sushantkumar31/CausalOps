"""Build source-only release candidate and verify a clean extracted copy."""
from pathlib import Path
import hashlib
import re
import subprocess
import sys
import tempfile
import zipfile

ROOT=Path(__file__).resolve().parent
ARCHIVE=ROOT/"CausalOps-1.0.0-rc.1.zip"
PATTERNS=("*.py","*.md","*.toml","requirements*.txt","raw.jsonl","results.json","performance.json",
          "http_benchmark.json","index.html",".github/workflows/tests.yml",".gitignore",
          "docs/*.md","docs/*.png","docs/*.txt","docs/*.html","docs/*.json",
          "experiments/*/*.json*","multi_runs/*/*.json*","drift_runs/*/*.json*","validation/**/*.json*")


def build():
    with zipfile.ZipFile(ARCHIVE,"w",zipfile.ZIP_DEFLATED) as z:
        for pattern in PATTERNS:
            for path in sorted(ROOT.glob(pattern)):
                if path.is_file() and not path.is_symlink():
                    if re.search(rb"(-----BEGIN [A-Z ]*PRIVATE KEY|gh[pousr]_[a-zA-Z0-9]{26}|AKIA[A-Z0-9]{16}|sk-[a-zA-Z0-9]{32})",path.read_bytes()):
                        raise ValueError(f"Possible credential in {path.name}")
                    z.write(path,path.relative_to(ROOT))
    with tempfile.TemporaryDirectory() as folder,zipfile.ZipFile(ARCHIVE) as z:
        assert z.testzip() is None
        assert not any(".db" in f or ".venv" in f or ".edge" in f for f in z.namelist())
        z.extractall(folder)
        subprocess.run([sys.executable,"-S","-m","unittest","-q"],cwd=folder,check=True)
        subprocess.run([sys.executable,"-S","-m","compileall","-q","."],cwd=folder,check=True)
        for page in ("index.html","docs/recorded.html"):
            subprocess.run(["node","-e","new Function(require('fs').readFileSync(process.argv[1],'utf8').split('<script>')[1].split('</script>')[0])",page],cwd=folder,check=True)
        print(len(z.namelist()),"archive members verified")
    digest=hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()
    ARCHIVE.with_suffix(".sha256").write_text(digest+"  "+ARCHIVE.name+"\n")
    print(ARCHIVE.name,ARCHIVE.stat().st_size,digest)


if __name__=="__main__":
    build()
