"""Which contacts and channels convert in a real bank telemarketing campaign?"""
from pathlib import Path
import pandas as pd
from pptx import Presentation

df = pd.read_csv("data/bank.csv", sep=";")
df["won"] = df["y"].eq("yes")
df["Contact attempts"] = pd.cut(df["campaign"], [0, 1, 2, 3, 5, 100], labels=["1", "2", "3", "4-5", "6+"])
df["Age group"] = pd.cut(df["age"], [0, 29, 44, 59, 120], labels=["Under 30", "30-44", "45-59", "60+"])
VIEWS = {"contact": "Contact channel", "poutcome": "Previous campaign outcome", "Contact attempts": "Contact attempts",
         "Age group": "Age group", "job": "Job", "month": "Month"}
base = df["won"].mean()

def table(col):
    return df.groupby(col, observed=True)["won"].agg(["mean", "count"]).sort_values("mean", ascending=False)

tables = {label: table(col) for col, label in VIEWS.items()}
findings = [f"{label}: highest is '{t.index[0]}' at {t['mean'].iloc[0]:.1%} (n={t['count'].iloc[0]:,}); "
            f"lowest is '{t.index[-1]}' at {t['mean'].iloc[-1]:.1%} (n={t['count'].iloc[-1]:,})."
            for label, t in tables.items()]
summary = f"{len(df):,} contacts, {df['won'].sum():,} subscriptions, {base:.1%} overall conversion"
credit = "Data: UCI Bank Marketing (Moro, Cortez and Rita, 2014), CC BY 4.0"

def bars(t):
    top = t["mean"].max()
    return "".join(f'<div class="row"><span>{k}</span><div><i style="width:{r["mean"] / top * 100:.1f}%"></i></div>'
                   f'<b>{r["mean"]:.1%}</b><small>n={int(r["count"]):,}</small></div>' for k, r in t.iterrows())

Path("docs/index.html").write_text(f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Bank Campaign Analysis</title>
<style>body{{font-family:system-ui;max-width:960px;margin:24px auto;padding:0 16px;background:#f5f6f8;color:#1c2430}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:12px}}section{{background:#fff;border-radius:10px;padding:14px}}
.row{{display:grid;grid-template-columns:90px 1fr 48px 58px;gap:6px;margin:6px 0;font-size:12px}}.row i{{display:block;height:13px;background:#2f6f5e;border-radius:3px}}</style>
<h1>Bank Campaign Analysis</h1><p>{summary}</p><div class="grid">{"".join(f"<section><h3>{n}: conversion rate</h3>{bars(t)}</section>" for n, t in tables.items())}</div>
<p>{credit}. These are associations, not proof of cause.</p></html>""", encoding="utf-8")

deck = Presentation()
slides = [("Campaign overview", [summary, "Question: whom should the next campaign contact, and how?", credit])]
slides += [(label, [f"{k}: {r['mean']:.1%} (n={int(r['count']):,})" for k, r in t.head(6).iterrows()])
           for label, t in tables.items()]
slides.append(("What to test next", [
    "Prioritise people who responded to an earlier campaign",
    "Compare mobile and landline contact in a controlled test",
    "Test a limit on repeat calls",
    "Check month effects before shifting timing: the economy also changed"]))
for title, lines in slides:
    s = deck.slides.add_slide(deck.slide_layouts[1])
    s.shapes.title.text = title
    s.placeholders[1].text = "\n".join(lines)
deck.save("reports/campaign_review.pptx")
Path("reports/findings.md").write_text(f"# Findings\n\n{summary}\n\n" + "\n".join(f"- {f}" for f in findings) + f"\n\n{credit}\n", encoding="utf-8")
print(summary, *findings, sep="\n")
