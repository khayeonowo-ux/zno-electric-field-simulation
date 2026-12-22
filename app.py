import streamlit as st
import streamlit.components.v1 as components
import matplotlib.pyplot as plt
import numpy as np
import json

from pathlib import Path
from simulation.electric_field import solve_electric_field

st.set_page_config(
    page_title="ZnO Electric Field Simulation",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ ZnO Thin Film 3D Simulation")
st.caption("전극 구조에 따른 전기장 분포와 박막 내부 전류 경로 탐구")

st.divider()

# 1. 시뮬레이션 조건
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

# 2. 전기장 계산
result = solve_electric_field(
    voltage=voltage,
    electrode_shape=electrode
)

st.divider()

# 3. 2D 전위 분포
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

# 5. 분석 결과
st.subheader("4. 전기장 분석 결과")

c1, c2, c3 = st.columns(3)

c1.metric("최대 전기장", f'{result["max_field"]:.4f}')
c2.metric("평균 전기장", f'{result["average_field"]:.4f}')
c3.metric("전기장 집중 비율", f'{result["concentration_ratio"]:.3f}')

# 6. 3D 모델에 전달할 데이터 구성
field_data = {
    "Ex": result["Ex"].tolist(),
    "Ey": result["Ey"].tolist(),
    "E_magnitude": result["E_magnitude"].tolist()
}

# 7. Three.js HTML 파일 불러오기
scene_path = (
    Path(__file__).parent
    / "components"
    / "three_scene.html"
)

if scene_path.exists():

    html = scene_path.read_text(encoding="utf-8")

    # 계산 결과를 JavaScript 코드에 삽입
    data_string = json.dumps(field_data)

    # 계산 결과를 JavaScript 코드에 삽입
    data_string = json.dumps(field_data)

    html = html.replace(
        "const FIELD_DATA = __FIELD_DATA__;",
        "const FIELD_DATA = " + data_string + ";"
    )

    # 선택한 전극 구조를 3D 모델에 전달
    html = html.replace(
        'const ELECTRODE_SHAPE = "__ELECTRODE_SHAPE__";',
        'const ELECTRODE_SHAPE = "' + electrode + '";'
    )

    st.divider()
    st.subheader("5. 3D 박막 구조와 전기장")

    components.html(
        html,
        height=650,
        scrolling=False
    )

else:
    st.error("components/three_scene.html 파일을 찾을 수 없습니다.")

st.caption(
    "이 시뮬레이션은 균일한 매질을 가정한 2차원 전기장 모델입니다. "
    "3D 화면은 계산 결과를 단순화하여 시각화합니다."
)
