"""Build the student kit from a fixed set of public files, using only Python 3.9+."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "academic-writing-itmo"
DIST = ROOT / "dist"
KIT = DIST / "academic-writing-itmo-kit.zip"
GUIDES = ("00-Start.pdf", "Example.pdf")
# Never pick up personal projects, compiled files or local instructions by globbing.
SHARED = (
    "itmo-academic.cls", "itmo-refs.bst", "references.bib", "sections/example.tex",
    "sections/method.tex", "sections/results.tex", "sections/review.tex",
)
BODY = ("main.tex", "metadata.tex", "sections/intro.tex", "sections/conclusion.tex")
PROFILES = {
    "nir": BODY + ("cover.tex", "sections/findings.tex"),
    "vkr": BODY + ("frontmatter.tex",),
}
SUPPORT = (
    "SKILL.md", "agents/openai.yaml", "scripts/itmo.py", "scripts/inspect_pdf.py",
    "references/nir.md", "references/vkr.md", "references/latex.md", "references/writing.md",
)


def pack(target, files, prefix=""):
    with ZipFile(target, "w") as archive:
        for name, source in sorted(files.items()):
            if source.is_symlink() or not source.resolve().is_relative_to(ROOT):
                raise ValueError(f"Unexpected source path: {source}")
            info = ZipInfo(prefix + name, (2026, 12, 23, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = ZIP_DEFLATED
            archive.writestr(info, source.read_bytes())
    print(target.name)


def package():
    DIST.mkdir(exist_ok=True)
    kit = {name: ROOT / "docs" / name for name in GUIDES}
    skill = {name: SKILL / name for name in SUPPORT}
    common = {name: SKILL / "assets/common" / name for name in SHARED}
    skill.update({f"assets/common/{name}": src for name, src in common.items()})
    for kind, names in PROFILES.items():
        local = {name: SKILL / "assets" / kind / name for name in names}
        skill.update({f"assets/{kind}/{name}": src for name, src in local.items()})
        target = DIST / (kind.upper() + ".zip")
        pack(target, common | local)
        kit[target.name] = target
    target = DIST / (SKILL.name + ".zip")
    pack(target, skill, SKILL.name + "/")
    kit[target.name] = target
    pack(KIT, kit, "ITMO-LaTeX/")


if __name__ == "__main__":
    package()
