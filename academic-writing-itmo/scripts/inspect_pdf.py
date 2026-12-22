#!/usr/bin/env python3
"""Read a typeset PDF. Flags are for manual review, not certification."""
import argparse
from collections import Counter
import re
import sys
from pathlib import Path
try:
    from pypdf import PdfReader
    import pdfplumber
except ImportError:
    sys.exit("Нужны pypdf и pdfplumber. Используйте Python с этими пакетами.")

MM = 72 / 25.4


def norm(s):
    return re.sub(r"[\W_]+", "", s.upper())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--first", type=int, help="Ожидаемый печатный номер страницы содержания")
    parser.add_argument("--min-pages", type=int, help="Минимум для всего файла, только если задан явно")
    args = parser.parse_args()
    if not args.pdf.is_file():
        sys.exit(f"Файл не найден: {args.pdf}")
    doc = PdfReader(args.pdf)
    notes = []
    headers, footer, pages, toc = {}, {}, {}, None
    fonts = Counter()
    if args.min_pages and len(doc.pages) < args.min_pages:
        notes.append(f"Всего страниц меньше {args.min_pages}")
    with pdfplumber.open(args.pdf) as pdf:
        for i,p in enumerate(pdf.pages,1):
            lines = p.extract_text_lines(return_chars=False)
            body = [l for l in lines if l["top"] < p.height-15*MM]
            headers[i] = norm("".join(l["text"] for l in body[:4]))
            pages[i] = norm("".join(l["text"] for l in body))
            if abs(p.width-210*MM)>3 or abs(p.height-297*MM)>3:
                notes.append(f"Лист {i} • проверьте формат или поворот")
            if toc is None and body and norm(body[0]["text"]) == "СОДЕРЖАНИЕ":
                toc = i
                if body[0]["text"] != body[0]["text"].upper() or abs((body[0]["x0"]+body[0]["x1"])/2-p.width/2)>10*MM:
                    notes.append(f"Лист {i} • положение или регистр заголовка содержания")
            if toc is not None:
                numbers = [l for l in lines if l["top"] >= p.height-15*MM and l["text"].strip().isdigit()]
                if len(numbers) != 1:
                    notes.append(f"Лист {i} • проверьте номер внизу")
                else:
                    foot = numbers[0]
                    footer[i] = int(foot["text"])
                    if abs((foot["x0"]+foot["x1"])/2-p.width/2)>10*MM:
                        notes.append(f"Лист {i} • номер смещён от центра")
                visible = [c for c in p.chars if c['text'].strip() and c["top"]<p.height-15*MM]
                fonts.update((c.get('fontname','').split('+')[-1],round(c['size'],1)) for c in visible)
                if visible and (min(c['x0'] for c in visible)<29*MM or
                                max(c['x1'] for c in visible)>p.width-9*MM or
                                min(c['top'] for c in visible)<19*MM or
                                max(c['bottom'] for c in visible)>p.height-18*MM):
                    notes.append(f"Лист {i} • проверить выход текста за границу полосы")
            p.close()
    if toc is None:
        notes.append("Не найден заголовок СОДЕРЖАНИЕ. Последующая проверка страниц ограничена")
    else:
        start = args.first if args.first is not None else footer.get(toc)
        if start is not None:
            for i, v in footer.items():
                if v != start+i-toc:
                    notes.append(f"Лист {i} • номер {v}, ожидался {start+i-toc}")
    if fonts:
        (font,size), count = fonts.most_common(1)[0]
        print(f"Преобладающий шрифт с содержания • {font} {size} пт ({count} знаков)")
        if "timesnewroman" not in font.lower() or size<11.8:
            notes.append("Сверить основной шрифт и кегль с требованиями")
    def entries(outline, level=0):
        for obj in outline:
            if isinstance(obj,list):
                yield from entries(obj,level+1)
            else:
                yield obj,level
    tested = 0
    for o,level in entries(doc.outline):
        dest = doc.get_destination_page_number(o)
        if dest is None or dest < 0:
            notes.append(f"Нет назначения закладки «{o.title}»")
            continue
        i = dest + 1
        key = norm(o.title)
        txt = pages.get(i,"") if level else headers.get(i,"")
        if key and (key not in txt or (toc == i and key != "СОДЕРЖАНИЕ")):
            notes.append(f"Закладка «{o.title}» ведёт на лист {i}, проверьте переход")
        tested += 1
    if not tested:
        notes.append("В этом PDF нет доступных закладок. Проверьте оглавление вручную")
    print(f"Физических страниц {len(doc.pages)}, содержание на листе {toc}, его номер {footer.get(toc)}, закладок {tested}")
    for note in notes:
        print("ПРОВЕРИТЬ •",note)
    print("Сверьте готовые страницы визуально. Проверка не оценивает научное содержание.")
    return int(bool(notes))


if __name__ == "__main__":
    sys.exit(main())
