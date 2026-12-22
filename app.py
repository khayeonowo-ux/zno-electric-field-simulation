import json
from pathlib import Path

import matplotlib.pyplot as plt
import streamlit as st
import streamlit.components.v1 as components

from simulation.electric_field import solve_electric_field


st.set_page_config(page_title="ZnO Electric Field Simulation", page_icon="⚡", layout="wide")
st.title("⚡ ZnO 박막 전기장 분포 시뮬레이션")
st.caption("전극 형상에 따른 전위 및 전기장 분포의 개념적 비교")
st.info(
    "균일한 매질을 가정하고 라플라스 방정식으로 전위를 근사 계산합니다. "
    "실제 ZnO 입자별 전도도, 접촉 저항, 전류량 또는 전자의 개별 운동을 계산하는 모델은 아닙니다."
)

st.subheader("1. 시뮬레이션 조건")
c1, c2 = st.columns(2)
with c1:
    voltage = st.slider("인가 전압 (V)", 0.1, 5.0, 1.0, 0.1)
with c2:
    electrode = st.selectbox("3D 화면에 표시할 전극 구조", ["평평한 전극", "돌출된 전극"])

with st.spinner("전기장 분포를 계산하고 있습니다..."):
    flat = solve_electric_field(voltage=voltage, electrode_shape="평평한 전극")
    protruding = solve_electric_field(voltage=voltage, electrode_shape="돌출된 전극")
selected = flat if electrode == "평평한 전극" else protruding

st.divider()
st.subheader("2. 전위 분포 비교")
fig, axes = plt.subplots(1, 2, figsize=(12, 4), constrained_layout=True)
for ax, result, title in zip(axes, [flat, protruding], ["평평한 전극", "돌출된 전극"]):
    im = ax.imshow(result["potential"], origin="lower", cmap="viridis",
                   vmin=0, vmax=voltage, aspect="auto")
    ax.set_title(title)
    ax.set_xlabel("X (격자)")
    ax.set_ylabel("Y (격자)")
fig.colorbar(im, ax=axes, label="전위 (V)", shrink=0.85)
st.pyplot(fig)
plt.close(fig)

st.subheader("3. 전기장 크기 비교")
fig, axes = plt.subplots(1, 2, figsize=(12, 4), constrained_layout=True)
field_max = max(float(flat["E_magnitude"].max()), float(protruding["E_magnitude"].max()))
for ax, result, title in zip(axes, [flat, protruding], ["평평한 전극", "돌출된 전극"]):
    im = ax.imshow(result["E_magnitude"], origin="lower", cmap="inferno",
                   vmin=0, vmax=field_max, aspect="auto")
    ax.set_title(title)
    ax.set_xlabel("X (격자)")
    ax.set_ylabel("Y (격자)")
fig.colorbar(im, ax=axes, label="전기장 크기 (V/grid)", shrink=0.85)
st.pyplot(fig)
plt.close(fig)

st.divider()
st.subheader("4. 선택한 전극 구조의 계산값")
m1, m2, m3 = st.columns(3)
m1.metric("최대 전기장", f'{selected["max_field"]:.4f} V/grid')
m2.metric("평균 전기장", f'{selected["average_field"]:.4f} V/grid')
m3.metric("최대/평균 비율", f'{selected["concentration_ratio"]:.3f}')
st.caption(
    f'95백분위 전기장: {selected["percentile_95"]:.4f} V/grid · '
    f'반복 횟수: {selected["iterations_used"]:,}회 · '
    f'수렴 여부: {"수렴" if selected["converged"] else "반복 한도 내 미수렴"}'
)

st.divider()
st.subheader("5. 전극 형상에 따른 수치 비교")
metrics = [
    ("최대 전기장", "max_field", "V/grid"),
    ("평균 전기장", "average_field", "V/grid"),
    ("95백분위 전기장", "percentile_95", "V/grid"),
    ("전기장 집중 비율(최대/평균)", "concentration_ratio", "배"),
]
for label, key, unit in metrics:
    a, b = flat[key], protruding[key]
    change = (b - a) / a * 100.0 if abs(a) > 1e-12 else 0.0
    c1, c2, c3 = st.columns(3)
    c1.metric(f"평평한 전극 · {label}", f"{a:.4f} {unit}")
    c2.metric(f"돌출된 전극 · {label}", f"{b:.4f} {unit}")
    c3.metric("돌출형의 변화율", f"{change:+.2f}%")

    fig, ax = plt.subplots(figsize=(6, 3))
    ax.bar(["평평한 전극", "돌출된 전극"], [a, b])
    ax.set_ylabel(unit)
    ax.set_title(label)
    ax.grid(axis="y", alpha=0.25)
    st.pyplot(fig)
    plt.close(fig)

if not flat["converged"] or not protruding["converged"]:
    st.warning("일부 계산이 반복 횟수 안에 수렴 기준에 도달하지 못했습니다. 해당 결과는 확정적인 결론으로 사용하지 마세요.")
else:
    st.success("두 구조 모두 설정한 수렴 기준에 도달했습니다.")

field_data = {
    "Ex": selected["Ex"].tolist(),
    "Ey": selected["Ey"].tolist(),
    "E_magnitude": selected["E_magnitude"].tolist(),
}
scene_path = Path(__file__).parent / "components" / "three_scene.html"
st.divider()
st.subheader("6. 3D 박막 구조와 전기장")
if scene_path.exists():
    html = scene_path.read_text(encoding="utf-8")
    html = html.replace(
        "const FIELD_DATA = __FIELD_DATA__;",
        "const FIELD_DATA = " + json.dumps(field_data) + ";",
    )
    html = html.replace(
        'const ELECTRODE_SHAPE = "__ELECTRODE_SHAPE__";',
        'const ELECTRODE_SHAPE = "' + electrode + '";',
    )
    components.html(html, height=650, scrolling=False)
else:
    st.error("components/three_scene.html 파일을 찾을 수 없습니다.")

st.divider()
st.subheader("7. 계산 모델의 가정과 한계")
st.markdown(
    """
- 계산 원리: 전하가 없는 균일한 영역에서 전위가 라플라스 방정식 ∇²V = 0을 만족한다고 가정했습니다.
- 전기장: 계산된 전위의 기울기로부터 E = -∇V를 구했습니다.
- 경계 조건: 전극은 고정 전위, 전극이 없는 바깥 경계는 절연 경계로 단순화했습니다.
- 비교 지표: 최대/평균 전기장 비율은 분포의 상대적 집중 정도를 보는 보조 지표입니다.
- 실제 박막은 입자 접촉, 공극, 입계, 전극 접촉 상태에 따라 전도도가 달라질 수 있으나 이 모델은 이를 직접 계산하지 않습니다.
- 3D 입자 배열과 전자 이동은 원리 설명용 개념도이며 실제 측정 영상이나 전자 궤적이 아닙니다.
"""
)
