
import streamlit as st
import streamlit.components.v1 as components
import matplotlib.pyplot as plt
import numpy as np
import json

from pathlib import Path
from simulation.electric_field import solve_electric_field


# 페이지 설정
st.set_page_config(
    page_title="ZnO Electric Field Simulation",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ ZnO Thin Film 3D Simulation")
st.caption("전극 구조에 따른 전기장 분포와 박막 내부 전하 이동 탐구")


# 1. 시뮬레이션 조건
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


# 2. 선택한 전극 구조 계산
result = solve_electric_field(
    voltage=voltage,
    electrode_shape=electrode
)


# 3. 2D 전위 분포
st.divider()
st.subheader("2. 전위 분포")

fig1, ax1 = plt.subplots()

plot1 = ax1.imshow(
    result["potential"],
    origin="lower",
    cmap="viridis",
    aspect="auto"
)

ax1.set_title("Electric Potential Distribution")
ax1.set_xlabel("X position")
ax1.set_ylabel("Y position")

fig1.colorbar(plot1, ax=ax1, label="Voltage (V)")
st.pyplot(fig1)
plt.close(fig1)


# 4. 2D 전기장 분포
st.subheader("3. 전기장 분포")

fig2, ax2 = plt.subplots()

plot2 = ax2.imshow(
    result["E_magnitude"],
    origin="lower",
    cmap="inferno",
    aspect="auto"
)

ax2.set_title("Electric Field Magnitude")
ax2.set_xlabel("X position")
ax2.set_ylabel("Y position")

fig2.colorbar(
    plot2,
    ax=ax2,
    label="Electric Field (V/grid unit)"
)

st.pyplot(fig2)
plt.close(fig2)


# 5. 선택한 전극의 분석 결과
st.divider()
st.subheader("4. 선택한 전극의 분석 결과")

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


# 6. 두 전극 구조 비교 계산
st.divider()
st.subheader("5. 전극 구조별 전기장 비교")

flat_result = solve_electric_field(
    voltage=voltage,
    electrode_shape="평평한 전극"
)

protruding_result = solve_electric_field(
    voltage=voltage,
    electrode_shape="돌출된 전극"
)

comparison_data = {
    "평평한 전극": flat_result,
    "돌출된 전극": protruding_result
}

metric_names = [
    "max_field",
    "average_field",
    "concentration_ratio"
]

metric_labels = [
    "최대 전기장",
    "평균 전기장",
    "전기장 집중 비율"
]

for key, label in zip(metric_names, metric_labels):

    flat_value = flat_result[key]
    protruding_value = protruding_result[key]

    col1, col2 = st.columns(2)

    col1.metric(
        f"평평한 전극 - {label}",
        f"{flat_value:.4f}"
    )

    col2.metric(
        f"돌출된 전극 - {label}",
        f"{protruding_value:.4f}",
        delta=f"{protruding_value - flat_value:+.4f}"
    )


# 비교 그래프
fig3, ax3 = plt.subplots(figsize=(9, 4))

x = np.arange(3)
width = 0.35

flat_values = [
    flat_result["max_field"],
    flat_result["average_field"],
    flat_result["concentration_ratio"]
]

protruding_values = [
    protruding_result["max_field"],
    protruding_result["average_field"],
    protruding_result["concentration_ratio"]
]

ax3.bar(
    x - width / 2,
    flat_values,
    width,
    label="Flat electrode"
)

ax3.bar(
    x + width / 2,
    protruding_values,
    width,
    label="Protruding electrode"
)

ax3.set_xticks(x)
ax3.set_xticklabels(metric_labels)
ax3.set_ylabel("Calculated value")
ax3.set_title("Electric Field Comparison")
ax3.legend()

st.pyplot(fig3)
plt.close(fig3)


# 7. 3D 모델에 전달할 데이터
field_data = {
    "Ex": result["Ex"].tolist(),
    "Ey": result["Ey"].tolist(),
    "E_magnitude": result["E_magnitude"].tolist()
}


# 8. Three.js HTML 파일 불러오기
scene_path = (
    Path(__file__).parent
    / "components"
    / "three_scene.html"
)

if scene_path.exists():

    html = scene_path.read_text(encoding="utf-8")

    data_string = json.dumps(field_data)

    html = html.replace(
        "const FIELD_DATA = __FIELD_DATA__;",
        "const FIELD_DATA = " + data_string + ";"
    )

    html = html.replace(
        'const ELECTRODE_SHAPE = "__ELECTRODE_SHAPE__";',
        'const ELECTRODE_SHAPE = "' + electrode + '";'
    )

    st.divider()
    st.subheader("6. 3D 박막 구조와 전기장")

    components.html(
        html,
        height=650,
        scrolling=False
    )

else:
    st.error(
        "components/three_scene.html 파일을 찾을 수 없습니다."
    )


# 9. 탐구 모델의 한계
st.divider()
st.subheader("7. 시뮬레이션 해석 시 주의점")

st.info(
    "이 모델은 균일한 매질을 가정한 단순화된 2차원 전기장 계산입니다. "
    "실제 ZnO 입자 사이의 접촉 저항, 불균일한 전도도, "
    "전하 운반자의 농도 및 실제 전류 경로를 직접 계산하지 않습니다. "
    "따라서 전극 구조에 따른 전기장 분포의 개념적 차이를 비교하는 데 사용합니다."
)
