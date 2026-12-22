import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
import streamlit as st
import streamlit.components.v1 as components

from simulation.electric_field import solve_electric_field


# --------------------------------------------------
# 페이지 설정
# --------------------------------------------------

st.set_page_config(
    page_title="ZnO Electric Field Simulation",
    page_icon="⚡",
    layout="wide"
)

# 그래프의 한글 글꼴 (Streamlit Cloud에서는 packages.txt의 fonts-nanum 사용)
for _path in font_manager.findSystemFonts():
    if "NanumGothic" in _path:
        font_manager.fontManager.addfont(_path)

_installed = {f.name for f in font_manager.fontManager.ttflist}

for _name in ["NanumGothic", "Malgun Gothic", "AppleGothic",
              "Noto Sans CJK KR", "Noto Sans CJK JP"]:
    if _name in _installed:
        plt.rcParams["font.family"] = _name
        break

plt.rcParams["axes.unicode_minus"] = False

# 2D 그래프와 3D 화면이 함께 사용하는 전기장 색상표
FIELD_CMAP = "inferno"

st.title("⚡ ZnO 박막 전기장 분포 시뮬레이션")
st.caption("전극 형상에 따른 전위 및 전기장 분포의 개념적 비교")

st.info(
    "균일한 매질을 가정하고 라플라스 방정식으로 전위를 근사 계산합니다. "
    "실제 ZnO 입자별 전도도, 접촉 저항, 전류량 또는 "
    "전자의 개별 운동을 계산하는 모델은 아닙니다."
)


# --------------------------------------------------
# 계산 결과 보완 함수
# --------------------------------------------------

def normalize_result(result):
    """계산 함수의 반환값 이름을 통일하고 누락 항목을 보완한다."""

    result = dict(result)

    # 전위 배열 이름 통일
    if "potential" not in result:
        if "V" in result:
            result["potential"] = result["V"]
        else:
            raise KeyError(
                "전위 배열이 없습니다. "
                "electric_field.py의 반환값을 확인하세요."
            )

    # 전기장 배열 확인
    required_arrays = ["Ex", "Ey", "E_magnitude"]

    for key in required_arrays:
        if key not in result:
            raise KeyError(
                f"계산 결과에 {key} 항목이 없습니다. "
                "electric_field.py를 확인하세요."
            )

    field_values = np.asarray(result["E_magnitude"], dtype=float)

    # 통계값이 없으면 직접 계산
    if "max_field" not in result:
        result["max_field"] = float(np.max(field_values))

    if "average_field" not in result:
        result["average_field"] = float(np.mean(field_values))

    if "percentile_95" not in result:
        result["percentile_95"] = float(
            np.percentile(field_values, 95)
        )

    if "concentration_ratio" not in result:
        average = result["average_field"]
        result["concentration_ratio"] = (
            result["max_field"] / average
            if average > 0 else 0.0
        )

    if "iterations_used" not in result:
        result["iterations_used"] = result.get("iterations", 0)

    if "converged" not in result:
        result["converged"] = False

    return result


# --------------------------------------------------
# 시뮬레이션 조건
# --------------------------------------------------

st.subheader("1. 시뮬레이션 조건")

c1, c2 = st.columns(2)

with c1:
    voltage = st.slider(
        "인가 전압 (V)",
        min_value=0.1,
        max_value=5.0,
        value=1.0,
        step=0.1
    )

with c2:
    electrode = st.selectbox(
        "3D 화면에 표시할 전극 구조",
        ["평평한 전극", "돌출된 전극"]
    )


# --------------------------------------------------
# 전기장 계산
# --------------------------------------------------

with st.spinner("전기장 분포를 계산하고 있습니다..."):

    try:
        flat = normalize_result(
            solve_electric_field(
                voltage=voltage,
                electrode_shape="평평한 전극"
            )
        )

        protruding = normalize_result(
            solve_electric_field(
                voltage=voltage,
                electrode_shape="돌출된 전극"
            )
        )

    except Exception as error:
        st.error("전기장 계산 중 오류가 발생했습니다.")
        st.exception(error)
        st.stop()


selected = (
    flat
    if electrode == "평평한 전극"
    else protruding
)


# --------------------------------------------------
# 2. 전위 분포 비교
# --------------------------------------------------

st.divider()
st.subheader("2. 전위 분포 비교")

fig, axes = plt.subplots(
    1, 2,
    figsize=(12, 4),
    constrained_layout=True
)

for ax, result, title in zip(
    axes,
    [flat, protruding],
    ["평평한 전극", "돌출된 전극"]
):
    im = ax.imshow(
        result["potential"],
        origin="lower",
        cmap="viridis",
        vmin=0,
        vmax=voltage,
        aspect="auto"
    )

    ax.set_title(title)
    ax.set_xlabel("X (격자)")
    ax.set_ylabel("Y (격자)")

fig.colorbar(
    im,
    ax=axes,
    label="전위 (V)",
    shrink=0.85
)

st.pyplot(fig)
plt.close(fig)


# --------------------------------------------------
# 3. 전기장 크기 비교
# --------------------------------------------------

st.subheader("3. 전기장 크기 비교")

fig, axes = plt.subplots(
    1, 2,
    figsize=(12, 4),
    constrained_layout=True
)

field_max = max(
    float(np.max(flat["E_magnitude"])),
    float(np.max(protruding["E_magnitude"]))
)

for ax, result, title in zip(
    axes,
    [flat, protruding],
    ["평평한 전극", "돌출된 전극"]
):
    im = ax.imshow(
        result["E_magnitude"],
        origin="lower",
        cmap=FIELD_CMAP,
        vmin=0,
        vmax=field_max,
        aspect="auto"
    )

    ax.set_title(title)
    ax.set_xlabel("X (격자)")
    ax.set_ylabel("Y (격자)")

fig.colorbar(
    im,
    ax=axes,
    label="전기장 크기 (V/grid)",
    shrink=0.85
)

st.pyplot(fig)
plt.close(fig)


# --------------------------------------------------
# 4. 선택한 전극 구조의 계산값
# --------------------------------------------------

st.divider()
st.subheader("4. 선택한 전극 구조의 계산값")

m1, m2, m3 = st.columns(3)

m1.metric(
    "최대 전기장",
    f'{selected["max_field"]:.4f} V/grid'
)

m2.metric(
    "평균 전기장",
    f'{selected["average_field"]:.4f} V/grid'
)

m3.metric(
    "최대/평균 비율",
    f'{selected["concentration_ratio"]:.3f}'
)

st.caption(
    f'95백분위 전기장: '
    f'{selected["percentile_95"]:.4f} V/grid · '
    f'반복 횟수: {selected["iterations_used"]:,}회 · '
    f'수렴 여부: '
    f'{"수렴" if selected["converged"] else "반복 한도 내 미수렴"}'
)


# --------------------------------------------------
# 5. 전극 형상에 따른 수치 비교
# --------------------------------------------------

st.divider()
st.subheader("5. 전극 형상에 따른 수치 비교")

metrics = [
    ("최대 전기장", "max_field", "V/grid"),
    ("평균 전기장", "average_field", "V/grid"),
    ("95백분위 전기장", "percentile_95", "V/grid"),
    ("전기장 집중 비율(최대/평균)", "concentration_ratio", "배"),
]

for label, key, unit in metrics:

    a = float(flat[key])
    b = float(protruding[key])

    change = (
        (b - a) / abs(a) * 100.0
        if abs(a) > 1e-12
        else 0.0
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        f"평평한 전극 · {label}",
        f"{a:.4f} {unit}"
    )

    c2.metric(
        f"돌출된 전극 · {label}",
        f"{b:.4f} {unit}"
    )

    c3.metric(
        "돌출형의 변화율",
        f"{change:+.2f}%"
    )

    fig, ax = plt.subplots(figsize=(6, 3))

    ax.bar(
        ["평평한 전극", "돌출된 전극"],
        [a, b]
    )

    ax.set_ylabel(unit)
    ax.set_title(label)
    ax.grid(axis="y", alpha=0.25)

    st.pyplot(fig)
    plt.close(fig)


# --------------------------------------------------
# 5-1. 변화율 표와 그래프
# --------------------------------------------------

def change_rate(base, value):
    return (value - base) / abs(base) * 100.0 if abs(base) > 1e-12 else 0.0


st.markdown("#### 변화율 요약 (평평한 전극 기준)")

summary = pd.DataFrame(
    [
        {
            "지표": label,
            "단위": unit,
            "평평한 전극": float(flat[key]),
            "돌출된 전극": float(protruding[key]),
            "변화율(%)": change_rate(flat[key], protruding[key]),
        }
        for label, key, unit in metrics
    ]
)

st.dataframe(
    summary.style.format({
        "평평한 전극": "{:.5f}",
        "돌출된 전극": "{:.5f}",
        "변화율(%)": "{:+.2f}",
    }),
    hide_index=True
)

short_labels = ["최대", "평균", "95백분위", "최대/평균"]

fig, ax = plt.subplots(figsize=(8, 3.5))
bars = ax.bar(short_labels, summary["변화율(%)"])
ax.bar_label(bars, fmt="%+.2f%%")
ax.axhline(0, color="black", linewidth=0.8)
ax.margins(y=0.18)
ax.set_ylabel("변화율 (%)")
ax.set_title("돌출된 전극의 변화율")
st.pyplot(fig)
plt.close(fig)


# --------------------------------------------------
# 5-2. 대조 계산: 전극 간격을 같게 맞춘 비교
# --------------------------------------------------

st.markdown("#### 대조 계산: 전극 간격을 같게 맞추면?")

st.markdown(
    "돌출 전극은 모양만 바뀌는 것이 아니라 마주 보는 전극 사이의 거리도 "
    "**109칸에서 95칸으로** 줄어듭니다. 그래서 평평한 전극의 간격도 95칸으로 "
    "맞춘 계산을 추가해, 거리의 영향을 분리해 봅니다."
)


@st.cache_data
def solve_case(voltage, shape, offset=5):
    return solve_electric_field(
        voltage=voltage,
        electrode_shape=shape,
        electrode_offset=offset
    )


flat_same_gap = solve_case(voltage, "평평한 전극", 12)

control = pd.DataFrame(
    [
        {
            "지표": label,
            "평평(간격 109)": float(flat[key]),
            "평평(간격 95)": float(flat_same_gap[key]),
            "돌출(간격 95)": float(protruding[key]),
            "같은 간격에서의 변화율(%)":
                change_rate(flat_same_gap[key], protruding[key]),
        }
        for label, key, _ in metrics
    ]
)

st.dataframe(
    control.style.format({
        "평평(간격 109)": "{:.5f}",
        "평평(간격 95)": "{:.5f}",
        "돌출(간격 95)": "{:.5f}",
        "같은 간격에서의 변화율(%)": "{:+.2f}",
    }),
    hide_index=True
)


# --------------------------------------------------
# 5-3. 전압에 따른 변화
# --------------------------------------------------

st.markdown("#### 전압에 따른 전기장 변화")

rows = []

for v in [0.1, 1.0, 2.0, 3.0, 4.0, 5.0]:
    for shape in ["평평한 전극", "돌출된 전극"]:
        r = solve_case(v, shape)
        rows.append({
            "전압(V)": v,
            "전극": shape,
            "최대": r["max_field"],
            "평균": r["average_field"],
            "95백분위": r["percentile_95"],
            "최대/평균": r["concentration_ratio"],
            "수렴": "수렴" if r["converged"] else "미수렴",
        })

sweep = pd.DataFrame(rows)

st.dataframe(
    sweep.style.format({
        "전압(V)": "{:.1f}",
        "최대": "{:.5f}",
        "평균": "{:.5f}",
        "95백분위": "{:.5f}",
        "최대/평균": "{:.3f}",
    }),
    hide_index=True
)

fig, axes = plt.subplots(1, 3, figsize=(12, 3.5), constrained_layout=True)

for ax, column in zip(axes, ["최대", "평균", "95백분위"]):
    for shape, marker in [("평평한 전극", "o"), ("돌출된 전극", "s")]:
        part = sweep[sweep["전극"] == shape]
        ax.plot(part["전압(V)"], part[column], marker=marker, label=shape)
    ax.set_title(f"{column} 전기장")
    ax.set_xlabel("전압 (V)")
    ax.set_ylabel("V/grid")
    ax.grid(alpha=0.25)
    ax.legend()

st.pyplot(fig)
plt.close(fig)


# --------------------------------------------------
# 수렴 상태
# --------------------------------------------------

if not flat["converged"] or not protruding["converged"]:

    st.warning(
        "일부 계산이 반복 횟수 안에 수렴 기준에 "
        "도달하지 못했습니다. 해당 결과는 확정적인 결론으로 사용하지 마세요."
    )

else:

    st.success(
        "두 구조 모두 설정한 수렴 기준에 도달했습니다."
    )


# --------------------------------------------------
# 6. 3D 박막 구조와 전기장
# --------------------------------------------------

st.divider()
st.subheader("6. 3D 박막 구조와 전기장")

potential = np.asarray(selected["potential"])

# 전극 칸은 전위가 0 V 또는 인가 전압으로 고정되어 있다.
electrode_cells = (potential == voltage) | (potential == 0.0)

field_data = {
    "Ex": np.round(selected["Ex"], 8).tolist(),
    "Ey": np.round(selected["Ey"], 8).tolist(),
    "E_magnitude": np.round(selected["E_magnitude"], 8).tolist(),
    "electrode": electrode_cells.astype(int).tolist(),
    # 2D 그래프와 같은 색상 범위(0 ~ 두 구조의 최댓값)
    "color_max": field_max,
    "colormap": np.round(
        plt.get_cmap(FIELD_CMAP)(np.linspace(0, 1, 256))[:, :3], 4
    ).tolist()
}

st.caption(
    f"3D 색상은 위 2D 전기장 그래프와 같은 색상표({FIELD_CMAP})와 "
    f"같은 범위(0 ~ {field_max:.4f} V/grid)를 사용합니다. "
    "입자 배열은 현미경 관찰 데이터가 아닌 **개념적 모델**입니다."
)

scene_path = (
    Path(__file__).parent
    / "components"
    / "three_scene.html"
)

if scene_path.exists():

    html = scene_path.read_text(encoding="utf-8")

    html = html.replace(
        "const FIELD_DATA = __FIELD_DATA__;",
        "const FIELD_DATA = " + json.dumps(field_data) + ";"
    )

    html = html.replace(
        'const ELECTRODE_SHAPE = "__ELECTRODE_SHAPE__";',
        'const ELECTRODE_SHAPE = '
        + json.dumps(electrode, ensure_ascii=False)
        + ';'
    )

    components.html(
        html,
        height=700,
        scrolling=False
    )

else:

    st.error(
        "components/three_scene.html 파일을 찾을 수 없습니다."
    )


# --------------------------------------------------
# 7. 계산 모델의 가정과 한계
# --------------------------------------------------

st.divider()
st.subheader("7. 계산 모델의 가정과 한계")

st.markdown(
    """
- **계산 원리:** 전하가 없는 균일한 영역에서 전위가
  라플라스 방정식 ∇²V = 0을 만족한다고 가정했습니다.
- **전기장:** 계산된 전위의 기울기로부터 E = -∇V를 구했습니다.
- **경계 조건:** 전극은 고정 전위, 전극이 없는 바깥 경계는
  절연 경계로 단순화했습니다.
- **비교 지표:** 최대/평균 전기장 비율은 분포의 상대적
  집중 정도를 살펴보는 보조 지표입니다.
- 실제 박막은 입자 접촉, 공극, 입계, 전극 접촉 상태에 따라
  전도도가 달라질 수 있으나 이 모델은 이를 직접 계산하지 않습니다.
- 3D 입자 배열과 전자 이동은 원리 설명용 개념도이며
  실제 측정 영상이나 전자의 실제 궤적이 아닙니다.
"""
)

st.markdown("#### 전기장과 전류는 다릅니다")

st.markdown(
    """
- **전기장** E(V/m)는 전위의 기울기이고, **전류 밀도** J(A/m²)는 실제
  전하의 흐름입니다. 둘의 관계는 J = σE이며, 전도도 σ를 알아야 합니다.
- σ는 전하 농도와 이동도(σ = nqμ), 입자 간 접촉 저항, 공극, 입계에
  따라 달라집니다. 이 프로그램은 이 값들을 계산하지 않으므로
  **전류를 구하지 않습니다.**
- 전자 이동 애니메이션은 전기장 반대 방향이라는 **개념**을 표현한
  것이며, 전자의 실제 속도나 궤적이 아닙니다.
- 3D의 입자 연결 경로는 가상으로 배치한 구들이 겹치는지를 판정한
  것이며, 실제 박막의 전도 경로가 아닙니다. 입자 배치는 전기장 계산에
  영향을 주지 않습니다.
"""
)


# --------------------------------------------------
# 8. 탐구 결과 정리
# --------------------------------------------------

st.divider()
st.subheader("8. 탐구 결과 정리")

max_change = change_rate(flat["max_field"], protruding["max_field"])
avg_change = change_rate(flat["average_field"], protruding["average_field"])
same_avg_change = change_rate(
    flat_same_gap["average_field"], protruding["average_field"]
)
same_max_change = change_rate(
    flat_same_gap["max_field"], protruding["max_field"]
)

st.markdown(
    f"""
**1. 전극의 형상이 전기장 분포에 어떤 영향을 주는가?**
돌출 전극은 최대 전기장이 {max_change:+.2f}%, 평균 전기장이
{avg_change:+.2f}% 달랐습니다. 전극 간격을 같게 맞추면 각각
{same_max_change:+.2f}%, {same_avg_change:+.2f}%입니다. 따라서 평균의
증가는 상당 부분 간격 감소의 영향입니다.

**2. 최대 전기장과 평균 전기장의 차이는 무엇을 의미하는가?**
비율이 클수록 전기장이 좁은 곳에 몰려 있다는 뜻입니다. 평평한 전극은
{flat["concentration_ratio"]:.2f}배, 돌출 전극은
{protruding["concentration_ratio"]:.2f}배입니다. 단, 날카로운 모서리의
최댓값은 격자를 촘촘하게 할수록 달라지므로 절댓값보다 경향을 봐야 합니다.

**3. 전극 구조에 따라 집중 정도가 달라지는가?**
달라집니다. 이 모델에서는 얇은 평판 전극의 끝이, 폭이 두꺼운 돌출
블록의 모서리보다 전기장이 더 강하게 몰렸습니다. "돌출되면 항상 최대
전기장이 커진다"고 일반화할 수 없으며, 돌기의 크기와 뾰족함에 따라
달라질 수 있습니다.

**4. 전기장 분포와 전하 수송의 관계는?**
전기장은 전하를 미는 힘(F = qE)의 방향과 크기를 알려 줍니다. 그러나
실제 이동량은 전하 농도, 이동도, 입자 연결 상태에도 좌우됩니다.

**5. 이 모델이 실제 ZnO 박막을 완전히 설명하지 못하는 이유는?**
2차원 단면 계산이고, 균일한 매질을 가정했으며, 입자·공극·입계·접촉
저항과 공간 전하를 넣지 않았습니다. 단위도 실제 길이가 아닌 격자 칸
기준(V/grid)이며, 측정값과 비교해 검증하지 않았습니다.

**참고 연구와의 비교**
KAIST 연구팀은 TiO₂ 기반 RRAM의 전도성 필라멘트를 3차원으로 관찰하고,
하부 전극의 미세 돌기 주변에 강해진 전기장이 필라멘트 형성 위치에
영향을 줄 수 있다고 설명했습니다
([KAIST 보도자료](https://www.kaist.ac.kr/news/html/news/?mode=V&mng_no=69351)).
이 프로그램은 ZnO 슬러리 박막을 가정한 개념 모델이며 물질, 크기, 소자
구조, 방법이 모두 다릅니다. 공통점은 "전극 형상이 전기장 분포를
바꾼다"는 원리뿐이고, 필라멘트 형성은 이 모델로 재현하지 않습니다.
"""
)
