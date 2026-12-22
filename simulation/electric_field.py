import numpy as np


def solve_electric_field(
    voltage=1.0,
    electrode_shape="평평한 전극",
    nx=120,
    ny=80,
    iterations=10000,
    tolerance=1e-6
):
    # 전위 배열 초기화
    potential = np.zeros((ny, nx), dtype=float)

    # 전극 위치
    left_x = 5
    right_x = nx - 6

    center_y = ny // 2
    electrode_height = ny // 3

    y_start = center_y - electrode_height // 2
    y_end = center_y + electrode_height // 2

    # 전극 마스크
    electrode_mask = np.zeros((ny, nx), dtype=bool)

    electrode_mask[y_start:y_end, left_x] = True
    electrode_mask[y_start:y_end, right_x] = True

    # 돌출된 전극 형상
    if electrode_shape in ["돌출된 전극", "돌출 전극"]:
        protrusion_height = 12

        electrode_mask[
            center_y - protrusion_height:center_y + protrusion_height,
            left_x:left_x + 8
        ] = True

        electrode_mask[
            center_y - protrusion_height:center_y + protrusion_height,
            right_x - 7:right_x + 1
        ] = True

    # 왼쪽과 오른쪽 전극 구분
    left_mask = np.zeros((ny, nx), dtype=bool)
    right_mask = np.zeros((ny, nx), dtype=bool)

    left_mask[:, :nx // 2] = True
    right_mask[:, nx // 2:] = True

    left_electrode = electrode_mask & left_mask
    right_electrode = electrode_mask & right_mask

    # 전극 전위 지정
    potential[left_electrode] = voltage
    potential[right_electrode] = 0.0

    # 전위 계산
    converged = False
    iterations_used = 0

    for step in range(iterations):
        old_potential = potential.copy()

        potential[1:-1, 1:-1] = 0.25 * (
            old_potential[1:-1, 2:]
            + old_potential[1:-1, :-2]
            + old_potential[2:, 1:-1]
            + old_potential[:-2, 1:-1]
        )

        # 바깥 경계의 절연 조건 근사
        potential[0, :] = potential[1, :]
        potential[-1, :] = potential[-2, :]
        potential[:, 0] = potential[:, 1]
        potential[:, -1] = potential[:, -2]

        # 전극 전위 유지
        potential[left_electrode] = voltage
        potential[right_electrode] = 0.0

        difference = np.max(
            np.abs(potential - old_potential)
        )

        iterations_used = step + 1

        if difference < tolerance:
            converged = True
            break

    # 전기장 계산: E = -grad(V)
    Ey, Ex = np.gradient(-potential)

    E_magnitude = np.sqrt(Ex**2 + Ey**2)

    # 전극 영역을 제외한 전기장 통계
    analysis_mask = ~electrode_mask
    field_values = E_magnitude[analysis_mask]

    max_field = float(np.max(field_values))
    average_field = float(np.mean(field_values))
    percentile_95 = float(np.percentile(field_values, 95))

    if average_field > 0:
        concentration_ratio = max_field / average_field
    else:
        concentration_ratio = 0.0

    return {
        "potential": potential,
        "V": potential,
        "Ex": Ex,
        "Ey": Ey,
        "E_magnitude": E_magnitude,
        "max_field": max_field,
        "average_field": average_field,
        "percentile_95": percentile_95,
        "concentration_ratio": concentration_ratio,
        "iterations_used": iterations_used,
        "iterations": iterations_used,
        "converged": converged,
    }
