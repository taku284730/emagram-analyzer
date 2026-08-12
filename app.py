import streamlit as st
import matplotlib.pyplot as plt

from emagram_ssi_web import draw_emagram_ssi
from emagram_convective_web import draw_emagram_convective

st.title("エマグラム解析ツール")

# 地点
station = st.selectbox(
    "地点",
    ["輪島", "館野", "札幌", "福岡"]
)

# 日付
date = st.date_input("観測日")

# 観測時刻
hour = st.radio(
    "観測時刻",
    [9, 21],
    horizontal=True
)

# 解析モード
mode = st.radio(
    "解析モード",
    ["SSI解析", "対流解析"],
    horizontal=True
)

if st.button("描画"):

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

    graph_col, result_col = st.columns(
        [3, 1]
    )

    with graph_col:
        st.pyplot(fig)

    with result_col:

        st.subheader("解析結果")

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