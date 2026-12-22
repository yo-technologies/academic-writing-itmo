%% Сортировка по первому упоминанию. formatted содержит проверенную запись.
ENTRY { formatted url urldate } {} {}
FUNCTION {begin.bib} { "\begin{thebibliography}{999}" write$ newline$ }
FUNCTION {output.entry}
{ "\bibitem{" cite$ * "}" * write$ newline$
  formatted empty$
    { "Missing formatted for " cite$ * warning$ "\Draft{Библиографическая запись}" write$ }
    { formatted write$ }
  if$
  url empty$ 'skip$
    { "~--- URL: \url{" url * "}" * write$
      urldate empty$
        { "Missing urldate for " cite$ * warning$ " (\Draft{Дата обращения})." write$ }
        { " (дата обращения: " urldate * ")." * write$ }
      if$
    }
  if$
  newline$
}
FUNCTION {end.bib} { "\end{thebibliography}" write$ newline$ }
FUNCTION {misc} { output.entry }
FUNCTION {article} { output.entry }
FUNCTION {book} { output.entry }
FUNCTION {inproceedings} { output.entry }
FUNCTION {online} { output.entry }
FUNCTION {booklet} { output.entry }
FUNCTION {conference} { output.entry }
FUNCTION {inbook} { output.entry }
FUNCTION {incollection} { output.entry }
FUNCTION {manual} { output.entry }
FUNCTION {mastersthesis} { output.entry }
FUNCTION {phdthesis} { output.entry }
FUNCTION {proceedings} { output.entry }
FUNCTION {techreport} { output.entry }
FUNCTION {unpublished} { output.entry }
FUNCTION {report} { output.entry }
FUNCTION {thesis} { output.entry }
FUNCTION {software} { output.entry }
FUNCTION {dataset} { output.entry }
FUNCTION {standard} { output.entry }
FUNCTION {electronic} { output.entry }
FUNCTION {default.type} { output.entry }
READ
EXECUTE {begin.bib}
ITERATE {output.entry}
EXECUTE {end.bib}
