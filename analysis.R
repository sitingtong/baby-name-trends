# Portfolio extension; run from repository root.
library(tidyverse)
d <- read_csv("data/england_wales_names.csv", show_col_types = FALSE)
stopifnot(nrow(d) == 349987, !anyNA(d), !anyDuplicated(d), sum(d$Name == "[x]") == 3)
dir.create("results", showWarnings = FALSE)
# Original raw summaries retain the three placeholder rows for comparability.
sex_summary <- d |> group_by(Sex) |> summarize(n = n(), median = median(Number), p90 = quantile(Number, .9), p95 = quantile(Number, .95), .groups = "drop")
raw <- d |> group_by(Year, Sex) |> summarize(median = median(Number), p95 = quantile(Number, .95), .groups = "drop")
# Exclude unnamed placeholders from both numerator and denominator.
shares <- d |> filter(Name != "[x]") |> group_by(Year, Sex) |> mutate(share = 1000 * Number / sum(Number)) |> summarize(p95_per_1000 = quantile(share, .95), top10_pct = 100 * sum(head(sort(Number, decreasing = TRUE), 10)) / sum(Number), published_births = sum(Number), .groups = "drop")
bins <- d |> mutate(bin = cut(Number, c(2,5,10,20,50,100,500,1000,Inf), include.lowest = TRUE)) |> count(Sex, bin, .drop = FALSE) |> group_by(Sex) |> mutate(percent = 100*n/sum(n)) |> ungroup()
write_csv(sex_summary, "results/sex_summary_r.csv")
write_csv(raw, "results/raw_quantiles_r.csv")
write_csv(shares, "results/normalized_r.csv")
write_csv(bins, "results/count_bins_r.csv")
print(shares |> filter(Year %in% c(1996, 2024)))
