# Reports

| File | Purpose |
| --- | --- |
| Final_Report.tex | LaTeX source of the final report (Overleaf-ready) |
| generate_report.py | ReportLab variant generating `Final_Report.pdf` |
| generate_presentation.py | Builds `Bluestock_MF_Presentation.pptx` (12 slides) |
| benchmark_chart.png | Day 4 top-5 funds vs Nifty 50/100 comparison |
| charts/ | Exported Day 3 EDA charts (PNG + Plotly HTML) |
| data_dictionary.md | Column-level dictionary for all datasets |
| query_results.txt | Results of the 10 SQL queries |

Build: `pdflatex Final_Report.tex` (×2) or `python generate_report.py`; `python generate_presentation.py`.