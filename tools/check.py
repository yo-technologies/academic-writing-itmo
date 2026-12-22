"""Rebuild and test what a student receives. Requires XeLaTeX and BibTeX."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from package import DIST, GUIDES, KIT, PROFILES, ROOT, SKILL, package


def run(folder, *args, expected=0):
    proc = subprocess.run(args, cwd=folder, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, encoding="utf-8", errors="replace",
                          timeout=300)
    if proc.returncode != expected:
        raise RuntimeError(f"{args} returned {proc.returncode}\n{proc.stdout[-1800:]}")
    return proc.stdout


def unpack(archive, dest):
    with ZipFile(archive) as z:
        if z.testzip() is not None:
            raise ValueError(f"Corrupt archive: {archive}")
        z.extractall(dest)


def check(kind, base, cli):
    project = base / kind
    generated = base / ("Новый проект " + kind)
    unpack(base / (kind.upper() + ".zip"), project)
    run(base, sys.executable, cli, "new", kind, generated)
    source = {p.relative_to(generated): p.read_bytes() for p in generated.rglob("*")
              if p.suffix in {".tex", ".bib", ".bst", ".cls"}}
    unpacked = {p.relative_to(project): p.read_bytes() for p in project.rglob("*") if p.is_file()}
    if source != unpacked or Path("main.tex") not in unpacked:
        raise ValueError(f"{kind}: template differs from skill output")

    xe = ("xelatex", "-no-shell-escape", "-halt-on-error", "-interaction=nonstopmode", "main.tex")
    run(project, *xe)
    run(project, "bibtex", "main")
    run(project, *xe)
    run(project, *xe)
    log = (project / "main.log").read_text(encoding="utf-8", errors="replace")
    if not (project / "main.pdf").read_bytes().startswith(b"%PDF-"):
        raise ValueError(f"{kind}: no PDF")
    failures = re.findall(r"^.*(?:Missing character:|Overfull|undefined (?:references|citations)|"
                          r"multiply defined|Rerun to get|Label\(s\) may have changed).*$", log, re.M | re.I)
    if failures or "Warning--" in (project / "main.blg").read_text(encoding="utf-8"):
        raise ValueError(f"{kind}: check TeX and BibTeX logs\n" + "\n".join(failures))
    if "ITMO-FONT-FALLBACK" in log:
        print(f"{kind}: draft font in use, install Times New Roman for final output")
    result = run(generated, sys.executable, "itmo.py", "check", expected=1)
    if "Draft" not in result:
        raise ValueError(f"{kind}: missing draft warning")
    run(generated, sys.executable, "itmo.py", "build", "--final", expected=1)
    if (generated / "build/main.pdf").exists() or not (generated / "build/main.log").exists():
        raise ValueError(f"{kind}: failed to reject unfinished PDF after compilation")
    print(f"{kind.upper()} OK")


def main():
    package()
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "ITMO-LaTeX"
        unpack(KIT, Path(tmp))
        for filename in GUIDES:
            if (base / filename).read_bytes() != (ROOT / "docs" / filename).read_bytes():
                raise ValueError(filename)
        for file in ("NIR.zip", "VKR.zip", SKILL.name + ".zip"):
            if (base / file).read_bytes() != (DIST / file).read_bytes():
                raise ValueError(file)
        unpack(base / (SKILL.name + ".zip"), base)
        cli = base / SKILL.name / "scripts/itmo.py"
        for kind in PROFILES:
            check(kind, base, cli)


if __name__ == "__main__":
    main()
