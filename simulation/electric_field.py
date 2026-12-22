import numpy as np


def solve_electric_field(
    voltage=1.0,
    electrode_shape="평평한 전극",
    nx=120,
    ny=80,
    iterations=10000,
    tolerance=1e-6
):
    """
    2차원 라플라스 방정식을 이용한 전기장 근사 계산.
    실제 ZnO 입자 내부의 전류나 전하 이동을 직접 계산하지는 않음.
    """

    V = np.zeros((ny, nx), dtype=float)

    # 전극 위치 및 전위 설정
    left_x = 5
    right_x = nx - 6

    left_y_start = ny // 3
    left_y_end = 2 * ny // 3

    right_y_start = ny // 3
    right_y_end = 2 * ny // 3

    # 전극 마스크
    electrode_mask = np.zeros((ny, nx), dtype=bool)

    electrode_mask[
        left_y_start:left_y_end,
        left_x
    ] = True

    electrode_mask[
        right_y_start:right_y_end,
        right_x
    ] = True

    # 돌출 전극 형상
    if electrode_shape == "돌출 전극":
        protrusion_height = 12
        center_y = ny // 2

        electrode_mask[
            center_y - protrusion_height:center_y + protrusion_height,
            left_x:left_x + 8
        ] = True

        electrode_mask[
            center_y - protrusion_height:center_y + protrusion_height,
            right_x - 7:right_x + 1
        ] = True

    # 왼쪽 전극은 voltage, 오른쪽 전극은 0V
    fixed_mask = electrode_mask.copy()

    left_mask = np.zeros((ny, nx), dtype=bool)
    right_mask = np.zeros((ny, nx), dtype=bool)

    left_mask[:, :nx // 2] = True
    right_mask[:, nx // 2:] = True

    left_electrode = electrode_mask & left_mask
    right_electrode = electrode_mask & right_mask

    V[left_electrode] = voltage
    V[right_electrode] = 0.0

    # 반복 계산: 라플라스 방정식
    converged = False
    used_iterations = 0

    for step in range(iterations):
        old_V = V.copy()

        V[1:-1, 1:-1] = 0.25 * (
            old_V[1:-1, 2:]
            + old_V[1:-1, :-2]
            + old_V[2:, 1:-1]
            + old_V[:-2, 1:-1]
        )

        # 전극 전위 유지
        V[left_electrode] = voltage
        V[right_electrode] = 0.0

        # 가장자리에서 법선 방향 전위 변화가 작다고 가정
        V[0, :] = V[1, :]
        V[-1, :] = V[-2, :]
        V[:, 0] = V[:, 1]
        V[:, -1] = V[:, -2]

        # 전극 전위 재적용
        V[left_electrode] = voltage
        V[right_electrode] = 0.0

        difference = np.max(np.abs(V - old_V))
        used_iterations = step + 1

        if difference < tolerance:
            converged = True
            break

    # 전기장 계산: E = -grad(V)
    Ey, Ex = np.gradient(-V)
    E_magnitude = np.sqrt(Ex**2 + Ey**2)

    # 전극 내부는 분석에서 제외
    analysis_mask = ~electrode_mask
    field_values = E_magnitude[analysis_mask]

    max_field = float(np.max(field_values))
    average_field = float(np.mean(field_values))
    percentile_95 = float(np.percentile(field_values, 95))

    concentration_ratio = (
        max_field / average_field
        if average_field > 0
        else 0.0
    )

    return {
        "V": V,
        "Ex": Ex,
        "Ey": Ey,
        "E_magnitude": E_magnitude,
        "max_field": max_field,
        "average_field": average_field,
        "percentile_95": percentile_95,
        "concentration_ratio": concentration_ratio,
        "iterations": used_iterations,
        "converged": converged,
    }
