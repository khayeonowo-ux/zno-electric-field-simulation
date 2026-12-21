
import streamlit as st

st.set_page_config(
    page_title="ZnO Thin Film Simulation",
    page_icon="⚡",
    layout="wide"
)

st.title("ZnO Thin Film 3D Simulation")
st.caption("전극 구조에 따른 전기장 분포와 박막 내부 전류 경로 탐구")

st.divider()

st.subheader("1. 시뮬레이션 조건")

col1, col2 = st.columns(2)

with col1:
    voltage = st.slider(
        "인가 전압 (V)",
        min_value=0.1,
        max_value=5.0,
        value=1.0,
        step=0.1
    )

with col2:
    electrode = st.selectbox(
        "전극 구조",
        ["평평한 전극", "돌출된 전극"]
    )

st.write(f"선택한 전압: {voltage:.1f} V")
st.write(f"선택한 전극: {electrode}")

st.divider()

st.subheader("2. 박막 구조")

st.info(
    "이 영역에 유리 기판, ZnO 입자 박막, "
    "구리 전극의 3D 모델을 연결할 예정입니다."
)

st.divider()

st.subheader("3. 전기장 분석")

st.info(
    "전기장 계산 기능을 연결한 뒤 "
    "전위 분포와 전기장 세기를 표시할 예정입니다."
)

st.divider()

st.subheader("4. 탐구 목적")

st.write(
    "전극의 미세 구조 변화가 산화물 박막 주변의 "
    "전기장 분포에 미치는 영향을 비교한다."
)
