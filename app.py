
import streamlit as st
import matplotlib.pyplot as plt
import numpy as np

from simulation.electric_field import solve_electric_field

st.set_page_config(
    page_title="ZnO Electric Field Simulation",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ ZnO Thin Film Electric Field Simulation")
st.caption("전극 구조에 따른 전기장 분포 비교")

st.divider()

st.subheader("1. 시뮬레이션 조건")

col1, col2 = st.columns(2)

with col1:
    voltage = st.slider(
        "인가 전압 (V)",
        0.1, 5.0, 1.0, 0.1
    )

with col2:
    electrode = st.selectbox(
        "전극 구조",
        ["평평한 전극", "돌출된 전극"]
    )

# 전기장 계산
result = solve_electric_field(
    voltage=voltage,
    electrode_shape=electrode
)

st.divider()

st.subheader("2. 전위 분포")

fig1, ax1 = plt.subplots()

potential_plot = ax1.imshow(
    result["potential"],
    origin="lower",
    cmap="viridis",
    aspect="auto"
)

ax1.set_title("Electric Potential Distribution")
ax1.set_xlabel("X position")
ax1.set_ylabel("Y position")

fig1.colorbar(potential_plot, ax=ax1, label="Voltage (V)")

st.pyplot(fig1)
plt.close(fig1)

st.divider()

st.subheader("3. 전기장 분포")

fig2, ax2 = plt.subplots()

field_plot = ax2.imshow(
    result["E_magnitude"],
    origin="lower",
    cmap="inferno",
    aspect="auto"
)

ax2.set_title("Electric Field Magnitude")
ax2.set_xlabel("X position")
ax2.set_ylabel("Y position")

fig2.colorbar(field_plot, ax=ax2, label="Electric Field (V/grid unit)")

st.pyplot(fig2)
plt.close(fig2)

st.divider()

st.subheader("4. 전기장 분석 결과")

c1, c2, c3 = st.columns(3)

c1.metric(
    "최대 전기장",
    f'{result["max_field"]:.4f}'
)

c2.metric(
    "평균 전기장",
    f'{result["average_field"]:.4f}'
)

c3.metric(
    "전기장 집중 비율",
    f'{result["concentration_ratio"]:.3f}'
)

st.caption(
    "전기장 집중 비율 = 최대 전기장 / 평균 전기장"
)

st.info(
    "본 결과는 균일한 매질을 가정한 2차원 전위 계산 모델이며, "
    "실제 ZnO 박막의 전류나 입자 간 접촉 저항을 직접 측정한 결과는 아닙니다."
)
