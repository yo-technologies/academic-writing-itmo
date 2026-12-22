# НИР и ВКР ИТМО в LaTeX

Два шаблона для магистрантов, пример оформления и навык `academic-writing-itmo` для Codex и Claude. Чтобы начать в Overleaf, достаточно одного шаблона. ИИ и установка LaTeX на компьютер не нужны.

**[Скачать весь комплект](https://github.com/yo-technologies/academic-writing-itmo/releases/latest/download/academic-writing-itmo-kit.zip)** · [Быстрый старт на двух страницах](docs/00-Start.pdf) · [Пример таблицы, формулы и диаграммы](docs/Example.pdf)

| Что нужно сделать | Что скачать |
| --- | --- |
| Написать отчёт по научно-исследовательской работе с титульным листом, выводами и заключением | [NIR.zip](https://github.com/yo-technologies/academic-writing-itmo/releases/latest/download/NIR.zip) |
| Подготовить ВКР с вводными листами из ИСУ или с заданным номером первой страницы | [VKR.zip](https://github.com/yo-technologies/academic-writing-itmo/releases/latest/download/VKR.zip) |
| Подключить навык для разбора задания, работы с текстом и проверки ссылок | [academic-writing-itmo.zip](https://github.com/yo-technologies/academic-writing-itmo/releases/latest/download/academic-writing-itmo.zip) |

Это неофициальный студенческий комплект. Для НИР за основу взяты материалы факультета прикладной информатики на 2026/27 учебный год, для ВКР — [требования ИТМО от 30.11.2026](https://edu.itmo.ru/files/945#page=1). Перед сдачей сверьте работу со своим заданием и актуальными требованиями программы.

## Начать в Overleaf

1. Если скачали весь комплект, распакуйте внешний архив. В Overleaf выберите **New Project → Upload Project** и загрузите `NIR.zip` или `VKR.zip` целиком.
2. Выберите компилятор **XeLaTeX**, главный файл `main.tex` и нажмите **Recompile**. Первый PDF покажет структуру работы и подсказки в квадратных скобках.
3. Откройте `metadata.tex`. Для НИР заполните титульный лист. Для ВКР укажите в `\FirstBodyPage` номер страницы содержания или в `\FrontFile` имя файла с готовыми вводными листами. Если листы добавит ИСУ, не включайте их повторно.
4. Пишите главы в `sections/`. Заменяйте `\Draft{…}` своим текстом. [Код примера](academic-writing-itmo/assets/common/sections/example.tex) лежит отдельно и в работу автоматически не попадёт.
5. В `references.bib` замените учебную запись. В поле `formatted` впишите проверенное описание источника, для сайта добавьте `url` и `urldate`. Замените `\cite{example}` ссылкой на ваш ключ. Нумерация следует порядку цитирования.

Если вверху страницы появилась надпись «ЧЕРНОВИК — отсутствует Times New Roman», шаблон подставил другой шрифт. Для финальной сборки выберите среду с Times New Roman.

## Подключить навык

- **Codex**. Распакуйте [архив навыка](https://github.com/yo-technologies/academic-writing-itmo/releases/latest/download/academic-writing-itmo.zip) в папку `.agents/skills/` своего проекта. Проверьте путь `.agents/skills/academic-writing-itmo/SKILL.md`. При необходимости перезапустите Codex.
- **Claude**. Загрузите тот же ZIP через меню добавления навыков или плагинов. Подробности и ссылки на инструкции есть на второй странице [памятки](docs/00-Start.pdf).

Пример запроса в Codex

> $academic-writing-itmo Сопоставь мой отчёт с индивидуальным заданием. Для каждой задачи укажи, где в тексте есть результат и чем он подтверждён. Отдельно перечисли недостающие источники. Файлы не меняй.

## Собрать PDF локально

Понадобятся Python 3.9+, XeLaTeX с русским `babel`, BibTeX и Times New Roman. В корне клонированного репозитория выполните команды ниже. Для ВКР замените `nir` на `vkr` в первой команде.

```sh
python3 academic-writing-itmo/scripts/itmo.py new nir work
cd work
python3 itmo.py build
```

Черновик появится в `build/main-draft.pdf`. Когда заполните шаблон, запустите `python3 itmo.py check` и `python3 itmo.py build --final`. В новом шаблоне `check` ожидаемо сообщает о незаполненных полях. При успешной финальной сборке получится `build/main.pdf`.

Скрипт находит незаполненные поля, проверяет метки, ключи источников и сообщения компилятора. Проверьте вручную достоверность источников, соответствие заданию, оглавление и вёрстку. Для дополнительного анализа PDF есть `inspect_pdf.py`, ему нужны `pypdf` и `pdfplumber`.

[Правила НИР](academic-writing-itmo/references/nir.md) · [Требования к ВКР](academic-writing-itmo/references/vkr.md) · [Текст и источники](academic-writing-itmo/references/writing.md) · [Сборка и проверка PDF](academic-writing-itmo/references/latex.md)

## Обновить комплект

Исходники обоих шаблонов лежат в [assets](academic-writing-itmo/assets). Общие файлы хранятся в `common/`, отличия — в `nir/` и `vkr/`. При добавлении файла обновите список в [tools/package.py](tools/package.py).

- `python3 tools/package.py` создаёт ZIP-архивы в `dist/` из исходников и двух PDF в `docs/`.
- `python3 tools/check.py` собирает комплект заново, распаковывает его во временную папку, сравнивает шаблоны с результатом `new`, компилирует оба проекта и проверяет, что финальная сборка отклоняет незаполненный шаблон.

Репозиторий публичный. Перед отправкой примеров в Issues или Pull Requests удалите ФИО, номера групп, подписи и другие персональные данные.
