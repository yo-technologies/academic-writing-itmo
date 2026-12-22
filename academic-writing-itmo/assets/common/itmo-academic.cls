\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{itmo-academic}[2026/12/23 ITMO research report and thesis]
% Студенческий шаблон 1.0, компилятор XeLaTeX.
\LoadClass[a4paper,14pt]{extarticle}
\RequirePackage{fontspec}
\newif\ifitmodraftfont
\IfFontExistsTF{Times New Roman}{\setmainfont{Times New Roman}}{%
  \itmodraftfonttrue
  \typeout{ITMO-FONT-FALLBACK}
  \IfFontExistsTF{Liberation Serif}{\setmainfont{Liberation Serif}}{%
  \IfFontExistsTF{PT Serif}{\setmainfont{PT Serif}}{%
  \IfFontExistsTF{Noto Serif}{\setmainfont{Noto Serif}}{%
  \IfFontExistsTF{DejaVu Serif}{\setmainfont{DejaVu Serif}}{%
  \IfFontExistsTF{CMU Serif}{\setmainfont{CMU Serif}}{%
    \ClassError{itmo-academic}{No Cyrillic text font found}{Install Times New Roman and run XeLaTeX.}%
  }}}}}}
\RequirePackage[english,russian]{babel}
\RequirePackage[left=30mm,right=15mm,top=20mm,bottom=20mm,footskip=10mm]{geometry}
\RequirePackage{amsmath,graphicx,pdfpages,float}
\RequirePackage{array,tabularx,longtable,makecell,multirow,ragged2e}
\RequirePackage{setspace,indentfirst,enumitem,titlesec,tocloft,caption,fancyhdr}
\RequirePackage{xurl}
\RequirePackage[unicode,hidelinks,bookmarksopen=true,linktoc=all]{hyperref}
\urlstyle{same}
\graphicspath{{figures/}}
\setlength{\parindent}{1.25cm}
\setlength{\parskip}{0pt}
\linespread{1.5}
\raggedbottom
\emergencystretch=2em
\widowpenalty=10000
\clubpenalty=10000
\setlist{nosep}
\setlist[itemize]{label=--}
\setlist[enumerate]{label=\arabic*)}
\pagestyle{fancy}
\fancyhf{}
\ifitmodraftfont
  \fancyhead[C]{\footnotesize ЧЕРНОВИК — отсутствует Times New Roman}
\fi
\fancyfoot[C]{\normalfont\normalsize\thepage}
\renewcommand{\headrulewidth}{0pt}
\setlength{\headheight}{18pt}
% Разрыв перед главой выполняется до создания ссылки hyperref.
\newcommand{\Chapter}[1]{\clearpage\section{#1}}
\newcommand{\headingface}{\normalfont\normalsize\bfseries
  \hyphenpenalty=10000\exhyphenpenalty=10000\rightskip=0pt plus 1fil\relax}
\titleformat{\section}[hang]{\headingface}{\thesection}{.65em}{\MakeUppercase}
\titleformat{\subsection}[hang]{\headingface}{\thesubsection}{.65em}{}
\titleformat{\subsubsection}[hang]{\headingface}{\thesubsubsection}{.65em}{}
\titlespacing{\section}{\parindent}{0pt}{0pt}
\titlespacing{\subsection}{\parindent}{.4\baselineskip}{0pt}
\titlespacing{\subsubsection}{\parindent}{.3\baselineskip}{0pt}
\newcommand{\centerheading}[1]{%
  {\centering\bfseries\hyphenpenalty=10000\exhyphenpenalty=10000 #1\par}\nobreak}
\newcommand{\Structural}[1]{%
  \clearpage\phantomsection\addcontentsline{toc}{section}{#1}\centerheading{#1}}
\newcommand{\intro}{\Structural{ВВЕДЕНИЕ}}
\newcommand{\conclusions}{\Structural{ЗАКЛЮЧЕНИЕ}}
\newcommand{\abbreviations}{\Structural{СПИСОК СОКРАЩЕНИЙ И УСЛОВНЫХ ОБОЗНАЧЕНИЙ}}
\newcommand{\definitions}{\Structural{ТЕРМИНЫ И ОПРЕДЕЛЕНИЯ}}
\newcommand{\WorkContents}{%
  \clearpage\pdfbookmark[1]{СОДЕРЖАНИЕ}{itmo.contents}%
  \centerheading{СОДЕРЖАНИЕ}\@starttoc{toc}\clearpage}
\AtBeginDocument{\let\tableofcontents\WorkContents}
\renewcommand{\cftsecfont}{\normalfont}
\renewcommand{\cftsecpagefont}{\normalfont}
\renewcommand{\cftsecleader}{\cftdotfill{\cftdotsep}}
\setlength{\cftbeforesecskip}{0pt}
\setlength{\cftbeforesubsecskip}{0pt}
\setlength{\cftbeforesubsubsecskip}{0pt}
\setlength{\cftsubsubsecnumwidth}{4em}
\captionsetup{labelsep=endash,singlelinecheck=false,font={normalfont,normalsize,stretch=1}}
\captionsetup[figure]{name=Рисунок,position=bottom,justification=centering}
\captionsetup[table]{name=Таблица,position=top,justification=raggedright}
\setlength{\LTcapwidth}{\textwidth}
\newcolumntype{Y}{>{\RaggedRight\arraybackslash}X}
\newcolumntype{C}[1]{>{\centering\arraybackslash}m{#1}}
\newcolumntype{L}[1]{>{\RaggedRight\arraybackslash}m{#1}}
\setlength{\tabcolsep}{4pt}
\renewcommand{\arraystretch}{1.18}
\AtBeginDocument{%
  \setlength{\abovedisplayskip}{\baselineskip}%
  \setlength{\belowdisplayskip}{\baselineskip}%
  \setlength{\abovedisplayshortskip}{\baselineskip}%
  \setlength{\belowdisplayshortskip}{\baselineskip}}
% Одна нумерация для ручного списка и BibTeX.
\renewcommand{\@biblabel}[1]{#1.}
\renewenvironment{thebibliography}[1]{%
  \Structural{СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ}%
  \list{\@biblabel{\@arabic\c@enumiv}}{%
    \settowidth\labelwidth{\@biblabel{#1}}\labelsep=.5em
    \leftmargin=0pt\itemindent=\dimexpr1.25cm+\labelwidth+\labelsep\relax
    \itemsep=0pt\parsep=0pt\topsep=0pt\usecounter{enumiv}%
    \let\p@enumiv\@empty\renewcommand\theenumiv{\@arabic\c@enumiv}%
    \renewcommand\makelabel[1]{##1\hfil}}%
  \sloppy\clubpenalty4000\widowpenalty4000}{\endlist}
\newcounter{itmoapp}
\renewcommand{\theitmoapp}{\ifcase\value{itmoapp}\or А\or Б\or В\or Г\or Д\or Е%
  \or Ж\or И\or К\or Л\or М\or Н\or П\or Р\or С\or Т\or У\or Ф\or Х\or Ц%
  \or Ш\or Щ\or Э\or Ю\or Я\else\@ctrerr\fi}
\newcommand{\WorkAppendix}[2]{%
  \clearpage\refstepcounter{itmoapp}\label{#1}%
  \addcontentsline{toc}{section}{ПРИЛОЖЕНИЕ \theitmoapp\space #2}%
  \centerheading{ПРИЛОЖЕНИЕ \theitmoapp}\centerheading{#2}}
% Маркеры видны в черновике и регистрируются в журнале только при выполнении.
\DeclareRobustCommand{\Draft}[1]{\typeout{ITMO-DRAFT line \the\inputlineno}[#1]}
