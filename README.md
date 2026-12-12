# Baby Name Trends in England and Wales (1996–2024)

Siting Tong | Vanderbilt University | DS 3100, Fall 2026

How did the distribution of babies per published name change across years, and did the changes differ by sex? The dataset contains 349,987 name-year-sex records from ONS, curated by TidyTuesday.

## Findings

| Measure | 1996 | 2024 |
| --- | ---: | ---: |
| Pooled median (babies) | 6 | 6 |
| Pooled 95th percentile (babies) | 166 | 123 |
| Boys' 95th percentile (babies) | 174.7 | 131.5 |
| Girls' 95th percentile (babies) | 158 | 113 |
| Boys' normalized 95th percentile (per 1,000) | 0.548 | 0.474 |
| Girls' normalized 95th percentile (per 1,000) | 0.534 | 0.438 |
| Boys' top-ten share | 25.14% | 12.31% |
| Girls' top-ten share | 20.64% | 8.01% |

The distribution is right-skewed. The typical pooled count remains unchanged at the endpoints, while the upper tail declines for both sexes. The decline also appears after normalizing by the sum of named published counts within each year and sex. The top-ten share provides a separate measure of concentration among those published counts.

![Count distribution by sex](figures/distribution_by_sex.png)

![Annual raw quantiles by sex](figures/raw_trends_by_sex.png)

![Normalized upper tail and top-ten share](figures/normalized_trends.png)

## Interactive report
Open `index.html` in a browser. It is a self-contained portfolio extension, not the original course website. Once public, GitHub Pages can serve it from the main branch root.

## Reproduce
Download the CSV as described in [data/README.md](data/README.md). The original R Markdown files are preserved in `reports/` for provenance. Run `Rscript analysis.R` from the repository root to calculate the extension in R (requires tidyverse). The R script has not been executed in the packaging environment. The independently executed Python implementation creates the shipped figures, tables, and HTML:

```bash
python -m pip install -r requirements.txt
python build_portfolio.py
```

Original raw results retain three `[x]` records for comparability. The new normalized and top-ten analyses exclude those unnamed records from both numerator and denominator. Names given to two or fewer babies are suppressed, so the denominator is **not all births**. This analysis is descriptive and does not identify causes of naming changes.

## Project context
The original course project used R, tidyverse, ggplot2 and Plotly. The December 2026 portfolio extension responds to feedback about overlapping pooled figures and an analysis that could be performed with the existing data. The original Rmd disclosures are retained. AI assisted the new R/Python code, calculations, figures and documentation. The author should review and rerun the revised analysis before presenting it as their work. Course publication permission should be confirmed before making this repository public. No grading comments, course instructions or raw CSV are included.
