#!/usr/bin/env python3
"""Create, inspect or build an ITMO XeLaTeX project. Standard library only."""
import argparse
from collections import Counter
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


def create(kind, dest):
    assets = Path(__file__).resolve().parent.parent / "assets"
    if not (assets / kind / "main.tex").is_file():
        raise ValueError("Для new запустите scripts/itmo.py из каталога навыка.")
    dest = dest.expanduser()
    if dest.exists() or dest.is_symlink():
        raise ValueError(f"Каталог уже существует, оставлен без изменений: {dest}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        proj = Path(tmp) / "project"
        shutil.copytree(assets / "common", proj)
        shutil.copytree(assets / kind, proj, dirs_exist_ok=True)
        shutil.copy2(__file__, proj / "itmo.py")
        shutil.copy2(assets.parent / "scripts" / "inspect_pdf.py", proj / "inspect_pdf.py")
        (proj / "figures").mkdir()
        proj.rename(dest)
    print(f"Создан {dest.resolve()} • {kind}. Из проекта запустите python3 itmo.py build")


def source_tree(main):
    """Expand ordinary local inputs in order. Never run TeX in check mode."""
    root = main.parent
    issues = []

    def read(path, chain):
        path = path.resolve()
        if path in chain or not path.is_relative_to(root) or not path.is_file():
            issues.append(f"Проверить подключение {path} (цикл, внешний или отсутствующий файл)")
            return ""
        src = path.read_text(encoding="utf-8-sig")
        src = re.sub(r"\\begin\{(verbatim\*?|lstlisting|minted)\}.*?\\end\{\1\}",
                     lambda m: "\n" * m[0].count("\n"), src, flags=re.S)
        parts = []
        for n, line in enumerate(src.splitlines(), 1):
            line = re.split(r"(?<!\\)%", line, 1)[0]
            prev = 0
            for m in re.finditer(r"\\(?:input|include)\s*\{([^{}\\#]+)\}", line):
                parts.append(line[prev:m.start()])
                rel = m[1].strip()
                parts.append(read(root / (rel if rel.endswith(".tex") else rel + ".tex"), chain+[path]))
                prev = m.end()
            parts.append(line[prev:])
        return "\n".join(parts)
    return read(main, []), issues


def unique(seq):
    return list(dict.fromkeys(seq))


def check_databases(main, source, cited, fatal, notes):
    """Check literal BibTeX keys without expanding macros or invoking BibTeX."""
    names = re.findall(r"\\bibliography\{([^{}]+)\}", source)
    if not names:
        return
    complete = True
    keys = []
    for group in names:
        for name in group.split(","):
            rel = name.strip()
            db = (main.parent / (rel if rel.endswith(".bib") else rel + ".bib")).resolve()
            if "\\" in name or not db.is_relative_to(main.parent) or not db.is_file():
                notes.append("Внешняя или отсутствующая база, проверьте сборку: " + name)
                complete = False
                continue
            raw = db.read_text(encoding="utf-8-sig")
            entries = re.findall(r"(?im)^\s*@([a-z][\w-]*)\s*[{(]\s*([^,\s{}()]+)\s*,",raw)
            keys.extend(key for form,key in entries if form.lower() not in ("comment","string","preamble"))
    if complete:
        for key in sorted(set(cited) - set(keys)):
            if not any(ch in key for ch in "\\#"):
                fatal.append("Нет записи в .bib для ключа " + key)
        for key, count in Counter(keys).items():
            if count > 1:
                fatal.append("Повтор ключа в .bib: " + key)
    print(f"В локальных базах .bib найдено записей: {len(keys)}")


def check_text(main):
    src, notes = source_tree(main)
    fatal = []
    data = src.partition(r"\begin{document}")[2] or src
    if r"\end{document}" in data:
        data = data.partition(r"\end{document}")[0]
    draft = len(re.findall(r"\\Draft\s*\{", src))
    if draft:
        fatal.append(f"В исходнике остались поля Draft ({draft})")
    if re.search(r"\\newcommand\*?\{\\FrontFile\}\{\}", src) and re.search(
            r"\\newcommand\*?\{\\FirstBodyPage\}\{\}", src):
        fatal.append("Для ВКР нужно определить состав вводных листов или стартовый номер содержания")
    marks = re.findall(r"\\label\{([^{}]+)\}", data)
    marks += re.findall(r"\\WorkAppendix\{([^{}]+)\}", data)
    refs = re.findall(r"\\(?:ref|eqref|pageref|autoref)\*?\{([^{}]+)\}", data)
    for k, count in Counter(marks).items():
        if count > 1:
            fatal.append("Повторная метка " + k)
    for k in sorted(set(refs) - set(marks)):
        notes.append(f"Не найдена явная метка {k}. Проверить по журналу")
    for app in re.finditer(r"\\WorkAppendix\{([^{}]+)\}",data):
        if app[1] not in refs:
            notes.append("Нет явной ссылки на приложение " + app[1])
    for m in re.finditer(r"\\begin\{(figure\*?|table\*?|equation|longtable)\}(.*?)\\end\{\1\}",data,re.S):
        kind, block = m.groups()
        key = re.search(r"\\label\{([^{}]+)\}", block)
        if not key:
            notes.append(f"{kind} без явной метки, проверьте необходимость ссылки")
        else:
            k = key.group(1)
            if k not in refs:
                notes.append("Нет ссылки на " + k)
            elif kind != "equation" and not re.search(
                    r"\\(?:ref|autoref)\*?\{"+re.escape(k)+r"\}",data[:m.start()]):
                notes.append("Проверьте первое упоминание перед объектом " + k)
        if kind == "equation":
            continue
        cap = block.find(r"\caption")
        obj = re.search(r"\\(?:includegraphics|begin\{(?:tikzpicture|tabular\*?|tabularx)\})",block)
        if cap < 0:
            notes.append(f"{kind} без подписи")
        elif obj and ((kind.startswith("figure") and cap < obj.start()) or
                      (kind.startswith("table") and cap > obj.start())):
            notes.append(f"Проверьте положение подписи {kind}")
    for title in re.findall(r"\\(?:Chapter|section|subsection|subsubsection)\*?\{([^{}]+)\}", data):
        if title.endswith(".") or re.search(r"\b[A-ZА-ЯЁ]{2,}\b", title):
            notes.append("Проверьте точку или аббревиатуру в заголовке «" + title + "»")
    groups = re.findall(r"\\cite\*?(?:\[[^\]]*\]){0,2}\{([^{}]+)\}", data)
    cited = unique(k.strip() for group in groups for k in group.split(","))
    manual = re.findall(r"\\bibitem(?:\[.*?\])?\{([^{}]+)\}",data)
    check_databases(main, data, cited, fatal, notes)
    if manual:
        if len(set(manual)) != len(manual):
            fatal.append("Повтор ключа в списке литературы")
        if set(cited)-set(manual):
            notes.append("Не найдены записи " + ", ".join(sorted(set(cited)-set(manual))))
        if set(manual)-set(cited):
            notes.append("Без явной ссылки " + ", ".join(sorted(set(manual)-set(cited))))
        if [k for k in manual if k in cited] != [k for k in cited if k in manual]:
            notes.append("Порядок записей отличается от порядка первого цитирования")
    if r"\nocite" in data:
        notes.append("Проверьте источники с nocite")
    if not cited:
        notes.append("Не найдено явных команд cite, проверьте ссылки и библиографию")
    for pat, name in [(r"\\tableofcontents\b","содержание"),(r"\\intro\b|введение","введение"),
                      (r"\\conclusions\b|заключение","заключение"),
                      (r"\\(?:printbibliography|bibliography)\b|thebibliography","список источников")]:
        if not re.search(pat, data, re.I):
            notes.append("Не распознано: " + name)
    if r"\PracticeName" in src and "ВЫВОДЫ" not in data.upper():
        notes.append("В форме НИР предусмотрены отдельные выводы")
    print(f"В исходниках: меток {len(marks)}, ключей cite {len(cited)}, записей bibitem {len(manual)}")
    return fatal, notes


def execute(args, cwd, env):
    proc = subprocess.run(args,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                          timeout=150,encoding="utf-8",errors="replace")
    if proc.returncode:
        raise ValueError(args[0]+" завершился с ошибкой\n"+"\n".join(proc.stdout.splitlines()[-24:]))


def report(fatal, notes):
    for line in unique(fatal):
        print("ИСПРАВИТЬ •", line)
    for line in unique(notes):
        print("ПРОВЕРИТЬ •", line)
    if not (fatal or notes):
        print("Технических замечаний в проверенной части нет.")
    print("Содержание, источники и вёрстку проверьте отдельно.")


def build(main, final):
    fatal, notes = check_text(main)
    root, stem = main.parent, main.stem
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", stem):
        raise ValueError("Для этой сборки нужно простое имя главного файла, например main.tex")
    out = root / "build"
    out.mkdir(exist_ok=True)
    if out.is_symlink():
        raise ValueError("Для сборки нужен локальный каталог build")
    env = os.environ.copy()
    for var in ("BSTINPUTS","BIBINPUTS"):
        env[var] = str(root)+os.pathsep+env.get(var,"")
    with tempfile.TemporaryDirectory(prefix=".itmo-", dir=out) as folder:
        tmp = Path(folder)
        def file(ext):
            return tmp / (stem + "." + ext)
        def read(ext):
            return file(ext).read_text(encoding="utf-8",errors="replace") if file(ext).exists() else ""
        previous = None
        bib = None
        try:
            for n in range(1,7):
                execute(["xelatex","-no-shell-escape","-halt-on-error","-interaction=nonstopmode",
                         "-file-line-error","-output-directory="+str(tmp),main.name],root,env)
                aux = read("aux")
                if file("bcf").exists():
                    raise ValueError("Этот проект использует biber. Сохраните его штатную сборку.")
                signature = re.findall(r"\\(?:citation|bibdata|bibstyle)\{.*?\}",aux)
                if r"\bibdata" in aux and signature != bib:
                    execute(["bibtex",stem],tmp,env)
                    bib = signature
                    previous = None
                    continue
                state = (aux,read("toc"),read("out"),read("bbl"))
                if state == previous:
                    break
                previous = state
            else:
                fatal.append("Ссылки или содержание не стабилизировались за шесть проходов")
            log = read("log")
            if "ITMO-FONT-FALLBACK" in log:
                fatal.append("Подменён шрифт. Для финальной сборки нужен Times New Roman.")
            if "ITMO-DRAFT" in log and not any("Draft" in k for k in fatal):
                fatal.append("В сборке есть незаполненные поля или не задан номер страницы")
            for line in log.splitlines():
                if re.search(r"undefined (?:references|citations)|multiply defined|Missing character:|"
                             r"Rerun to get|Label\(s\) may have changed|duplicate destination",line,re.I):
                    fatal.append(line.strip())
                if re.search(r"Overfull \\[hv]box|Font Warning|Float too large|Token not allowed",line):
                    notes.append(line.strip())
            for line in read("blg").splitlines():
                if line.startswith("Warning--"):
                    fatal.append(line)
            citations = unique(k.strip() for v in re.findall(r"\\citation\{(.*?)\}",aux) for k in v.split(","))
            items = re.findall(r"\\bibcite\{(.*?)\}",aux)
            if items != citations:
                notes.append("Список литературы и порядок ссылок в итоговом aux расходятся")
            pages = re.search(r"Output written on .*?\((\d+) pages?",log,re.S)
            print(f"XeLaTeX • проходов {n}, страниц {pages[1] if pages else '?'}, источников {len(items)}")
            report(fatal, notes)
            if final and fatal:
                print("Финальная сборка не принята. Прежний PDF, если он есть, не обновлён.")
                return 1
            if not final and fatal:
                print("Черновая сборка содержит замечания.")
            target = out / (stem + (".pdf" if final else "-draft.pdf"))
            file("pdf").replace(target)
            print(target)
            return 0
        finally:
            for ext in ("log","aux","toc","blg","bbl"):
                if file(ext).is_file():
                    file(ext).replace(out / file(ext).name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="action",required=True)
    init = subs.add_parser("new")
    init.add_argument("kind",choices=("nir","vkr"))
    init.add_argument("dest",type=Path)
    for name in ("check","build"):
        cmd = subs.add_parser(name)
        cmd.add_argument("main",type=Path,nargs="?",default=Path("main.tex"))
        if name == "build":
            cmd.add_argument("--final",action="store_true")
    args = parser.parse_args()
    if args.action == "new":
        create(args.kind,args.dest)
        return 0
    path = args.main.expanduser().resolve(strict=True)
    if args.action == "build":
        return build(path,args.final)
    fatal, notes = check_text(path)
    report(fatal,notes)
    return int(bool(fatal))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError,ValueError,subprocess.TimeoutExpired) as exc:
        sys.exit(str(exc))
