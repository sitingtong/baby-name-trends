from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parent
d = pd.read_csv(ROOT / "data/england_wales_names.csv")
assert d.shape == (349987, 5) and not d.isna().any().any() and not d.duplicated().any()
assert (d.Name == "[x]").sum() == 3
for folder in ("results", "figures"):
    (ROOT / folder).mkdir(exist_ok=True)
colors = {"Boy": "#33677f", "Girl": "#b36c45"}
labels = {"Boy": "Boys", "Girl": "Girls"}
bin_labels = ["3–5", "6–10", "11–20", "21–50", "51–100", "101–500", "501–1,000", ">1,000"]
d["bin"] = pd.cut(d.Number, [2,5,10,20,50,100,500,1000,np.inf], labels=bin_labels)
bins = d.groupby(["Sex", "bin"], observed=False).size().rename("n").reset_index()
bins["percent"] = 100*bins.n/bins.groupby("Sex").n.transform("sum")
raw = d.groupby(["Year", "Sex"]).Number.agg(median="median", p95=lambda x:x.quantile(.95)).reset_index()
pooled = d.groupby("Year").Number.agg(median="median", p95=lambda x:x.quantile(.95)).reset_index()
valid = d[d.Name != "[x]"].copy()
valid["share"] = 1000*valid.Number/valid.groupby(["Year","Sex"]).Number.transform("sum")
shares = valid.groupby(["Year","Sex"]).agg(p95_per_1000=("share",lambda x:x.quantile(.95)),top10_pct=("Number",lambda x:100*x.nlargest(10).sum()/x.sum()),published_births=("Number","sum")).reset_index()
for name,t in [("count_bins",bins),("raw_quantiles",raw),("pooled_quantiles",pooled),("normalized",shares)]:
    t.to_csv(ROOT / "results" / (name+".csv"), index=False)
assert np.isclose(raw.query("Year == 1996 and Sex == 'Boy'").p95.iloc[0],174.7)
assert np.isclose(pooled.query("Year == 2024").p95.iloc[0],123)
figs=[]
f=go.Figure()
for sex in colors:
    z=bins[bins.Sex==sex]; f.add_bar(x=bin_labels,y=z.percent.tolist(),name=labels[sex],marker_color=colors[sex],hovertemplate="%{x} babies: %{y:.1f}%<extra></extra>")
f.update_layout(barmode="group",yaxis_title="% of records within sex",xaxis_title="Babies per published name record"); figs.append(f)
fig,ax=plt.subplots(figsize=(9,4.5)); xx=np.arange(len(bin_labels))
for i,sex in enumerate(colors):
    z=bins[bins.Sex==sex]; ax.bar(xx+(i-.5)*.38,z.percent,.38,label=labels[sex],color=colors[sex])
ax.set(xticks=xx,xticklabels=bin_labels,ylabel="% of records within sex",xlabel="Babies per published name record"); ax.tick_params(axis="x",rotation=25); ax.legend(frameon=False); fig.tight_layout(); fig.savefig(ROOT/"figures/distribution_by_sex.png",dpi=160); plt.close(fig)
f=make_subplots(rows=2,cols=1,subplot_titles=["Median","95th percentile"],shared_xaxes=True)
fig,axs=plt.subplots(2,1,figsize=(9,6),sharex=True)
for i,metric in enumerate(["median","p95"]):
    for sex in colors:
        z=raw[raw.Sex==sex]; f.add_scatter(x=z.Year.tolist(),y=z[metric].tolist(),name=labels[sex],mode="lines+markers",line=dict(color=colors[sex]),legendgroup=sex,showlegend=i==0,row=i+1,col=1); axs[i].plot(z.Year,z[metric],color=colors[sex],label=labels[sex]);
    axs[i].set_ylabel(["Median (babies)","95th percentile (babies)"][i]); f.update_yaxes(title_text="Babies",row=i+1,col=1)
axs[0].legend(frameon=False); axs[1].set_xlabel("Year"); fig.tight_layout(); fig.savefig(ROOT/"figures/raw_trends_by_sex.png",dpi=160);plt.close(fig); f.update_layout(height=580); figs.append(f)
f=make_subplots(rows=2,cols=1,subplot_titles=["95th percentile of normalized counts","Share of the ten most frequent names"],shared_xaxes=True)
fig,axs=plt.subplots(2,1,figsize=(9,6),sharex=True)
for i,metric in enumerate(["p95_per_1000","top10_pct"]):
    for sex in colors:
        z=shares[shares.Sex==sex]; f.add_scatter(x=z.Year.tolist(),y=z[metric].tolist(),name=labels[sex],mode="lines+markers",line=dict(color=colors[sex]),legendgroup=sex,showlegend=i==0,row=i+1,col=1); axs[i].plot(z.Year,z[metric],color=colors[sex],label=labels[sex]);
    axs[i].set_ylabel(["Per 1,000 published births","Top 10 share (%)"][i]); f.update_yaxes(title_text=["Per 1,000","Percent"][i],row=i+1,col=1)
axs[0].legend(frameon=False); axs[1].set_xlabel("Year"); fig.tight_layout();fig.savefig(ROOT/"figures/normalized_trends.png",dpi=160);plt.close(fig);f.update_layout(height=580);figs.append(f)
sections=[("1. Distribution by sex", "The bars show the fraction of published name records in each count range, separately for boys and girls. The denominator is the number of records within each sex, not births."),("2. Raw counts over time", "Annual medians and 95th percentiles are calculated separately by sex. The upper tail falls at the endpoints for both groups."),("3. Adjusting for the published birth-count denominator", "For each year and sex, divide each named record's count by the sum of named published counts; exclude three [x] placeholders. The normalized 95th percentile and the top-ten share both decline at the endpoints. Neither denominator includes suppressed rare names.")]
html="""<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'><title>Baby name trends | Siting Tong</title><style>body{font:17px/1.65 system-ui,sans-serif;color:#203040;margin:0;background:#f5f7fa}main{max-width:940px;margin:auto;padding:36px 24px;background:white}h1{line-height:1.15;font-size:2.3rem}h2{margin-top:2rem;border-top:1px solid #d9e1e9;padding-top:1.2rem}small{color:#526272}a{color:#245f85}table{border-collapse:collapse;width:100%}td,th{padding:8px;border-bottom:1px solid #ddd;text-align:left}</style></head><body><main><small>SITING TONG · DATA SCIENCE · 1996–2024</small><h1>How baby-name popularity changed in England and Wales</h1><p>349,987 published name-year-sex records. This portfolio extension revisits the original DS 3100 analysis with sex-specific distributions and normalized counts.</p>"""
for i,(f,(title,desc)) in enumerate(zip(figs,sections)):
    f.update_layout(template="plotly_white",margin=dict(l=60,r=20,t=50,b=60),legend=dict(orientation="h",y=1.12))
    html+=f"<h2>{title}</h2><p>{desc}</p>"+f.to_html(full_html=False,include_plotlyjs=(i==0),config={"responsive":True,"displaylogo":False})
html+="<h2>Endpoint comparison</h2>"+shares[shares.Year.isin([1996,2024])][["Year","Sex","p95_per_1000","top10_pct"]].round(3).to_html(index=False,border=0)+"<h2>Limitations and source</h2><p>Names given to two or fewer babies are suppressed; normalized results describe named published counts, not all births. This is descriptive analysis, not an explanation of why naming patterns changed. Original source: <a href='https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/livebirths/datasets/babynamesinenglandandwalesfrom1996'>ONS</a>, curated by <a href='https://github.com/rfordatascience/tidytuesday/tree/main/data/2026/2026-06-16'>TidyTuesday</a>.</p><p>The original R analysis was a Fall 2026 course project. The later portfolio extension, Python rendering, and documentation were prepared with AI assistance and require author review before publication.</p></main></body></html>"
(ROOT/"index.html").write_text(html,encoding="utf-8")
