# -*- coding: utf-8 -*-
"""
Türkiye Üniversiteleri Veri Analizi ve İnteraktif Görselleştirme Kodu
13 sorunun tamamı için istatistiksel analiz, Plotly grafikleri ve tek dosya HTML raporu üretir.
"""

import os
import html
import numpy as np
import pandas as pd
from scipy import stats
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# =============================================================================
# 1. VERİ YÜKLEME VE ORTAK AYARLAR
# =============================================================================
DATA_DIR = "/home/ubuntu/Uploads"
OUTPUT_HTML = "/home/ubuntu/universite_analiz_raporu.html"

u = pd.read_csv(os.path.join(DATA_DIR, "universiteler.csv"))
p = pd.read_csv(os.path.join(DATA_DIR, "programlar.csv"))
y = pd.read_csv(os.path.join(DATA_DIR, "yillik_yayin_atif.csv"))

# Türkiye üniversite programları alt kümesi
p_tr = p[p["ulke"] == "Türkiye"].copy()

# Tutarlı renk paleti
COLORS = {
    "Devlet": "#1D3557",
    "Vakıf": "#E76F51",
    "primary": "#264653",
    "secondary": "#2A9D8F",
    "accent": "#F4A261",
    "highlight": "#E63946",
    "muted": "#8D99AE",
    "bg": "#FFFFFF",
    "grid": "#E9ECEF",
}

TUR_COLOR_MAP = {"Devlet": COLORS["Devlet"], "Vakıf": COLORS["Vakıf"]}
PALETTE_MULTI = ["#1D3557", "#2A9D8F", "#457B9D", "#F4A261", "#6D597A", "#E63946"]

FONT_FAMILY = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"


def apply_base_layout(fig, title, height=500, xaxis_title=None, yaxis_title=None, **kwargs):
    """Tüm grafiklere tutarlı, sade ve okunaklı stil uygular."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=17, family=FONT_FAMILY, color="#1A202C"), x=0.01, xanchor="left"),
        font=dict(family=FONT_FAMILY, size=12, color="#2D3748"),
        plot_bgcolor=COLORS["bg"],
        paper_bgcolor=COLORS["bg"],
        height=height,
        margin=dict(l=60, r=40, t=70, b=60),
        hoverlabel=dict(bgcolor="white", font_size=12, font_family=FONT_FAMILY),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1.0),
        **kwargs,
    )
    if xaxis_title is not None:
        fig.update_xaxes(title_text=xaxis_title)
    if yaxis_title is not None:
        fig.update_yaxes(title_text=yaxis_title)
    fig.update_xaxes(showgrid=True, gridcolor=COLORS["grid"], zeroline=False, automargin=True)
    fig.update_yaxes(showgrid=True, gridcolor=COLORS["grid"], zeroline=False, automargin=True)
    return fig


def fmt_tr_int(val):
    return f"{int(round(val)):,}".replace(",", ".")


def fmt_tr_float(val, dec=2):
    return f"{val:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_p(pval):
    if pval < 0.0001:
        return "p < 0,0001"
    return f"p = {fmt_tr_float(pval, 4)}"


sections = []


def add_section(num, title, answer_html, fig, note_html=None):
    sections.append(
        {
            "num": num,
            "title": title,
            "answer_html": answer_html,
            "fig": fig,
            "note_html": note_html,
        }
    )


# =============================================================================
# SORU 1: En çok üniversitesi olan 10 il
# =============================================================================
u_il = u.dropna(subset=["il"]).copy()
q1_counts = (
    u_il.groupby(["il", "tur"])
    .size()
    .unstack(fill_value=0)
    .assign(toplam=lambda d: d.sum(axis=1))
    .sort_values("toplam", ascending=False)
)
q1_top10 = q1_counts.head(10).sort_values("toplam", ascending=True)
top10_share = q1_top10["toplam"].sum() / len(u_il) * 100
ist_total = int(q1_counts.loc["İstanbul", "toplam"])
ist_vakif = int(q1_counts.loc["İstanbul", "Vakıf"])
ank_total = int(q1_counts.loc["Ankara", "toplam"])
izm_total = int(q1_counts.loc["İzmir", "toplam"])

fig1 = go.Figure()
fig1.add_trace(
    go.Bar(
        y=q1_top10.index,
        x=q1_top10["Devlet"],
        name="Devlet",
        orientation="h",
        marker_color=COLORS["Devlet"],
        hovertemplate="<b>%{y}</b><br>Devlet: %{x}<extra></extra>",
    )
)
fig1.add_trace(
    go.Bar(
        y=q1_top10.index,
        x=q1_top10["Vakıf"],
        name="Vakıf",
        orientation="h",
        marker_color=COLORS["Vakıf"],
        text=q1_top10["toplam"],
        textposition="outside",
        texttemplate="<b>%{text}</b>",
        hovertemplate="<b>%{y}</b><br>Vakıf: %{x}<extra></extra>",
    )
)
apply_base_layout(
    fig1,
    "En Çok Üniversiteye Sahip 10 İl (Devlet ve Vakıf Dağılımı)",
    height=480,
    xaxis_title="Üniversite Sayısı",
    yaxis_title="İl",
    barmode="stack",
)
fig1.update_xaxes(range=[0, ist_total * 1.15])

ans1 = (
    f"Türkiye genelinde ili kayıtlı <b>{len(u_il)}</b> üniversitenin <b>%{fmt_tr_float(top10_share, 1)}</b>'i "
    f"({int(q1_top10['toplam'].sum())} üniversite) ilk 10 ilde toplanmaktadır. "
    f"<b>İstanbul ({ist_total})</b> açık ara liderdir ve bu yoğunluğun ana kaynağı <b>{ist_vakif} vakıf üniversitesi</b>dir. "
    f"İstanbul'u <b>Ankara ({ank_total})</b> ve <b>İzmir ({izm_total})</b> izlemektedir."
)
add_section(
    1,
    "En çok üniversitesi olan 10 il hangileri?",
    ans1,
    fig1,
    note_html="Not: Veri setinde il bilgisi eksik olan 1 kurum (Türk-Japon Bilim ve Teknoloji Üniversitesi) kapsam dışı bırakılmıştır.",
)

# =============================================================================
# SORU 2: Öğrenci sayıları dağılımı ve en büyük 3 üniversite
# =============================================================================
u_stu = u.dropna(subset=["ogrenci_toplam"]).copy()
u_stu["ogrenci_acikogretim"] = u_stu["ogrenci_acikogretim"].fillna(0)
u_stu["ogrenci_orgun_diger"] = u_stu["ogrenci_toplam"] - u_stu["ogrenci_acikogretim"]
u_stu["acikogretim_payi"] = u_stu["ogrenci_acikogretim"] / u_stu["ogrenci_toplam"] * 100

stu_med = u_stu["ogrenci_toplam"].median()
stu_mean = u_stu["ogrenci_toplam"].mean()
stu_q1 = u_stu["ogrenci_toplam"].quantile(0.25)
stu_q3 = u_stu["ogrenci_toplam"].quantile(0.75)

top10_stu = u_stu.nlargest(10, "ogrenci_toplam").sort_values("ogrenci_toplam", ascending=True)
top3_stu = u_stu.nlargest(3, "ogrenci_toplam")
u_stu_under100k = u_stu[u_stu["ogrenci_toplam"] < 100_000]

fig2 = make_subplots(
    rows=1,
    cols=2,
    subplot_titles=(
        "Öğrenci Sayısı Dağılımı (< 100.000 Öğrenci, n=198)",
        "En Büyük 10 Üniversite (İlk 3 Açıköğretim Etkisiyle Vurgulu)",
    ),
    horizontal_spacing=0.14,
    column_widths=[0.46, 0.54],
)

fig2.add_trace(
    go.Histogram(
        x=u_stu_under100k["ogrenci_toplam"],
        nbinsx=25,
        marker_color=COLORS["primary"],
        opacity=0.85,
        name="Üniversite Sayısı",
        showlegend=False,
        hovertemplate="Öğrenci Aralığı: %{x}<br>Üniversite Sayısı: %{y}<extra></extra>",
    ),
    row=1,
    col=1,
)
fig2.add_vline(
    x=stu_med,
    line_dash="dash",
    line_color=COLORS["highlight"],
    annotation_text=f"Medyan: {fmt_tr_int(stu_med)}",
    annotation_position="top right",
    row=1,
    col=1,
)

# Sağ panel: Örgün vs Açıköğretim stacked bar
short_names = (
    top10_stu["universite_adi"]
    .str.replace(" ÜNİVERSİTESİ", "", regex=False)
    .str.title()
)
bar_colors_orgun = [
    COLORS["Devlet"] if i >= 7 else COLORS["muted"] for i in range(len(top10_stu))
]
bar_colors_ao = [
    COLORS["highlight"] if i >= 7 else COLORS["accent"] for i in range(len(top10_stu))
]
labels_right = [
    f"<b>{fmt_tr_int(tot)}</b> (%{fmt_tr_float(ao_p, 0)} AÖF)"
    if ao_p > 5
    else f"{fmt_tr_int(tot)}"
    for tot, ao_p in zip(top10_stu["ogrenci_toplam"], top10_stu["acikogretim_payi"])
]

fig2.add_trace(
    go.Bar(
        y=short_names,
        x=top10_stu["ogrenci_orgun_diger"],
        name="Örgün / Diğer Öğrenci",
        orientation="h",
        marker_color=bar_colors_orgun,
        hovertemplate="<b>%{y}</b><br>Örgün/Diğer: %{x:,.0f}<extra></extra>",
    ),
    row=1,
    col=2,
)
fig2.add_trace(
    go.Bar(
        y=short_names,
        x=top10_stu["ogrenci_acikogretim"],
        name="Açıköğretim Öğrencisi",
        orientation="h",
        marker_color=bar_colors_ao,
        text=labels_right,
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Açıköğretim: %{x:,.0f}<extra></extra>",
    ),
    row=1,
    col=2,
)

apply_base_layout(
    fig2,
    "Üniversitelerde Öğrenci Sayısı Dağılımı ve En Büyük 3 Üniversitenin Ayrışması",
    height=520,
    barmode="stack",
)
fig2.update_xaxes(title_text="Toplam Öğrenci Sayısı", row=1, col=1)
fig2.update_yaxes(title_text="Üniversite Sayısı", row=1, col=1)
fig2.update_xaxes(title_text="Toplam Öğrenci Sayısı", range=[0, 1_850_000], row=1, col=2)
fig2.update_yaxes(title_text="", row=1, col=2)

t1, t2, t3 = top3_stu.iloc[0], top3_stu.iloc[1], top3_stu.iloc[2]
ans2 = (
    f"Üniversitelerin öğrenci sayıları <b>aşırı sağa çarpık</b> bir dağılım göstermektedir: "
    f"medyan <b>{fmt_tr_int(stu_med)}</b> (Çeyrekler arası aralık: {fmt_tr_int(stu_q1)}–{fmt_tr_int(stu_q3)}) iken, "
    f"ortalama <b>{fmt_tr_int(stu_mean)}</b>'dir. "
    f"En büyük 3 üniversite olan <b>Anadolu ({fmt_tr_int(t1['ogrenci_toplam'])})</b>, "
    f"<b>İstanbul ({fmt_tr_int(t2['ogrenci_toplam'])})</b> ve <b>Atatürk ({fmt_tr_int(t3['ogrenci_toplam'])})</b> "
    f"üniversitelerinin bu kadar büyük olmasının temel nedeni <b>açıköğretim fakülteleridir</b>: "
    f"toplam öğrencilerinin sırasıyla <b>%{fmt_tr_float(t1['acikogretim_payi'], 1)}</b>, "
    f"<b>%{fmt_tr_float(t2['acikogretim_payi'], 1)}</b> ve <b>%{fmt_tr_float(t3['acikogretim_payi'], 1)}</b>'i açıköğretim kapsamındadır."
)
add_section(
    2,
    "Öğrenci sayıları nasıl dağılıyor, en büyük üç üniversite neden bu kadar büyük?",
    ans2,
    fig2,
    note_html="Not: Sol panelde ana dağılımın okunabilirliğini korumak amacıyla açıköğretim ağırlıklı ilk 3 üniversite (>450 bin öğrenci) sağ panelde ayrıntılı olarak gösterilmiştir. Öğrenci verisi eksik 1 kurum hariç tutulmuştur.",
)

# =============================================================================
# SORU 3: Devlet vs Vakıf öğrenci ve atıf karşılaştırması
# =============================================================================
g_d_stu = u[u["tur"] == "Devlet"]["ogrenci_toplam"].dropna()
g_v_stu = u[u["tur"] == "Vakıf"]["ogrenci_toplam"].dropna()
_, p_mwu_stu = stats.mannwhitneyu(g_d_stu, g_v_stu, alternative="two-sided")

g_d_cit = u[u["tur"] == "Devlet"]["atif_sayisi"].dropna()
g_v_cit = u[u["tur"] == "Vakıf"]["atif_sayisi"].dropna()
_, p_mwu_cit = stats.mannwhitneyu(g_d_cit, g_v_cit, alternative="two-sided")

fig3 = make_subplots(
    rows=1,
    cols=2,
    subplot_titles=(
        f"Toplam Öğrenci Sayısı (Log Eksen, {fmt_p(p_mwu_stu)})",
        f"Toplam Atıf Sayısı (Log Eksen, {fmt_p(p_mwu_cit)})",
    ),
    horizontal_spacing=0.12,
)

for tur in ["Devlet", "Vakıf"]:
    sub = u[u["tur"] == tur]
    fig3.add_trace(
        go.Box(
            y=sub["ogrenci_toplam"],
            name=tur,
            marker_color=TUR_COLOR_MAP[tur],
            boxpoints="outliers",
            text=sub["universite_adi"],
            hovertemplate="<b>%{text}</b><br>Tür: " + tur + "<br>Öğrenci: %{y:,.0f}<extra></extra>",
            legendgroup=tur,
        ),
        row=1,
        col=1,
    )
    fig3.add_trace(
        go.Box(
            y=sub["atif_sayisi"],
            name=tur,
            marker_color=TUR_COLOR_MAP[tur],
            boxpoints="outliers",
            text=sub["universite_adi"],
            hovertemplate="<b>%{text}</b><br>Tür: " + tur + "<br>Atıf: %{y:,.0f}<extra></extra>",
            legendgroup=tur,
            showlegend=False,
        ),
        row=1,
        col=2,
    )

apply_base_layout(
    fig3,
    "Devlet ve Vakıf Üniversitelerinin Öğrenci ve Atıf Dağılımları",
    height=500,
)
fig3.update_yaxes(type="log", title_text="Öğrenci Sayısı (Log Ölçek)", row=1, col=1)
fig3.update_yaxes(type="log", title_text="Toplam Atıf Sayısı (Log Ölçek)", row=1, col=2)

ans3 = (
    f"Devlet üniversiteleri hem öğrenci hem atıf hacminde vakıf üniversitelerinden istatistiksel olarak anlamlı biçimde ayrışmaktadır "
    f"(Mann-Whitney U testi, her iki metrikte de <b>p < 0,0001</b>). "
    f"Devlet üniversitelerinde medyan öğrenci sayısı <b>{fmt_tr_int(g_d_stu.median())}</b> iken vakıf üniversitelerinde "
    f"<b>{fmt_tr_int(g_v_stu.median())}</b>'dir ({fmt_tr_float(g_d_stu.median()/g_v_stu.median(), 1)} kat). "
    f"Toplam atıf medyanında fark daha da belirgindir: devlet üniversiteleri <b>{fmt_tr_int(g_d_cit.median())}</b>, "
    f"vakıf üniversiteleri <b>{fmt_tr_int(g_v_cit.median())}</b> ({fmt_tr_float(g_d_cit.median()/g_v_cit.median(), 1)} kat). "
    f"Bununla birlikte devlet tarafındaki öğrenci farkının bir bölümü açıköğretim programlarından, atıf farkı ise daha köklü kuruluş geçmişi ve büyük kadrolardan kaynaklanmaktadır."
)
add_section(
    3,
    "Devlet ve vakıf üniversiteleri öğrenci ve atıf sayısında nasıl ayrışıyor?",
    ans3,
    fig3,
    note_html="Not: Aşırı çarpık dağılımlar nedeniyle dikey eksenler logaritmik ölçekte sunulmuş ve karşılaştırmalar medyan üzerinden yapılmıştır.",
)

# =============================================================================
# SORU 4 & SORU 6 İÇİN ORTAK VERİ: Standardize Taban Puan Endeksi
# =============================================================================
p4 = p_tr[(p_tr["duzey"] == "lisans") & (p_tr["en_kucuk_puan"].notna())].copy()
p4["puan_z"] = p4.groupby("puan_turu")["en_kucuk_puan"].transform(
    lambda s: (s - s.median()) / (1.4826 * (s - s.median()).abs().median())
)
uni_score = (
    p4.groupby("universite_id", as_index=False)["puan_z"]
    .median()
    .rename(columns={"puan_z": "taban_puan_endeksi"})
)
q46 = u.merge(uni_score, on="universite_id", how="left")
q46["ogretim_uyesi"] = q46["prof"] + q46["doc"] + q46["dr_ogr_uyesi"]
q46["atif_per_uyesi"] = q46["atif_sayisi"] / q46["ogretim_uyesi"]
q46["log10_atif"] = np.log10(q46["atif_sayisi"] + 1)
q46["log10_atif_per_uyesi"] = np.log10(q46["atif_per_uyesi"] + 1)

# =============================================================================
# SORU 4: Atıf sayısı ile taban puan ilişkisi (üniversite geneli)
# =============================================================================
sub4 = q46.dropna(subset=["log10_atif", "taban_puan_endeksi"]).copy()
slope4, intercept4, r4, p4_val, _ = stats.linregress(sub4["log10_atif"], sub4["taban_puan_endeksi"])
rho4, prho4 = stats.spearmanr(sub4["atif_sayisi"], sub4["taban_puan_endeksi"])

fig4 = go.Figure()
for tur in ["Devlet", "Vakıf"]:
    df_t = sub4[sub4["tur"] == tur]
    fig4.add_trace(
        go.Scatter(
            x=df_t["log10_atif"],
            y=df_t["taban_puan_endeksi"],
            mode="markers",
            name=tur,
            marker=dict(color=TUR_COLOR_MAP[tur], size=9, opacity=0.78, line=dict(width=0.8, color="white")),
            customdata=np.stack([df_t["universite_adi"], df_t["atif_sayisi"], df_t["il"].fillna("-")], axis=-1),
            hovertemplate=(
                "<b>%{customdata[0]}</b> (%{customdata[2]})<br>"
                "Tür: " + tur + "<br>"
                "Toplam Atıf: %{customdata[1]:,.0f}<br>"
                "log10(Atıf): %{x:.2f}<br>"
                "Taban Puan Endeksi (z): %{y:.2f}<extra></extra>"
            ),
        )
    )

x_line4 = np.linspace(sub4["log10_atif"].min(), sub4["log10_atif"].max(), 100)
fig4.add_trace(
    go.Scatter(
        x=x_line4,
        y=slope4 * x_line4 + intercept4,
        mode="lines",
        name=f"Genel OLS (r={fmt_tr_float(r4, 2)}, R²={fmt_tr_float(r4**2, 3)})",
        line=dict(color=COLORS["highlight"], width=2.5, dash="solid"),
    )
)

# Alt grup eğilim çizgileri (legend'dan açılabilir)
for tur in ["Devlet", "Vakıf"]:
    df_t = sub4[sub4["tur"] == tur]
    m_t, b_t, r_t, _, _ = stats.linregress(df_t["log10_atif"], df_t["taban_puan_endeksi"])
    xl = np.linspace(df_t["log10_atif"].min(), df_t["log10_atif"].max(), 50)
    fig4.add_trace(
        go.Scatter(
            x=xl,
            y=m_t * xl + b_t,
            mode="lines",
            name=f"{tur} OLS (r={fmt_tr_float(r_t, 2)})",
            line=dict(color=TUR_COLOR_MAP[tur], width=2, dash="dash"),
            visible="legendonly",
        )
    )

fig4.add_annotation(
    xref="paper",
    yref="paper",
    x=0.02,
    y=0.97,
    showarrow=False,
    align="left",
    bgcolor="rgba(255,255,255,0.92)",
    bordercolor=COLORS["grid"],
    borderwidth=1,
    text=(
        f"<b>Genel İstatistik (n = {len(sub4)})</b><br>"
        f"Pearson r (log10) = {fmt_tr_float(r4, 3)} ({fmt_p(p4_val)})<br>"
        f"R² = {fmt_tr_float(r4**2, 3)} | Spearman ρ = {fmt_tr_float(rho4, 3)} ({fmt_p(prho4)})"
    ),
)

apply_base_layout(
    fig4,
    "Toplam Atıf Sayısı (log10) ile Üniversite Geneli Taban Puan Endeksi İlişkisi",
    height=530,
    xaxis_title="log10(Toplam Atıf Sayısı + 1)",
    yaxis_title="Standardize Taban Puan Endeksi (Medyan z-skoru)",
)

ans4 = (
    f"Üniversite genelinde toplam atıf sayısı (log10 ölçeğinde) ile standardize taban puan endeksi arasında "
    f"<b>istatistiksel olarak anlamlı fakat zayıf</b> pozitif bir ilişki vardır "
    f"(<b>n = {len(sub4)}</b>, Pearson <b>r = {fmt_tr_float(r4, 3)}</b>, R² = {fmt_tr_float(r4**2, 3)}, {fmt_p(p4_val)}; "
    f"Spearman <b>ρ = {fmt_tr_float(rho4, 3)}</b>, {fmt_p(prho4)}). "
    f"Toplam atıf tek başına taban puan varyansının yalnızca <b>%{fmt_tr_float(r4**2 * 100, 1)}</b>'ini açıklamaktadır; "
    f"büyük kadrolu köklü devlet üniversiteleri yüksek toplam atıf üretirken, butik vakıf ve teknik üniversiteler daha düşük toplam atıfla yüksek taban puanlara ulaşabilmektedir."
)
add_section(
    4,
    "Ana soru: Atıf sayısı ile taban puan ilişkili mi? (üniversite geneli)",
    ans4,
    fig4,
    note_html="Not: Farklı puan türlerini (SAY, EA, SÖZ, DİL) adil biçimde birleştirmek için her lisans programının taban puanı kendi puan türü içinde medyan/MAD ile z-skoruna dönüştürülmüş, ardından üniversite medyanı alınmıştır. Grafikte lejanttan Devlet/Vakıf ayrı regresyon çizgileri açılabilir.",
)

# =============================================================================
# SORU 5: Aynı bölümde (Bilgisayar Mühendisliği, Tıp) ilişki
# =============================================================================
dept = p_tr[
    p_tr["program_adi_temel"].isin(["Bilgisayar Mühendisliği", "Tıp"])
    & p_tr["en_kucuk_puan"].notna()
].copy()
dept["oncelik"] = np.select(
    [dept["universite_turu"].eq("Devlet"), dept["burs_durumu"].eq("Burslu")],
    [2, 1],
    default=0,
)
dept_dedup = (
    dept.sort_values(["universite_id", "program_adi_temel", "oncelik", "en_kucuk_puan"])
    .groupby(["universite_id", "program_adi_temel"], as_index=False)
    .tail(1)
    .merge(q46[["universite_id", "tur", "atif_sayisi", "log10_atif"]], on="universite_id", how="inner")
)

dept_colors = {"Bilgisayar Mühendisliği": "#2A9D8F", "Tıp": "#E63946"}
fig5 = go.Figure()
dept_stats = {}

for dname in ["Bilgisayar Mühendisliği", "Tıp"]:
    sub_d = dept_dedup[dept_dedup["program_adi_temel"] == dname]
    m_d, b_d, r_d, p_d, _ = stats.linregress(sub_d["log10_atif"], sub_d["en_kucuk_puan"])
    rho_d, prho_d = stats.spearmanr(sub_d["atif_sayisi"], sub_d["en_kucuk_puan"])
    dept_stats[dname] = dict(n=len(sub_d), r=r_d, r2=r_d**2, p=p_d, rho=rho_d, prho=prho_d)

    fig5.add_trace(
        go.Scatter(
            x=sub_d["log10_atif"],
            y=sub_d["en_kucuk_puan"],
            mode="markers",
            name=f"{dname} (n={len(sub_d)})",
            marker=dict(color=dept_colors[dname], size=9, opacity=0.78, line=dict(width=0.8, color="white")),
            customdata=np.stack([sub_d["universite_adi"], sub_d["tur"], sub_d["atif_sayisi"], sub_d["program_adi"]], axis=-1),
            hovertemplate=(
                "<b>%{customdata[0]}</b> (%{customdata[1]})<br>"
                "Program: %{customdata[3]}<br>"
                "Toplam Atıf: %{customdata[2]:,.0f}<br>"
                "Taban Puan: %{y:.2f}<extra></extra>"
            ),
        )
    )
    xl = np.linspace(sub_d["log10_atif"].min(), sub_d["log10_atif"].max(), 80)
    fig5.add_trace(
        go.Scatter(
            x=xl,
            y=m_d * xl + b_d,
            mode="lines",
            name=f"{dname} OLS (r={fmt_tr_float(r_d, 2)}, ρ={fmt_tr_float(rho_d, 2)})",
            line=dict(color=dept_colors[dname], width=2.5, dash="dash"),
        )
    )

cs_s = dept_stats["Bilgisayar Mühendisliği"]
med_s = dept_stats["Tıp"]
fig5.add_annotation(
    xref="paper",
    yref="paper",
    x=0.02,
    y=0.03,
    showarrow=False,
    align="left",
    bgcolor="rgba(255,255,255,0.92)",
    bordercolor=COLORS["grid"],
    borderwidth=1,
    text=(
        f"<b>Tıp (n={med_s['n']}):</b> r={fmt_tr_float(med_s['r'], 3)}, R²={fmt_tr_float(med_s['r2'], 3)}, ρ={fmt_tr_float(med_s['rho'], 3)} ({fmt_p(med_s['p'])})<br>"
        f"<b>Bilg. Müh. (n={cs_s['n']}):</b> r={fmt_tr_float(cs_s['r'], 3)}, R²={fmt_tr_float(cs_s['r2'], 3)}, ρ={fmt_tr_float(cs_s['rho'], 3)} ({fmt_p(cs_s['p'])})"
    ),
)

apply_base_layout(
    fig5,
    "Bölüm Bazında Atıf Sayısı (log10) ve Taban Puan İlişkisi: Bilgisayar Mühendisliği ve Tıp",
    height=530,
    xaxis_title="log10(Üniversite Toplam Atıf Sayısı + 1)",
    yaxis_title="Program Taban Puanı (SAY)",
)

ans5 = (
    f"Bölüm sabit tutulduğunda atıf ile taban puan arasındaki pozitif ilişki üniversite geneline kıyasla <b>belirgin biçimde güçlenmektedir</b>. "
    f"<b>Tıp</b> bölümünde (n = {med_s['n']}) Pearson <b>r = {fmt_tr_float(med_s['r'], 3)}</b> "
    f"(R² = {fmt_tr_float(med_s['r2'], 3)}, Spearman <b>ρ = {fmt_tr_float(med_s['rho'], 3)}</b>, {fmt_p(med_s['p'])}); "
    f"<b>Bilgisayar Mühendisliği</b> bölümünde (n = {cs_s['n']}) Pearson <b>r = {fmt_tr_float(cs_s['r'], 3)}</b> "
    f"(R² = {fmt_tr_float(cs_s['r2'], 3)}, Spearman <b>ρ = {fmt_tr_float(cs_s['rho'], 3)}</b>, {fmt_p(cs_s['p'])}) olarak ölçülmüştür. "
    f"Tıp fakültelerinde araştırma hastanesi ve köklü akademik birikimin puan sıralamasına daha doğrudan yansıdığı görülmektedir."
)
add_section(
    5,
    "Aynı bölümde (Bilgisayar Mühendisliği, Tıp) ilişki nasıl?",
    ans5,
    fig5,
    note_html="Not: Aynı üniversitenin çoklu burs/dil programlarıyla mükerrer sayılmasını önlemek için her üniversite-bölüm çifti tek bir programla (öncelik sırası: Devlet > Vakıf Burslu > en yüksek taban puan) temsil edilmiştir.",
)

# =============================================================================
# SORU 6: Öğretim üyesi başına atıf vs taban puan
# =============================================================================
sub6 = q46.dropna(subset=["log10_atif_per_uyesi", "taban_puan_endeksi"]).copy()
slope6, intercept6, r6, p6_val, _ = stats.linregress(sub6["log10_atif_per_uyesi"], sub6["taban_puan_endeksi"])
rho6, prho6 = stats.spearmanr(sub6["atif_per_uyesi"], sub6["taban_puan_endeksi"])

fig6 = go.Figure()
for tur in ["Devlet", "Vakıf"]:
    df_t = sub6[sub6["tur"] == tur]
    fig6.add_trace(
        go.Scatter(
            x=df_t["log10_atif_per_uyesi"],
            y=df_t["taban_puan_endeksi"],
            mode="markers",
            name=tur,
            marker=dict(color=TUR_COLOR_MAP[tur], size=9, opacity=0.78, line=dict(width=0.8, color="white")),
            customdata=np.stack([df_t["universite_adi"], df_t["atif_per_uyesi"], df_t["ogretim_uyesi"]], axis=-1),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Tür: " + tur + "<br>"
                "Öğretim Üyesi Başına Atıf: %{customdata[1]:,.1f}<br>"
                "Öğretim Üyesi Sayısı: %{customdata[2]:,.0f}<br>"
                "Taban Puan Endeksi (z): %{y:.2f}<extra></extra>"
            ),
        )
    )

x_line6 = np.linspace(sub6["log10_atif_per_uyesi"].min(), sub6["log10_atif_per_uyesi"].max(), 100)
fig6.add_trace(
    go.Scatter(
        x=x_line6,
        y=slope6 * x_line6 + intercept6,
        mode="lines",
        name=f"Genel OLS (r={fmt_tr_float(r6, 2)}, R²={fmt_tr_float(r6**2, 3)})",
        line=dict(color=COLORS["highlight"], width=2.5),
    )
)

for tur in ["Devlet", "Vakıf"]:
    df_t = sub6[sub6["tur"] == tur]
    m_t, b_t, r_t, _, _ = stats.linregress(df_t["log10_atif_per_uyesi"], df_t["taban_puan_endeksi"])
    xl = np.linspace(df_t["log10_atif_per_uyesi"].min(), df_t["log10_atif_per_uyesi"].max(), 50)
    fig6.add_trace(
        go.Scatter(
            x=xl,
            y=m_t * xl + b_t,
            mode="lines",
            name=f"{tur} OLS (r={fmt_tr_float(r_t, 2)})",
            line=dict(color=TUR_COLOR_MAP[tur], width=2, dash="dash"),
            visible="legendonly",
        )
    )

fig6.add_annotation(
    xref="paper",
    yref="paper",
    x=0.02,
    y=0.97,
    showarrow=False,
    align="left",
    bgcolor="rgba(255,255,255,0.92)",
    bordercolor=COLORS["grid"],
    borderwidth=1,
    text=(
        f"<b>Genel İstatistik (n = {len(sub6)})</b><br>"
        f"Pearson r (log10) = {fmt_tr_float(r6, 3)} ({fmt_p(p6_val)})<br>"
        f"R² = {fmt_tr_float(r6**2, 3)} | Spearman ρ = {fmt_tr_float(rho6, 3)} ({fmt_p(prho6)})"
    ),
)

apply_base_layout(
    fig6,
    "Öğretim Üyesi Başına Atıf (log10) ile Taban Puan Endeksi İlişkisi",
    height=530,
    xaxis_title="log10(Öğretim Üyesi Başına Atıf + 1)",
    yaxis_title="Standardize Taban Puan Endeksi (Medyan z-skoru)",
)

ans6 = (
    f"Toplam atıf yerine <b>öğretim üyesi başına atıf</b> (Atıf / [Prof. + Doç. + Dr. Öğr. Üyesi]) kullanıldığında "
    f"kurum büyüklüğü etkisi arındırılır ve korelasyon <b>neredeyse iki katına çıkar</b>: "
    f"Pearson r değeri <b>{fmt_tr_float(r4, 3)}</b>'ten <b>{fmt_tr_float(r6, 3)}</b>'e "
    f"(R² = {fmt_tr_float(r4**2, 3)} → <b>{fmt_tr_float(r6**2, 3)}</b>, {fmt_p(p6_val)}), "
    f"Spearman ρ değeri ise <b>{fmt_tr_float(rho4, 3)}</b>'ten <b>{fmt_tr_float(rho6, 3)}</b>'ye ({fmt_p(prho6)}) yükselir. "
    f"İlişki hâlâ zayıf-orta düzeyde kalmakla birlikte, araştırma verimliliğinin (kişi başı etki) öğrenci tercihleriyle toplam hacimden daha tutarlı biçimde örtüştüğünü gösterir."
)
add_section(
    6,
    "Öğretim üyesi başına atıfla tekrarlayınca ne değişiyor?",
    ans6,
    fig6,
    note_html="Not: Kadro bilgisi eksik olan 1 kurum (Türk-Japon Bilim ve Teknoloji Üniversitesi) kapsam dışı bırakılmıştır (n = 201).",
)

# =============================================================================
# SORU 7: 2010–2025 yıllık yayın trendi
# =============================================================================
y_clean = y[(y["yil"].between(2010, 2025)) & (~y["kismi_yil"])].copy()
q7 = (
    y_clean.groupby("yil", as_index=False)
    .agg(yayin_toplam=("yayin_sayisi", "sum"), uni_sayisi=("universite_id", "nunique"))
    .sort_values("yil")
)
q7["uni_basi_yayin"] = q7["yayin_toplam"] / q7["uni_sayisi"]
y2010 = q7.iloc[0]
y2025 = q7.iloc[-1]
cagr_tot = ((y2025["yayin_toplam"] / y2010["yayin_toplam"]) ** (1 / 15) - 1) * 100
ratio_per_uni = y2025["uni_basi_yayin"] / y2010["uni_basi_yayin"]

fig7 = make_subplots(specs=[[{"secondary_y": True}]])
fig7.add_trace(
    go.Scatter(
        x=q7["yil"],
        y=q7["yayin_toplam"],
        mode="lines+markers",
        name="Toplam Yayın Sayısı",
        line=dict(color=COLORS["Devlet"], width=3),
        marker=dict(size=7),
        customdata=q7["uni_sayisi"],
        hovertemplate="<b>%{x}</b><br>Toplam Yayın: %{y:,.0f}<br>Aktif Üniversite: %{customdata}<extra></extra>",
    ),
    secondary_y=False,
)
fig7.add_trace(
    go.Scatter(
        x=q7["yil"],
        y=q7["uni_basi_yayin"],
        mode="lines+markers",
        name="Üniversite Başına Ortalama Yayın",
        line=dict(color=COLORS["secondary"], width=2.5, dash="dot"),
        marker=dict(size=6, symbol="diamond"),
        hovertemplate="<b>%{x}</b><br>Üniversite Başına Yayın: %{y:,.1f}<extra></extra>",
    ),
    secondary_y=True,
)

apply_base_layout(
    fig7,
    "2010–2025 Türkiye Üniversiteleri Yıllık Yayın Trendi (Toplam ve Kurum Başına)",
    height=500,
    xaxis_title="Yıl",
    hovermode="x unified",
)
fig7.update_yaxes(title_text="Toplam Yayın Sayısı", secondary_y=False)
fig7.update_yaxes(title_text="Üniversite Başına Ortalama Yayın", secondary_y=True, showgrid=False)
fig7.update_xaxes(dtick=1)

ans7 = (
    f"2010–2025 döneminde Türkiye üniversitelerinin yıllık toplam yayın üretimi <b>{fmt_tr_int(y2010['yayin_toplam'])}</b>'den "
    f"<b>{fmt_tr_int(y2025['yayin_toplam'])}</b>'ya ulaşarak <b>{fmt_tr_float(y2025['yayin_toplam']/y2010['yayin_toplam'], 2)} kat</b> artmıştır "
    f"(yıllık bileşik büyüme oranı <b>%{fmt_tr_float(cagr_tot, 1)}</b>). "
    f"Bu dönemde veri kapsamındaki aktif üniversite sayısı {int(y2010['uni_sayisi'])}'den {int(y2025['uni_sayisi'])}'ye çıkmış olsa da, "
    f"<b>üniversite başına ortalama yayın</b> da {fmt_tr_float(y2010['uni_basi_yayin'], 1)}'den "
    f"<b>{fmt_tr_float(y2025['uni_basi_yayin'], 1)}</b>'a yükselerek <b>{fmt_tr_float(ratio_per_uni, 2)} kat</b> büyümüştür. "
    f"Yalnızca 2024 yılında sınırlı bir yatay seyir (-%0,4) gözlenmiş, 2025'te artış yeniden ivmelenmiştir."
)
add_section(
    7,
    "2010–2025 arasında yıllık yayın sayısı nasıl değişti?",
    ans7,
    fig7,
    note_html="Not: 2026 yılı veri setinde kısmi yıl (kismi_yil = True) olarak işaretlendiği için trend analizine dahil edilmemiştir.",
)

# =============================================================================
# SORU 8: En çok atıf alan 5 üniversite ve MCBÜ'nün atıf eğrisi
# =============================================================================
top5_df = u.nlargest(5, "atif_sayisi")[["universite_id", "universite_adi", "atif_sayisi"]]
mcbu_id = "manisa-celal-bayar-universitesi"
mcbu_row = u[u["universite_id"] == mcbu_id].iloc[0]
mcbu_rank = int((u["atif_sayisi"] > mcbu_row["atif_sayisi"]).sum() + 1)

q8_ids = top5_df["universite_id"].tolist() + [mcbu_id]
q8_data = (
    y_clean[(y_clean["universite_id"].isin(q8_ids)) & (y_clean["atif_sayisi"].notna())]
    .merge(u[["universite_id", "universite_adi"]], on="universite_id")
    .sort_values(["universite_id", "yil"])
)

top5_palette = ["#1D3557", "#457B9D", "#2A9D8F", "#8D99AE", "#F4A261"]
fig8 = go.Figure()

for idx, uid in enumerate(top5_df["universite_id"]):
    sub = q8_data[q8_data["universite_id"] == uid]
    uname = sub["universite_adi"].iloc[0].replace(" ÜNİVERSİTESİ", "").title()
    fig8.add_trace(
        go.Scatter(
            x=sub["yil"],
            y=sub["atif_sayisi"],
            mode="lines+markers",
            name=f"{idx+1}. {uname}",
            line=dict(color=top5_palette[idx], width=2.2),
            marker=dict(size=5),
            hovertemplate=f"<b>{uname}</b><br>Yıl: %{{x}}<br>Yıllık Atıf: %{{y:,.0f}}<extra></extra>",
        )
    )

sub_mcbu = q8_data[q8_data["universite_id"] == mcbu_id]
mcbu_2012 = sub_mcbu[sub_mcbu["yil"] == 2012]["atif_sayisi"].values[0]
mcbu_2025 = sub_mcbu[sub_mcbu["yil"] == 2025]["atif_sayisi"].values[0]
mcbu_growth = mcbu_2025 / mcbu_2012

fig8.add_trace(
    go.Scatter(
        x=sub_mcbu["yil"],
        y=sub_mcbu["atif_sayisi"],
        mode="lines+markers",
        name=f"MCBÜ (#{mcbu_rank}, Vurgulu)",
        line=dict(color=COLORS["highlight"], width=4.5),
        marker=dict(size=8, symbol="circle", line=dict(width=1.5, color="white")),
        hovertemplate="<b>Manisa Celâl Bayar Üniversitesi (MCBÜ)</b><br>Yıl: %{x}<br>Yıllık Atıf: %{y:,.0f}<extra></extra>",
    )
)

apply_base_layout(
    fig8,
    "En Çok Atıf Alan 5 Üniversite ve MCBÜ'nün Yıllık Atıf Eğrisi (2012–2025)",
    height=530,
    xaxis_title="Yıl",
    yaxis_title="Yıllık Atıf Sayısı",
    hovermode="x unified",
)
fig8.update_xaxes(dtick=1)
fig8.update_layout(
    updatemenus=[
        dict(
            type="buttons",
            direction="left",
            x=0.01,
            y=1.13,
            xanchor="left",
            buttons=[
                dict(label="Doğrusal Eksen", method="relayout", args=[{"yaxis.type": "linear"}]),
                dict(label="Logaritmik Eksen", method="relayout", args=[{"yaxis.type": "log"}]),
            ],
        )
    ]
)

ans8 = (
    f"Toplam atıfta ilk 5 sırayı <b>Hacettepe ({fmt_tr_int(top5_df.iloc[0]['atif_sayisi'])})</b>, "
    f"<b>İstanbul ({fmt_tr_int(top5_df.iloc[1]['atif_sayisi'])})</b>, <b>Ankara ({fmt_tr_int(top5_df.iloc[2]['atif_sayisi'])})</b>, "
    f"<b>ODTÜ ({fmt_tr_int(top5_df.iloc[3]['atif_sayisi'])})</b> ve <b>İTÜ ({fmt_tr_int(top5_df.iloc[4]['atif_sayisi'])})</b> almaktadır. "
    f"<b>Manisa Celâl Bayar Üniversitesi (MCBÜ)</b> toplam <b>{fmt_tr_int(mcbu_row['atif_sayisi'])}</b> atıf ile Türkiye genelinde <b>{mcbu_rank}.</b> sıradadır. "
    f"Mutlak hacimde ilk 5'in gerisinde olsa da, MCBÜ'nün yıllık atıf sayısı 2012'deki {fmt_tr_int(mcbu_2012)}'den 2025'te "
    f"<b>{fmt_tr_int(mcbu_2025)}</b>'ya çıkarak <b>{fmt_tr_float(mcbu_growth, 1)} kat</b> büyümüştür — bu oran ilk 5 üniversitenin (3,2–4,5 kat) görece büyüme hızının üzerindedir."
)
add_section(
    8,
    "En çok atıf alan 5 üniversite ve MCBÜ'nün atıf eğrisi",
    ans8,
    fig8,
    note_html="Not: 2010–2011 yıllarına ait atıf değerleri kaynak veride eksik (NaN) olduğundan eğriler 2012 yılından başlatılmıştır. Görece büyüme eğimlerini karşılaştırmak için grafik üzerindeki 'Logaritmik Eksen' düğmesini kullanabilirsiniz.",
)

# =============================================================================
# SORU 9: Akademik kadronun unvan dağılımı (Devlet vs Vakıf)
# =============================================================================
u_acad = u.dropna(subset=["ogretim_elemani_toplam"]).copy()
title_cols = ["prof", "doc", "dr_ogr_uyesi", "ogr_gor", "ars_gor"]
title_labels = {
    "prof": "Prof. Dr.",
    "doc": "Doç. Dr.",
    "dr_ogr_uyesi": "Dr. Öğr. Üyesi",
    "ogr_gor": "Öğr. Gör.",
    "ars_gor": "Arş. Gör.",
}
title_colors = {
    "prof": "#1D3557",
    "doc": "#457B9D",
    "dr_ogr_uyesi": "#2A9D8F",
    "ogr_gor": "#F4A261",
    "ars_gor": "#E76F51",
}

q9_raw = u_acad.groupby("tur")[title_cols].sum()
q9_pct = q9_raw.div(q9_raw.sum(axis=1), axis=0) * 100

fig9 = go.Figure()
for col in title_cols:
    fig9.add_trace(
        go.Bar(
            x=["Devlet", "Vakıf"],
            y=[q9_pct.loc["Devlet", col], q9_pct.loc["Vakıf", col]],
            name=title_labels[col],
            marker_color=title_colors[col],
            text=[
                f"%{fmt_tr_float(q9_pct.loc['Devlet', col], 1)}",
                f"%{fmt_tr_float(q9_pct.loc['Vakıf', col], 1)}",
            ],
            textposition="inside",
            insidetextanchor="middle",
            customdata=[q9_raw.loc["Devlet", col], q9_raw.loc["Vakıf", col]],
            hovertemplate=(
                "<b>%{x} — " + title_labels[col] + "</b><br>"
                "Pay: %{y:.1f}%<br>"
                "Kişi Sayısı: %{customdata:,.0f}<extra></extra>"
            ),
        )
    )

apply_base_layout(
    fig9,
    "Akademik Kadro Unvan Dağılımı: Devlet ve Vakıf Üniversiteleri (% Pay)",
    height=500,
    xaxis_title="Üniversite Türü",
    yaxis_title="Akademik Kadro İçindeki Pay (%)",
    barmode="stack",
)
fig9.update_yaxes(range=[0, 102], ticksuffix="%")

ans9 = (
    f"Kadro büyüklüğü farkından arındırılmış unvan paylarına bakıldığında, devlet ve vakıf üniversiteleri arasında belirgin bir yapısal ayrışma görülür. "
    f"Devlet üniversitelerinde kıdemli akademik unvanların (<b>Prof. Dr. %{fmt_tr_float(q9_pct.loc['Devlet','prof'], 1)}</b> + "
    f"<b>Doç. Dr. %{fmt_tr_float(q9_pct.loc['Devlet','doc'], 1)}</b> = <b>%{fmt_tr_float(q9_pct.loc['Devlet','prof']+q9_pct.loc['Devlet','doc'], 1)}</b>) "
    f"ve <b>Arş. Gör. (%{fmt_tr_float(q9_pct.loc['Devlet','ars_gor'], 1)})</b> payı daha yüksektir. "
    f"Vakıf üniversitelerinde ise <b>Dr. Öğr. Üyesi (%{fmt_tr_float(q9_pct.loc['Vakıf','dr_ogr_uyesi'], 1)})</b> ve "
    f"<b>Öğr. Gör. (%{fmt_tr_float(q9_pct.loc['Vakıf','ogr_gor'], 1)})</b> kadroları toplamın yarısından fazlasını "
    f"(<b>%{fmt_tr_float(q9_pct.loc['Vakıf','dr_ogr_uyesi']+q9_pct.loc['Vakıf','ogr_gor'], 1)}</b>) oluşturmaktadır."
)
add_section(
    9,
    "Akademik kadronun unvan dağılımı devlet ve vakıfta nasıl?",
    ans9,
    fig9,
    note_html=f"Not: Toplam akademik kadro devlet üniversitelerinde {fmt_tr_int(q9_raw.loc['Devlet'].sum())}, vakıf üniversitelerinde {fmt_tr_int(q9_raw.loc['Vakıf'].sum())} kişidir. Kadro verisi eksik 1 kurum hariç tutulmuştur.",
)

# =============================================================================
# SORU 10: Vakıf üniversitelerinde burs türüne göre doluluk oranı
# =============================================================================
pv = p_tr[p_tr["universite_turu"] == "Vakıf"].copy()
q10 = (
    pv.groupby("burs_durumu", as_index=False)
    .agg(
        program_sayisi=("program_kodu", "count"),
        kontenjan=("kontenjan", "sum"),
        yerlesen=("yerlesen", "sum"),
        toplam_kontenjan=("toplam_kontenjan", "sum"),
        toplam_yerlesen=("toplam_yerlesen", "sum"),
    )
)
q10["doluluk_toplam"] = q10["toplam_yerlesen"] / q10["toplam_kontenjan"] * 100
q10["doluluk_genel"] = q10["yerlesen"] / q10["kontenjan"] * 100
q10 = q10.sort_values("doluluk_toplam", ascending=False)

fig10 = go.Figure()
fig10.add_trace(
    go.Bar(
        x=q10["burs_durumu"],
        y=q10["doluluk_toplam"],
        name="Toplam Kontenjan Doluluğu",
        marker_color=[COLORS["Devlet"], COLORS["secondary"], COLORS["accent"], COLORS["Vakıf"]],
        text=[f"<b>%{fmt_tr_float(v, 1)}</b>" for v in q10["doluluk_toplam"]],
        textposition="outside",
        customdata=np.stack(
            [q10["program_sayisi"], q10["toplam_yerlesen"], q10["toplam_kontenjan"], q10["doluluk_genel"]],
            axis=-1,
        ),
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Toplam Doluluk: %{y:.2f}% (%{customdata[1]:,.0f} / %{customdata[2]:,.0f})<br>"
            "Genel Kontenjan Doluluğu: %{customdata[3]:.2f}%<br>"
            "Program Sayısı: %{customdata[0]:,.0f}<extra></extra>"
        ),
    )
)

apply_base_layout(
    fig10,
    "Vakıf Üniversitelerinde Burs Türüne Göre Toplam Kontenjan Doluluk Oranı",
    height=480,
    xaxis_title="Burs Türü",
    yaxis_title="Doluluk Oranı (%)",
    showlegend=False,
)
fig10.update_yaxes(range=[0, 108], ticksuffix="%")

q10_idx = q10.set_index("burs_durumu")
ans10 = (
    f"Türkiye'deki vakıf üniversitelerinde toplam kontenjan bazında en yüksek doluluk oranı "
    f"<b>Burslu (%{fmt_tr_float(q10_idx.loc['Burslu','doluluk_toplam'], 1)})</b> programlarda görülmektedir "
    f"(yalnızca genel kontenjana bakıldığında Burslu programlar <b>%100,0</b> doludur; %90,7'lik toplam oran boş kalan özel/ek kontenjanlardan kaynaklanmaktadır). "
    f"Bunu <b>%25 İndirimli (%{fmt_tr_float(q10_idx.loc['%25 İndirimli','doluluk_toplam'], 1)})</b> ve "
    f"<b>Ücretli (%{fmt_tr_float(q10_idx.loc['Ücretli','doluluk_toplam'], 1)})</b> programlar izlemektedir. "
    f"En geniş kontenjana sahip <b>%50 İndirimli</b> kategorisi ({fmt_tr_int(q10_idx.loc['%50 İndirimli','toplam_kontenjan'])} kontenjan) "
    f"ise <b>%{fmt_tr_float(q10_idx.loc['%50 İndirimli','doluluk_toplam'], 1)}</b> ile en düşük doluluk oranına sahiptir."
)
add_section(
    10,
    "Vakıf üniversitelerinde burs türüne göre doluluk oranı",
    ans10,
    fig10,
    note_html="Not: Doluluk oranı ağırlıklı toplam (Σ toplam_yerlesen / Σ toplam_kontenjan) üzerinden hesaplanmıştır; grafik üzerinde gezinerek genel kontenjan doluluğunu da görebilirsiniz.",
)

# =============================================================================
# SORU 11: Taban puanların puan türüne göre dağılımı
# =============================================================================
p11 = p_tr[p_tr["en_kucuk_puan"].notna()].copy()
puan_order = p11.groupby("puan_turu")["en_kucuk_puan"].median().sort_values(ascending=False).index.tolist()
puan_stats = p11.groupby("puan_turu")["en_kucuk_puan"].agg(["count", "median", "mean", "min", "max"])

puan_colors = {
    "DİL": "#6D597A",
    "SAY": "#1D3557",
    "SÖZ": "#2A9D8F",
    "EA": "#F4A261",
    "TYT": "#E76F51",
}

fig11 = go.Figure()
for pt in puan_order:
    sub = p11[p11["puan_turu"] == pt]
    fig11.add_trace(
        go.Box(
            y=sub["en_kucuk_puan"],
            name=f"{pt}<br>(n={fmt_tr_int(len(sub))})",
            marker_color=puan_colors[pt],
            boxmean=True,
            hovertemplate=f"<b>{pt}</b><br>Taban Puan: %{{y:.2f}}<extra></extra>",
        )
    )

apply_base_layout(
    fig11,
    "Puan Türüne Göre Program Taban Puanı Dağılımları (Medyana Göre Sıralı)",
    height=500,
    xaxis_title="Puan Türü (Program Sayısı)",
    yaxis_title="Program Taban Puanı",
    showlegend=False,
)

ans11 = (
    f"Türkiye'deki {fmt_tr_int(len(p11))} programın taban puan dağılımında en yüksek medyan "
    f"<b>DİL ({fmt_tr_float(puan_stats.loc['DİL','median'], 1)})</b> puan türündedir; onu "
    f"<b>SAY ({fmt_tr_float(puan_stats.loc['SAY','median'], 1)})</b>, "
    f"<b>SÖZ ({fmt_tr_float(puan_stats.loc['SÖZ','median'], 1)})</b>, "
    f"<b>EA ({fmt_tr_float(puan_stats.loc['EA','median'], 1)})</b> ve önlisans programlarını kapsayan "
    f"<b>TYT ({fmt_tr_float(puan_stats.loc['TYT','median'], 1)})</b> izlemektedir. "
    f"En geniş üst uç ve en yüksek maksimum puan ise tıp ve mühendislik programları nedeniyle <b>SAY ({fmt_tr_float(puan_stats.loc['SAY','max'], 2)})</b> puan türünde oluşmaktadır."
)
add_section(11, "Taban puanlar puan türüne göre nasıl dağılıyor?", ans11, fig11)

# =============================================================================
# SORU 12: Türkiye haritasında üniversiteler
# =============================================================================
u_map = u.copy()
u_map["size_scaled"] = np.clip(np.sqrt(u_map["atif_sayisi"] / 1500), 6, 30)

fig12 = go.Figure()
for tur in ["Devlet", "Vakıf"]:
    sub = u_map[u_map["tur"] == tur]
    fig12.add_trace(
        go.Scattermapbox(
            lat=sub["enlem"],
            lon=sub["boylam"],
            mode="markers",
            name=f"{tur} ({len(sub)})",
            marker=dict(
                size=sub["size_scaled"],
                color=TUR_COLOR_MAP[tur],
                opacity=0.82,
            ),
            customdata=np.stack(
                [
                    sub["universite_adi"],
                    sub["il"].fillna("-"),
                    sub["bolge"].fillna("-"),
                    sub["ogrenci_toplam"].fillna(0),
                    sub["yayin_sayisi"],
                    sub["atif_sayisi"],
                ],
                axis=-1,
            ),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "İl / Bölge: %{customdata[1]} / %{customdata[2]}<br>"
                "Tür: " + tur + "<br>"
                "Öğrenci: %{customdata[3]:,.0f}<br>"
                "Yayın: %{customdata[4]:,.0f} | Atıf: %{customdata[5]:,.0f}<extra></extra>"
            ),
        )
    )

fig12.update_layout(
    title=dict(
        text="Türkiye Üniversiteleri Coğrafi Dağılımı (Nokta Boyutu: Toplam Atıf Sayısı)",
        font=dict(size=17, family=FONT_FAMILY, color="#1A202C"),
        x=0.01,
        xanchor="left",
    ),
    mapbox=dict(
        style="open-street-map",
        center=dict(lat=39.05, lon=35.2),
        zoom=5.0,
    ),
    height=560,
    margin=dict(l=10, r=10, t=60, b=10),
    legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1.0),
    font=dict(family=FONT_FAMILY, size=12),
)

bolge_counts = u.dropna(subset=["bolge"]).groupby("bolge").size().sort_values(ascending=False)
ans12 = (
    f"Veri setindeki tüm <b>{len(u_map)}</b> üniversite (enlem/boylam koordinatları eksiksiz) 81 ilin tamamına yayılmış durumdadır. "
    f"Devlet üniversiteleri (<b>{(u_map['tur']=='Devlet').sum()}</b>) ülke geneline dengeli biçimde dağılırken, "
    f"vakıf üniversiteleri (<b>{(u_map['tur']=='Vakıf').sum()}</b>) ağırlıklı olarak <b>Marmara ({int(bolge_counts.iloc[0])} toplam üniversite)</b>, "
    f"<b>İç Anadolu ({int(bolge_counts.iloc[1])})</b> ve <b>Ege/Akdeniz</b> metropollerinde kümelenmektedir. "
    f"Nokta boyutlarının gösterdiği üzere atıf üretiminin büyük bölümü İstanbul, Ankara ve İzmir ekseninde yoğunlaşmaktadır."
)
add_section(
    12,
    "Üniversiteler harita üzerinde nasıl dağılıyor?",
    ans12,
    fig12,
    note_html="Not: Haritada OpenStreetMap altlığı kullanılmıştır; yakınlaştırıp uzaklaştırarak her üniversitenin öğrenci, yayın ve atıf bilgilerini inceleyebilirsiniz.",
)

# =============================================================================
# SORU 13: Taban puanı en yüksek 10 program
# =============================================================================
top10_p = p_tr.nlargest(10, "en_kucuk_puan").copy().sort_values("en_kucuk_puan", ascending=True)


def make_prog_label(row):
    uni = (
        row["universite_adi"]
        .replace(" ÜNİVERSİTESİ", "")
        .replace("İHSAN DOĞRAMACI ", "")
        .replace("MEHMET ALİ AYDINLAR", "")
        .strip()
        .title()
    )
    fak = " (Ulus. Tıp)" if "ULUSLARARASI TIP" in row["fakulte_yuksekokul"] else ""
    prog = row["program_adi"].replace("(İngilizce)", "(İng.)")
    return f"{uni}{fak} — {prog}"


top10_p["etiket"] = top10_p.apply(make_prog_label, axis=1)

fig13 = go.Figure()
fig13.add_trace(
    go.Bar(
        y=top10_p["etiket"],
        x=top10_p["en_kucuk_puan"],
        orientation="h",
        marker_color=[
            COLORS["highlight"] if "Tıp" in pr else COLORS["Devlet"]
            for pr in top10_p["program_adi"]
        ],
        text=[f"<b>{fmt_tr_float(v, 2)}</b>" for v in top10_p["en_kucuk_puan"]],
        textposition="outside",
        customdata=np.stack(
            [
                top10_p["universite_adi"],
                top10_p["fakulte_yuksekokul"],
                top10_p["program_adi"],
                top10_p["puan_turu"],
                top10_p["kontenjan"],
                top10_p["yerlesen"],
            ],
            axis=-1,
        ),
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>"
            "Fakülte: %{customdata[1]}<br>"
            "Program: %{customdata[2]}<br>"
            "Puan Türü: %{customdata[3]} | Taban Puan: %{x:.2f}<br>"
            "Kontenjan / Yerleşen: %{customdata[4]} / %{customdata[5]}<extra></extra>"
        ),
    )
)

apply_base_layout(
    fig13,
    "Taban Puanı En Yüksek 10 Program (Kırmızı: Tıp, Lacivert: Mühendislik)",
    height=520,
    xaxis_title="Taban Puan (SAY)",
    yaxis_title="",
    showlegend=False,
)
fig13.update_xaxes(range=[530, 566])

best_p = top10_p.iloc[-1]
ans13 = (
    f"Türkiye genelinde taban puanı en yüksek 10 programın tamamı <b>SAY</b> puan türünden ve <b>vakıf üniversitelerinden</b> oluşmaktadır "
    f"(6 Tıp, 4 Mühendislik programı; 9 Burslu, 1 Ücretli). "
    f"Listenin zirvesinde <b>{fmt_tr_float(best_p['en_kucuk_puan'], 2)}</b> taban puan ile "
    f"<b>İstanbul Medipol Üniversitesi — Uluslararası Tıp Fakültesi Tıp (İngilizce) (Burslu)</b> yer alırken, "
    f"Koç, Acıbadem ve Bilkent üniversitelerinin burslu Tıp ve Mühendislik programları ilk 10'u tamamlamaktadır."
)
add_section(
    13,
    "Öğrencinin kendi sorusu: Taban puanı en yüksek 10 program hangileri?",
    ans13,
    fig13,
    note_html="Not: Sıralama program kodu / fakülte varyantı bazında yapılmıştır (ör. İstanbul Medipol Üniversitesi'nin Uluslararası Tıp Fakültesi ve Tıp Fakültesi ayrı program kodlarına sahiptir).",
)

# =============================================================================
# HTML RAPORU OLUŞTURMA
# =============================================================================
toc_items = "\n".join(
    f'<li><a href="#soru-{s["num"]}"><span>{s["num"]}.</span> {html.escape(s["title"])}</a></li>'
    for s in sections
)

section_blocks = []
for idx, s in enumerate(sections):
    include_js = "cdn" if idx == 0 else False
    chart_html = s["fig"].to_html(
        full_html=False,
        include_plotlyjs=include_js,
        config={"responsive": True, "displaylogo": False},
    )
    note_block = f'<p class="note">{s["note_html"]}</p>' if s["note_html"] else ""
    section_blocks.append(
        f"""
        <section class="card" id="soru-{s['num']}">
            <div class="card-header">
                <span class="badge">Soru {s['num']}</span>
                <h2>{html.escape(s['title'])}</h2>
            </div>
            <p class="answer">{s['answer_html']}</p>
            <div class="chart-wrap">{chart_html}</div>
            {note_block}
        </section>
        """
    )

total_unis = len(u)
total_devlet = int((u["tur"] == "Devlet").sum())
total_vakif = int((u["tur"] == "Vakıf").sum())
total_prog_tr = len(p_tr)
total_students = u["ogrenci_toplam"].sum()
total_citations = u["atif_sayisi"].sum()

full_html = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Türkiye Üniversiteleri Veri Analizi Raporu (13 Soru)</title>
<style>
  :root {{
    --navy: #1D3557;
    --coral: #E76F51;
    --teal: #2A9D8F;
    --bg: #F4F6F9;
    --card: #FFFFFF;
    --text: #1A202C;
    --muted: #64748B;
    --border: #E2E8F0;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.6;
  }}
  header {{
    background: linear-gradient(135deg, #1D3557 0%, #264653 100%);
    color: #fff;
    padding: 40px 24px 36px;
  }}
  .container {{
    max-width: 1180px;
    margin: 0 auto;
    padding: 0 20px;
  }}
  header h1 {{
    margin: 0 0 8px;
    font-size: 28px;
    font-weight: 700;
    letter-spacing: -0.3px;
  }}
  header p {{
    margin: 0;
    opacity: 0.9;
    font-size: 15px;
    max-width: 820px;
  }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 16px;
    margin: -24px auto 24px;
    position: relative;
    z-index: 2;
  }}
  .kpi {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 18px 20px;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05);
  }}
  .kpi .label {{
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    color: var(--muted);
    font-weight: 600;
  }}
  .kpi .value {{
    font-size: 24px;
    font-weight: 700;
    color: var(--navy);
    margin-top: 4px;
  }}
  .kpi .sub {{
    font-size: 12px;
    color: var(--muted);
    margin-top: 2px;
  }}
  .toc {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 20px 24px;
    margin-bottom: 24px;
  }}
  .toc h3 {{
    margin: 0 0 12px;
    font-size: 15px;
    color: var(--navy);
  }}
  .toc ul {{
    list-style: none;
    padding: 0;
    margin: 0;
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
    gap: 8px 20px;
  }}
  .toc a {{
    text-decoration: none;
    color: #334155;
    font-size: 13.5px;
    display: block;
    padding: 4px 6px;
    border-radius: 6px;
    transition: background 0.15s;
  }}
  .toc a:hover {{
    background: #EFF6FF;
    color: var(--navy);
  }}
  .toc a span {{
    font-weight: 700;
    color: var(--coral);
    margin-right: 4px;
  }}
  .card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 24px 26px;
    margin-bottom: 24px;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
  }}
  .card-header {{
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
    flex-wrap: wrap;
  }}
  .badge {{
    background: var(--navy);
    color: #fff;
    font-size: 12px;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 999px;
    white-space: nowrap;
  }}
  .card h2 {{
    margin: 0;
    font-size: 19px;
    color: var(--text);
  }}
  .answer {{
    margin: 0 0 18px;
    font-size: 14.5px;
    color: #334155;
    background: #F8FAFC;
    border-left: 4px solid var(--teal);
    padding: 12px 16px;
    border-radius: 0 8px 8px 0;
  }}
  .chart-wrap {{
    width: 100%;
    overflow-x: auto;
  }}
  .note {{
    margin: 12px 0 0;
    font-size: 12.5px;
    color: var(--muted);
  }}
  footer {{
    text-align: center;
    padding: 28px 20px 44px;
    color: var(--muted);
    font-size: 13px;
  }}
</style>
</head>
<body>
  <header>
    <div class="container">
      <h1>Türkiye Üniversiteleri Veri Analizi Raporu</h1>
      <p>Üniversite, program yerleştirme ve 2010–2025 yıllık yayın/atıf verileri üzerinden 13 temel soruya istatistiksel yanıtlar ve interaktif Plotly görselleştirmeleri.</p>
    </div>
  </header>

  <main class="container">
    <div class="kpi-grid">
      <div class="kpi">
        <div class="label">Toplam Üniversite</div>
        <div class="value">{fmt_tr_int(total_unis)}</div>
        <div class="sub">{total_devlet} Devlet · {total_vakif} Vakıf</div>
      </div>
      <div class="kpi">
        <div class="label">Türkiye Program Sayısı</div>
        <div class="value">{fmt_tr_int(total_prog_tr)}</div>
        <div class="sub">Lisans ve Önlisans (YKS)</div>
      </div>
      <div class="kpi">
        <div class="label">Toplam Öğrenci</div>
        <div class="value">{fmt_tr_float(total_students / 1e6, 2)} M</div>
        <div class="sub">Açıköğretim dahil (n=201)</div>
      </div>
      <div class="kpi">
        <div class="label">Toplam Atıf</div>
        <div class="value">{fmt_tr_float(total_citations / 1e6, 2)} M</div>
        <div class="sub">OpenAlex kurumsal toplam</div>
      </div>
    </div>

    <nav class="toc">
      <h3>İçindekiler (13 Soru)</h3>
      <ul>
        {toc_items}
      </ul>
    </nav>

    {"".join(section_blocks)}
  </main>

  <footer>
    <div class="container">
      Veri kaynakları: universiteler.csv, programlar.csv, yillik_yayin_atif.csv · Tüm grafikler Plotly ile interaktif olarak üretilmiştir.
    </div>
  </footer>
</body>
</html>
"""

with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
    f.write(full_html)

print(f"Rapor başarıyla oluşturuldu: {OUTPUT_HTML} ({os.path.getsize(OUTPUT_HTML):,} bayt)")
