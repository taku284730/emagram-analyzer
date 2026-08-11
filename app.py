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

    with st.spinner("気象庁の高層観測データを取得しています..."):

        if mode == "SSI解析":

            fig = draw_emagram_ssi(
                station,
                date,
                hour
            )

        elif mode == "対流解析":

            fig = draw_emagram_convective(
                station,
                date,
                hour
            )

        st.pyplot(fig)

        plt.close(fig)