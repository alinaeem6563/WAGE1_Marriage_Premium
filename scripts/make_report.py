"""Build report/WAGE1_Marriage_Premium_Report.pdf from outputs/key_results.json.
Every number comes from the notebook's real output. Usage (from project folder):
    py scripts/make_report.py [--author "Your Name"]
"""
import argparse, json, sys
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, Image, PageBreak, KeepTogether)
# Register Calibri fonts
pdfmetrics.registerFont(
    TTFont("Calibri", r"C:\Windows\Fonts\calibri.ttf")
)

pdfmetrics.registerFont(
    TTFont("Calibri-Bold", r"C:\Windows\Fonts\calibrib.ttf")
)

pdfmetrics.registerFont(
    TTFont("Calibri-Italic", r"C:\Windows\Fonts\calibrii.ttf")
)

pdfmetrics.registerFont(
    TTFont("Calibri-BoldItalic", r"C:\Windows\Fonts\calibriz.ttf")
)

# Register font family
pdfmetrics.registerFontFamily(
    "Calibri",
    normal="Calibri",
    bold="Calibri-Bold",
    italic="Calibri-Italic",
    boldItalic="Calibri-BoldItalic"
)

ap = argparse.ArgumentParser()
ap.add_argument("--author", default="Ali Naeem")
args = ap.parse_args()

ROOT = Path(__file__).resolve().parent.parent
KR = ROOT / "outputs" / "key_results.json"
PLOT = ROOT / "outputs" / "wage_scatter_plot.png"
if not KR.exists() or not PLOT.exists():
    sys.exit("Run the notebook first: outputs/key_results.json and wage_scatter_plot.png are missing.")
R = json.load(open(KR, encoding="utf-8"))
m, h = R["mmale"], R["mmale_hc3"]
cnt = R["group_counts"]
ls = {r["group"]: r for r in R["line_summary"]}

def f(x, d=4): return f"{x:.{d}f}"
def pf(p): return "< 0.001" if p < 0.001 else f"{p:.3f}"

# ---- evidence-driven wording ----
alpha = 0.05
positive = m["coef"] > 0
supported = positive and m["p_one_sided"] < alpha
robust_supported = (h["t"] > 0) and h["p_one_sided"] < alpha
if supported:
    verdict = "support"
    concl = ("provide statistical evidence of a positive marriage-associated wage premium for men, "
             "conditional on education, experience and tenure")
elif positive:
    verdict = "do not provide sufficient evidence of"
    concl = ("show a positive but statistically insufficient difference, so a positive marriage-associated "
             "wage premium cannot be concluded at the 5% level")
else:
    verdict = "do not support"
    concl = ("show a negative estimated difference, so they do not support a positive marriage-associated "
             "wage premium for men")
same = supported == robust_supported
robust_txt = (f"With HC3 heteroskedasticity-robust standard errors the standard error is {f(h['se'])}, the "
              f"two-sided p-value is {pf(h['p_two_sided'])} and the one-sided p-value is {pf(h['p_one_sided'])}; "
              + ("the conclusion is unchanged." if same else
                 "this changes the conclusion at the 5% level, so the result should be read with caution."))

lo_g = min(ls.values(), key=lambda r: r["fitted_lwage_at_12"])["group"]
hi_g = max(ls.values(), key=lambda r: r["fitted_lwage_at_12"])["group"]
slopes = {k: v["slope"] for k, v in ls.items()}
all_up = all(s > 0 for s in slopes.values())
steep = max(slopes, key=slopes.get); flat = min(slopes, key=slopes.get)

# ---- styles ----
ss = getSampleStyleSheet()
body = ParagraphStyle("b", parent=ss["Normal"], fontName="Calibri", fontSize=11, leading=14.5,
                      alignment=TA_JUSTIFY, spaceAfter=7)
h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Calibri-Bold", fontSize=14, spaceBefore=8, spaceAfter=6)
title = ParagraphStyle("t", parent=ss["Title"], fontName="Calibri-Bold", fontSize=18, leading=22, spaceAfter=4)
sub = ParagraphStyle("s", parent=ss["Normal"], fontName="Calibri-Italic", fontSize=10.5, alignment=1, spaceAfter=10)
cap = ParagraphStyle("c", parent=ss["Normal"], fontName="Calibri-Italic", fontSize=9.5, leading=12, spaceAfter=8)
cell = ParagraphStyle("cell", parent=ss["Normal"], fontName="Calibri-Roman", fontSize=9.5, leading=11)

def tbl(data, widths, header=True):
    t = Table(data, colWidths=widths, repeatRows=1)
    st = [("FONT", (0, 0), (-1, -1), "Calibri", 9.5),
          ("ALIGN", (1, 0), (-1, -1), "CENTER"),
          ("LINEABOVE", (0, 0), (-1, 0), 1, colors.black),
          ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black),
          ("LINEBELOW", (0, -1), (-1, -1), 1, colors.black),
          ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]
    if header: st.append(("FONT", (0, 0), (-1, 0), "Calibri-Bold", 9.5))
    t.setStyle(TableStyle(st)); return t

S = []
S.append(Paragraph("Is There a Marriage Premium for Men?", title))
S.append(Paragraph("Evidence from the WAGE1 Dataset" + (f" &mdash; {args.author}" if args.author else ""), sub))

# 1. Introduction
S.append(Paragraph("1. Introduction", h1))
S.append(Paragraph(
    "This report asks whether marriage is positively associated with wages for men when comparing men with the "
    "same years of education, potential work experience and job tenure. A <i>marriage premium</i> is a positive wage "
    "difference associated with being married rather than unmarried. Education, experience and tenure are natural "
    "controls because they are well-established determinants of productivity and pay, and they may also differ "
    "systematically between married and unmarried workers.", body))
S.append(Paragraph(
    f"The analysis uses the WAGE1 data set (Wooldridge), which contains {R['n_rows']} observations and "
    f"{R['n_vars_source']} variables on individual workers. The outcome is <i>lwage</i>, the natural logarithm of "
    "average hourly earnings. Because wages are measured in logs, a regression coefficient on an indicator "
    "variable approximates a proportional wage difference, and the exact percentage difference is "
    "100&times;(exp(coefficient) &minus; 1).", body))

# 2. Data & methodology
S.append(Paragraph("2. Data and Methodology", h1))
S.append(Paragraph(
    "Using the source indicators <i>female</i> and <i>married</i> (both coded 0/1), a categorical variable "
    "<i>marrstat</i> was created with four values: 1 = single females, 2 = single males, 3 = married females and "
    "4 = married males. Every observation was classified into exactly one group (counts below sum to "
    f"{sum(cnt.values())}). Note that <i>married</i> = 0 means &lsquo;not married&rsquo;; the assignment labels this "
    "group &lsquo;single&rsquo;, but it may include divorced, separated or widowed individuals.", body))
rows = [["marrstat", "Group", "Count", "Mean lwage", "Mean wage", "Mean educ"]]
for code_, g in enumerate(["Single females", "Single males", "Married females", "Married males"], 1):
    rows.append([str(code_), g, str(cnt[g]), f(ls[g]["mean_lwage"], 3), f(ls[g]["mean_wage"], 2), f(ls[g]["mean_educ"], 2)])
rows.append(["", "Total", str(sum(cnt.values())), "", "", ""])
S.append(tbl(rows, [1.6*cm, 4*cm, 2*cm, 2.8*cm, 2.8*cm, 2.6*cm]))
S.append(Paragraph("Table 1. Marital-status groups and sample statistics.", cap))
S.append(Paragraph(
    "Three indicator variables were then constructed: <i>mmale</i> (married male), <i>mfemale</i> (married female) "
    "and <i>sfemale</i> (single female). Single males are the omitted reference group (all three indicators equal "
    "zero), which avoids the dummy-variable trap. The required regression is:", body))
S.append(Paragraph("<i>lwage</i> = a + a<sub>1</sub>&middot;sfemale + a<sub>2</sub>&middot;mfemale + "
                   "a<sub>3</sub>&middot;mmale + b<sub>1</sub>&middot;educ + b<sub>2</sub>&middot;exper + "
                   "b<sub>3</sub>&middot;tenure + u", ParagraphStyle("eq", parent=body, alignment=1, fontName="Times-Roman")))
S.append(Paragraph(
    "The coefficient a<sub>3</sub> is the log-wage difference between married men and single men with equal "
    "education, experience and tenure. The model is estimated by OLS with an intercept and no interaction terms, so "
    "the slopes on education, experience and tenure are assumed equal across the four groups. The directional "
    "hypothesis is H<sub>0</sub>: a<sub>3</sub> &le; 0 against H<sub>1</sub>: a<sub>3</sub> &gt; 0, tested at the "
    "5% level using a one-sided p-value.", body))

# 3. Results
S.append(PageBreak())
S.append(Paragraph("3. Results", h1))
S.append(Paragraph("3.1 Education and log wages by group", ParagraphStyle("h2", parent=h1, fontSize=12)))
S.append(Image(str(PLOT), width=15.5*cm, height=15.5*cm * 6.5/11))
S.append(Paragraph("Figure 1. Education and log hourly wages by marital status, with a separate fitted "
                   "regression line (lwage on educ only) for each group.", cap))
S.append(Paragraph(
    ("All four fitted lines slope upward" if all_up else "Not all fitted lines slope upward") +
    f", with slopes ranging from {f(slopes[flat])} ({flat.lower()}) to {f(slopes[steep])} ({steep.lower()}). "
    f"At 12 years of education the fitted log wage is highest for {hi_g.lower()} "
    f"({f(ls[hi_g]['fitted_lwage_at_12'], 3)}) and lowest for {lo_g.lower()} "
    f"({f(ls[lo_g]['fitted_lwage_at_12'], 3)}). These are simple, unadjusted regressions on education only; they do "
    "not control for experience or tenure, and visual gaps between lines are not evidence of statistical significance.", body))

S.append(Paragraph("3.2 Multiple regression", ParagraphStyle("h2b", parent=h1, fontSize=12)))
lab = {"Intercept": "Intercept", "sfemale": "sfemale (a1)", "mfemale": "mfemale (a2)", "mmale": "mmale (a3)",
       "educ": "educ (b1)", "exper": "exper (b2)", "tenure": "tenure (b3)"}
rows = [["Variable", "Coef.", "Std. err.", "t", "P>|t|", "95% CI"]]
for r in R["coef_table"]:
    rows.append([lab.get(r["name"], r["name"]), f(r["coef"]), f(r["se"]), f(r["t"], 2), pf(r["p"]),
                 f"[{f(r['ci_low'])}, {f(r['ci_high'])}]"])
S.append(tbl(rows, [3.4*cm, 2.2*cm, 2.2*cm, 1.8*cm, 2*cm, 4.4*cm]))
S.append(Paragraph(f"Table 2. OLS estimates; dependent variable lwage; N = {R['n_obs_model']}; "
                   f"R<super>2</super> = {f(R['r_squared'])}; adjusted R<super>2</super> = {f(R['adj_r_squared'])}. "
                   "Reference group: single males.", cap))
S.append(Paragraph(
    f"The estimated coefficient on <i>mmale</i> is {f(m['coef'])} (standard error {f(m['se'])}, "
    f"t = {f(m['t'], 2)}), with a two-sided p-value of {pf(m['p_two_sided'])} and a one-sided p-value of "
    f"{pf(m['p_one_sided'])}. The 95% confidence interval is [{f(m['ci_low'])}, {f(m['ci_high'])}]. The exact "
    f"implied wage difference is 100&times;(exp({f(m['coef'])}) &minus; 1) = {m['pct_diff']:.2f}% "
    f"(95% CI: {m['pct_ci_low']:.2f}% to {m['pct_ci_high']:.2f}%). {robust_txt}", body))
a1 = next(r for r in R["coef_table"] if r["name"] == "sfemale")
a2 = next(r for r in R["coef_table"] if r["name"] == "mfemale")
S.append(Paragraph(
    f"For comparison, single females earn {100*(2.718281828459045**a1['coef']-1):.2f}% "
    f"(coef. {f(a1['coef'])}, p {pf(a1['p'])}) and married females "
    f"{100*(2.718281828459045**a2['coef']-1):.2f}% (coef. {f(a2['coef'])}, p {pf(a2['p'])}) relative to single men, "
    "holding education, experience and tenure fixed.", body))

# 4. Conclusion
S.append(Paragraph("4. Conclusion", h1))
S.append(Paragraph(
    "The objective of this study was to investigate whether married men earn higher wages than unmarried men with "
    f"the same education, potential work experience and job tenure. The WAGE1 data set contains {R['n_rows']} "
    "observations and 24 variables. Four marital-status categories were constructed and compared using a scatter "
    "plot of education against log hourly wages. The multiple regression included sfemale, mfemale and mmale, with "
    "single males as the omitted reference group, and education, experience and tenure as controls.", body))
S.append(Paragraph(
    f"The estimated mmale coefficient was {f(m['coef'])}, with a one-sided p-value of {pf(m['p_one_sided'])} "
    f"(two-sided {pf(m['p_two_sided'])}). The implied percentage wage difference was {m['pct_diff']:.2f}%. "
    f"These results {verdict} a positive marriage-associated wage premium for men; formally, they {concl}.", body))
S.append(Paragraph(
    "The model identifies an association, not a causal effect. Unobserved factors (for example ability, "
    "motivation, labour-market attachment or employer selection) may affect both the probability of being married "
    "and wages, so omitted-variable bias is possible. The data are historical (WAGE1 is drawn from a past US "
    "survey), so the results may not describe current labour markets. The &lsquo;single&rsquo; group is strictly "
    "&lsquo;not married&rsquo;, the model imposes equal education, experience and tenure slopes across groups, "
    "and the required specification omits squared experience and tenure terms, which could matter for functional form.", body))

doc = SimpleDocTemplate(str(ROOT / "report" / "WAGE1_Marriage_Premium_Report.pdf"), pagesize=A4,
                        leftMargin=2.3*cm, rightMargin=2.3*cm, topMargin=2*cm, bottomMargin=2*cm,
                        title="Is There a Marriage Premium for Men? Evidence from WAGE1")
doc.build(S)

from pypdf import PdfReader
n = len(PdfReader(str(ROOT / "report" / "WAGE1_Marriage_Premium_Report.pdf")).pages)
print(f"Report written ({n} pages).")
if not 2 <= n <= 5:
    print("WARNING: assignment requires 2-5 pages.")
