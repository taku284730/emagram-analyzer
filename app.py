import streamlit as st
import matplotlib.pyplot as plt

from emagram_ssi_web import draw_emagram_ssi
from emagram_convective_web import draw_emagram_convective


# ============================================================
# ページ設定
# ============================================================

st.set_page_config(
    page_title="エマグラム解析ツール",
    layout="wide"
)

st.title("エマグラム解析ツール")


# ============================================================
# 地点
# ============================================================

stations = {
    "稚内": 47401,
    "札幌": 47412,
    "釧路": 47418,
    "秋田": 47582,
    "輪島": 47600,
    "館野": 47646,
    "八丈島": 47678,
    "松江": 47741,
    "潮岬": 47778,
    "福岡": 47807,
    "鹿児島": 47827,
    "名瀬": 47909,
    "石垣島": 47918,
    "南大東島": 47945,
    "父島": 47971,
    "南鳥島": 47991,
}


# ============================================================
# サイドバー
# ============================================================

with st.sidebar:

    st.header("解析条件")

    station = st.selectbox(
        "地点",
        list(stations.keys())
    )

    date = st.date_input(
        "観測日"
    )

    hour = st.radio(
        "観測時刻",
        [9, 21],
        format_func=lambda x: f"{x} JST",
        horizontal=True
    )

    mode = st.radio(
        "解析モード",
        ["SSI解析", "対流解析"]
    )

    draw_button = st.button(
        "描画",
        type="primary",
        use_container_width=True
    )
    st.divider()
    st.caption("Emagram Analyzer")
    st.caption("Version 1.0 Beta")
    st.caption("© Takuro Odagawa")

# ============================================================
# 描画
# ============================================================

if draw_button:

    with st.spinner(
        "気象庁の高層観測データを取得しています..."
    ):

        if mode == "SSI解析":

            fig, results = draw_emagram_ssi(
                station,
                date,
                hour
            )

        elif mode == "対流解析":

            fig, results = draw_emagram_convective(
                station,
                date,
                hour
            )


    # ========================================================
    # エマグラム + 解析結果
    # ========================================================

    graph_col, result_col = st.columns(
        [3, 1]
    )

    with graph_col:

        st.pyplot(
            fig,
            use_container_width=True
        )


    with result_col:

        st.subheader("解析結果")


        # ----------------------------------------------------
        # SSI解析
        # ----------------------------------------------------

        if mode == "SSI解析":

            st.metric(
                "SSI",
                f"{results['SSI']:.2f}"
            )

            st.metric(
                "850 hPa 気温",
                f"{results['T850']:.1f} ℃"
            )

            st.metric(
                "850 hPa 露点",
                f"{results['Td850']:.1f} ℃"
            )

            st.metric(
                "LCL",
                f"{results['LCL']:.0f} hPa"
            )

            st.metric(
                "500 hPa 実気温",
                f"{results['T500']:.1f} ℃"
            )

            st.metric(
                "500 hPa 空気塊",
                f"{results['Parcel500']:.1f} ℃"
            )


        # ----------------------------------------------------
        # 対流解析
        # ----------------------------------------------------

        elif mode == "対流解析":

            st.metric(
                "SSI",
                f"{results['SSI']:.2f}"
            )

            st.metric(
                "SBCAPE",
                f"{results['SBCAPE']:.0f} J/kg"
            )

            st.metric(
                "SBCIN",
                f"{results['SBCIN']:.0f} J/kg"
            )

            st.metric(
                "LCL",
                f"{results['LCL']:.0f} hPa"
            )

            st.metric(
                "LFC",
                (
                    f"{results['LFC']:.0f} hPa"
                    if results["LFC"] is not None
                    else "なし"
                )
            )

            st.metric(
                "EL",
                (
                    f"{results['EL']:.0f} hPa"
                    if results["EL"] is not None
                    else "なし"
                )
            )


    plt.close(fig)