# -*- coding: utf-8 -*-

import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

import metpy.calc as mpcalc
from metpy.plots import SkewT
from metpy.units import units


# ============================================================
# 日本語フォント（Mac）
# ============================================================

plt.rcParams["font.family"] = "Hiragino Sans"


# ============================================================
# 高層気象観測所
# ============================================================

stations = {
    "稚内": 47401, "わっかない": 47401, "Wakkanai": 47401,
    "札幌": 47412, "さっぽろ": 47412, "Sapporo": 47412,
    "釧路": 47418, "くしろ": 47418, "Kushiro": 47418,
    "秋田": 47582, "あきた": 47582, "Akita": 47582,
    "輪島": 47600, "わじま": 47600, "Wajima": 47600,
    "館野": 47646, "たての": 47646, "Tateno": 47646,
    "八丈島": 47678, "はちじょうじま": 47678, "Hachijojima": 47678,
    "松江": 47741, "まつえ": 47741, "Matsue": 47741,
    "潮岬": 47778, "しおのみさき": 47778, "Shionomisaki": 47778,
    "福岡": 47807, "ふくおか": 47807, "Fukuoka": 47807,
    "鹿児島": 47827, "かごしま": 47827, "Kagoshima": 47827,

    "名瀬": 47909,
    "なぜ": 47909,
    "Naze": 47909,
    "本茶峠": 47909,
    "ほんちゃとうげ": 47909,

    "石垣島": 47918,
    "いしがきじま": 47918,
    "Ishigakijima": 47918,

    "南大東島": 47945,
    "みなみだいとうじま": 47945,
    "Minamidaitojima": 47945,

    "父島": 47971,
    "ちちじま": 47971,
    "Chichijima": 47971,

    "南鳥島": 47991,
    "みなみとりしま": 47991,
    "Minamitorishima": 47991,
}


# ============================================================
# 入力
# ============================================================
#
# ターミナル例
# python emagram_ssi.py 輪島 2026-08-09 9
#
# 引数なしで実行した場合は下のデフォルト値を使用
# ============================================================

if len(sys.argv) == 4:
    station = sys.argv[1]
    date = sys.argv[2]
    hour = int(sys.argv[3])

else:
    station = "輪島"
    date = "2026-08-09"
    hour = 9


# ============================================================
# 入力チェック
# ============================================================

if station not in stations:
    raise ValueError(
        f"『{station}』は登録されていない地点名です。"
    )

if hour not in [9, 21]:
    raise ValueError(
        "観測時刻は9または21を指定してください。"
    )

point = stations[station]

year, month, day = map(
    int,
    date.split("-")
)


# ============================================================
# 気象庁から高層観測データ取得
# ============================================================

url = (
    "https://www.data.jma.go.jp/stats/etrn/upper/view/hourly_usp.php"
    f"?year={year}"
    f"&month={month}"
    f"&day={day}"
    f"&hour={hour}"
    f"&atm="
    f"&point={point}"
    f"&view="
)

tables = pd.read_html(url)

# 0番目：地上
# 1番目：指定気圧面
df = tables[1].copy()


# ============================================================
# 数値化
# ============================================================

cols = [
    "気温(℃)",
    "相対湿度(%)",
    "風速(m/s)",
    "風向(°)"
]

for col in cols:
    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )


# ============================================================
# MetPy用の単位を付ける
# ============================================================

prss = (
    df["気圧(hPa)"].to_numpy()
    * units.hPa
)

tmpr = (
    df["気温(℃)"].to_numpy()
    * units.degC
)

rhmd = (
    df["相対湿度(%)"].to_numpy()
)

wndsp = (
    df["風速(m/s)"].to_numpy()
    * units("m/s")
)

wnddr = (
    df["風向(°)"].to_numpy()
    * units.degrees
)


# ============================================================
# 露点・風成分
# ============================================================

dewp = mpcalc.dewpoint_from_relative_humidity(
    tmpr,
    rhmd / 100.0
)

uwnd, vwnd = mpcalc.wind_components(
    wndsp,
    wnddr
)


# ============================================================
# SSI
# ============================================================

ssi = mpcalc.showalter_index(
    prss,
    tmpr,
    dewp
)[0]


# ============================================================
# 850 hPa / 500 hPa の値を取得
# ============================================================

i850 = np.where(
    prss.magnitude == 850
)[0][0]

i500 = np.where(
    prss.magnitude == 500
)[0][0]

T850 = tmpr[i850]
Td850 = dewp[i850]

T500 = tmpr[i500]


# ============================================================
# SSI用LCL
# ============================================================

p_lcl, t_lcl = mpcalc.lcl(
    850 * units.hPa,
    T850,
    Td850
)

# ============================================================
# LCL導出用（850 hPa露点 → 等飽和混合比線）
# ============================================================

# 850 hPaでの混合比
mixing_ratio = mpcalc.saturation_mixing_ratio(
    850 * units.hPa,
    Td850
)

# LCLまでの圧力
p_mix = np.linspace(
    850,
    p_lcl.magnitude,
    100
) * units.hPa

# 各圧力での露点（混合比一定）
td_mix = mpcalc.dewpoint(
    mpcalc.vapor_pressure(
        p_mix,
        mixing_ratio
    )
)


# ============================================================
# 850 hPa気塊を500 hPaまで持ち上げる
# ============================================================

p_parcel = (
    np.linspace(
        850,
        500,
        200
    )
    * units.hPa
)

parcel_temp = mpcalc.parcel_profile(
    p_parcel,
    T850,
    Td850
)

Tparcel500 = parcel_temp[-1].to(
    "degC"
)


# ============================================================
# 数値出力
# ============================================================

print()
print("----------------------------------------")
print(f"{station}  {date}  {hour} JST")
print("----------------------------------------")

print(
    f"T850       = {T850.magnitude:.1f} ℃"
)

print(
    f"Td850      = {Td850.magnitude:.1f} ℃"
)

print(
    f"LCL        = {p_lcl.magnitude:.0f} hPa"
)

print(
    f"T500       = {T500.magnitude:.1f} ℃"
)

print(
    f"Parcel500  = {Tparcel500.magnitude:.1f} ℃"
)

print(
    f"SSI        = {ssi.magnitude:.2f}"
)

print("----------------------------------------")


# ============================================================
# エマグラム
# ============================================================

xmin = -90
xmax = 40

ymin = 100
ymax = 1020

fig = plt.figure(
    figsize=(210 / 25.4, 294 / 25.4),
    dpi=100
)

skew = SkewT(
    fig,
    rotation=0,
    aspect=150
)

skew.ax.set_xlim(
    xmin,
    xmax
)

skew.ax.set_ylim(
    ymax,
    ymin
)

skew.ax.set_xlabel(
    "Temperature (℃)"
)

skew.ax.set_ylabel(
    "Pressure (hPa)"
)


# ============================================================
# タイトル
# ============================================================

skew.ax.set_title(
    f"{station}  {year}/{month}/{day}  {hour} JST",
    loc="left"
)

skew.ax.set_title(
    f"SSI = {ssi.magnitude:.2f}",
    loc="right"
)


# ============================================================
# 気温・露点・風
# ============================================================

skew.plot(
    prss,
    tmpr,
    "red",
    linewidth=2,
    label="Temperature"
)

skew.plot(
    prss,
    dewp,
    "blue",
    linewidth=2,
    label="Dew Point"
)

skew.plot_barbs(
    prss,
    uwnd,
    vwnd
)


# ============================================================
# SSI用850 hPa Parcel
# ============================================================

skew.plot(
    p_parcel,
    parcel_temp,
    color="black",
    linewidth=2.5,
    label="850 hPa Parcel"
)


# ============================================================
# 乾燥断熱線
# ============================================================

t0 = (
    np.arange(
        200,
        360,
        10
    )
    * units.K
)

skew.plot_dry_adiabats(
    t0=t0,
    lw=0.5,
    colors="red"
)

for t in t0:

    p1 = 350 * units.hPa

    t1 = mpcalc.dry_lapse(
        p1,
        t,
        1000 * units.hPa
    )

    if t1 < xmin * units.degC:
        continue

    skew.ax.text(
        t1,
        p1,
        f"{t.magnitude}",
        fontsize=9,
        horizontalalignment="center",
        color="red"
    )


# ============================================================
# 湿潤断熱線
# ============================================================

t0 = (
    np.arange(
        245,
        320,
        5
    )
    * units.K
)

skew.plot_moist_adiabats(
    t0=t0,
    lw=0.5,
    colors="green"
)

for t in t0:

    p1 = 250 * units.hPa

    t1 = mpcalc.moist_lapse(
        p1,
        t,
        1000 * units.hPa
    )

    if t1 < xmin * units.degC:
        continue

    skew.ax.text(
        t1,
        p1,
        f"{t.magnitude}",
        fontsize=9,
        horizontalalignment="center",
        color="green"
    )


# ============================================================
# 等飽和混合比線
# ============================================================

mixing_ratio = np.array([
    0.2,
    0.4,
    0.6,
    1,
    2,
    4,
    5,
    10,
    15,
    20,
    25,
    30,
    35
]).reshape(-1, 1) * units("g/kg")

pressure = (
    np.arange(
        1000,
        10,
        -50
    )
    * units.hPa
)

skew.plot_mixing_lines(
    mixing_ratio=mixing_ratio,
    pressure=pressure,
    lw=0.5,
    colors="blue"
)


# ============================================================
# 等飽和混合比線のラベル
# ============================================================

for mr in mixing_ratio.flatten():

    p1 = 110 * units.hPa

    dewpt_label = mpcalc.dewpoint(
        mpcalc.vapor_pressure(
            p1,
            mr
        )
    )

    if (
        xmin
        <= dewpt_label.to("degC").magnitude
        <= xmax
    ):

        skew.ax.text(
            dewpt_label.to("degC").magnitude,
            p1.magnitude,
            f"{mr.magnitude:g}",
            fontsize=8,
            horizontalalignment="center",
            color="blue"
        )

# ============================================================
# 850 hPa 露点（LCL導出用）
# ============================================================

skew.ax.plot(
    Td850.magnitude,
    850,
    marker="o",
    color="gray",
    markersize=6,
    zorder=10
)

skew.ax.annotate(
    "850 hPa\nDew Point",
    xy=(
        Td850.magnitude,
        850
    ),
    xytext=(
        Td850.magnitude - 18,
        905
    ),
    fontsize=8,
    color="gray",
    arrowprops=dict(
        arrowstyle="->",
        color="gray"
    )
)

# ============================================================
# LCL表示
# ============================================================

skew.ax.plot(
    t_lcl.to("degC").magnitude,
    p_lcl.magnitude,
    marker="o",
    color="green",
    markersize=8,
    zorder=10
)

skew.ax.annotate(
    f"LCL\n{p_lcl.magnitude:.0f} hPa",
    xy=(
        t_lcl.to("degC").magnitude,
        p_lcl.magnitude
    ),
    xytext=(
        t_lcl.to("degC").magnitude - 18,
        p_lcl.magnitude + 55
    ),
    arrowprops=dict(
    arrowstyle="->",
    color="green"
    ),
    bbox=dict(
    boxstyle="round",
    facecolor="white",
    edgecolor="green",
    alpha=0.85
    ),
    fontsize=9,
)


# ============================================================
# 500 hPaの実気温
# ============================================================

skew.ax.plot(
    T500.magnitude,
    500,
    "ro",
    markersize=7,
    zorder=10
)

skew.ax.annotate(
    (
        "500 hPa 実気温\n"
        f"{T500.magnitude:.1f} ℃"
    ),
    xy=(
        T500.magnitude,
        500
    ),
    xytext=(
        T500.magnitude + 8,
        450
    ),
    fontsize=9,
    color="red",
    arrowprops=dict(
        arrowstyle="->",
        color="red"
    ),
    bbox=dict(
        boxstyle="round",
        facecolor="white",
        alpha=0.85
    )
)


# ============================================================
# 500 hPaのParcel温度
# ============================================================

skew.ax.plot(
    Tparcel500.magnitude,
    500,
    "ko",
    markersize=7,
    zorder=10
)

skew.ax.annotate(
    (
        "500 hPa 空気塊\n"
        f"{Tparcel500.magnitude:.1f} ℃"
    ),
    xy=(
        Tparcel500.magnitude,
        500
    ),
    xytext=(
        Tparcel500.magnitude - 25,
        570
    ),
    fontsize=9,
    color="black",
    arrowprops=dict(
        arrowstyle="->",
        color="black"
    ),
    bbox=dict(
        boxstyle="round",
        facecolor="white",
        alpha=0.85
    )
)

# ============================================================
# 等飽和混合比線（LCL導出用）
# ============================================================

skew.plot(
    p_mix,
    td_mix,
    color="gray",
    linestyle="--",
    linewidth=1.5,
    label="Mixing Ratio Path"
)

# ============================================================
# SSIを図示
# ============================================================

skew.ax.plot(
    [
        Tparcel500.magnitude,
        T500.magnitude
    ],
    [
        500,
        500
    ],
    color="black",
    linestyle="--",
    linewidth=1.4
)

ssi_x = (
    Tparcel500.magnitude
    + T500.magnitude
) / 2

skew.ax.annotate(
    f"SSI = {ssi.magnitude:.2f} ℃",
    xy=(
        ssi_x,
        500
    ),
    xytext=(
        ssi_x,
        565
    ),
    ha="center",
    fontsize=10,
    bbox=dict(
        boxstyle="round",
        facecolor="white",
        edgecolor="black",
        alpha=0.9
    ),
    arrowprops=dict(
        arrowstyle="-",
        color="black"
    )
)


# ============================================================
# 凡例
# ============================================================

skew.ax.legend(
    loc="lower left"
)


# ============================================================
# 保存
# ============================================================

filename = (
    f"emagram_ssi_{station}_"
    f"{str(year)[2:]}"
    f"{month:02d}"
    f"{day:02d}"
    f"{hour:02d}.png"
)

plt.savefig(
    filename,
    transparent=False,
    bbox_inches="tight"
)

print()
print(
    f"保存しました: {filename}"
)


# ============================================================
# 表示
# ============================================================

plt.show()