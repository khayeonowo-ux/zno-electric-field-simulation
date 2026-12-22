
import numpy as np


def solve_electric_field(
    voltage=1.0,
    electrode_shape="평평한 전극",
    nx=100,
    ny=70,
    iterations=3000,
    tolerance=1e-5
):
    """
    2차원 단면에서 전위와 전기장을 계산하는 간단한 모델.

    - 전극 사이 영역은 균일한 물질이라고 가정
    - 전극에는 일정한 전위를 설정
    - 전극이 없는 바깥 경계는 전류가 통하지 않는다고 가정
    - 전도성 필라멘트나 실제 전자 운동은 계산하지 않음
    """

    # 격자 간격
    dx = 1.0
    dy = 1.0

    # 전위와 전극 위치를 저장할 배열
    V = np.zeros((ny, nx))
    fixed = np.zeros((ny, nx), dtype=bool)

    # 전극이 놓이는 높이 범위
    y_start = int(ny * 0.25)
    y_end = int(ny * 0.75)

    # 왼쪽 전극: 전압 인가
    fixed[y_start:y_end, 0] = True
    V[y_start:y_end, 0] = voltage

    # 오른쪽 전극: 기준 전위 0V
    fixed[y_start:y_end, nx - 1] = True
    V[y_start:y_end, nx - 1] = 0.0

    # 돌출된 전극 모형
    if electrode_shape == "돌출된 전극":
        protrusion = int(nx * 0.12)

        # 왼쪽 전극의 중앙 돌출부
        center_y = ny // 2
        half_height = max(2, int(ny * 0.07))

        fixed[
            center_y - half_height:center_y + half_height,
            :protrusion
        ] = True

        V[
            center_y - half_height:center_y + half_height,
            :protrusion
        ] = voltage

        # 오른쪽 전극의 중앙 돌출부
        fixed[
            center_y - half_height:center_y + half_height,
            nx - protrusion:nx
        ] = True

        V[
            center_y - half_height:center_y + half_height,
            nx - protrusion:nx
        ] = 0.0

    # 전위 계산: 라플라스 방정식의 반복 근사
    for _ in range(iterations):

        padded = np.pad(V, 1, mode="edge")

        new_V = (
            padded[1:-1, :-2]
            + padded[1:-1, 2:]
            + padded[:-2, 1:-1]
            + padded[2:, 1:-1]
        ) / 4.0

        # 전극에는 설정한 전위를 계속 유지
        new_V[fixed] = V[fixed]

        difference = np.max(np.abs(new_V - V))
        V = new_V

        if difference < tolerance:
            break

    # 전기장 계산: E = -grad(V)
    dV_dy, dV_dx = np.gradient(V, dy, dx)

    Ex = -dV_dx
    Ey = -dV_dy

    E_magnitude = np.sqrt(Ex**2 + Ey**2)

    # 전극 부분을 제외한 영역에서 비교
    active_field = E_magnitude[~fixed]

    max_field = float(np.max(active_field))
    average_field = float(np.mean(active_field))

    concentration_ratio = (
        max_field / average_field
        if average_field > 0
        else 0.0
    )

    return {
        "potential": V,
        "Ex": Ex,
        "Ey": Ey,
        "E_magnitude": E_magnitude,
        "max_field": max_field,
        "average_field": average_field,
        "concentration_ratio": concentration_ratio
    }
