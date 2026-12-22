import numpy as np


def solve_electric_field(
    voltage=1.0,
    electrode_shape="평평한 전극",
    nx=120,
    ny=80,
    iterations=10000,
    tolerance=1e-6,
    omega=1.75,
    electrode_offset=5
):
    """
    SOR(Successive Over-Relaxation) 방식으로 전위를 계산한다.

    가정:
    - 균일한 매질
    - 전하가 없는 영역에서 라플라스 방정식 적용
    - 바깥 경계는 절연 조건으로 근사
    """

    if nx < 20 or ny < 20:
        raise ValueError("격자 크기는 가로와 세로 모두 20 이상이어야 합니다.")

    if not 0 < omega < 2:
        raise ValueError("omega는 0보다 크고 2보다 작아야 합니다.")

    # 1. 전위 배열 초기화
    potential = np.zeros((ny, nx), dtype=float)

    # 2. 전극 위치 설정
    # electrode_offset: 바깥 경계에서 전극까지의 격자 칸 수
    # (기본값 5. 전극 간격만 바꾸는 대조 계산에 사용)
    left_x = electrode_offset
    right_x = nx - 1 - electrode_offset

    center_y = ny // 2
    electrode_height = ny // 3

    y_start = center_y - electrode_height // 2
    y_end = center_y + electrode_height // 2

    # 3. 전극 마스크 생성
    electrode_mask = np.zeros((ny, nx), dtype=bool)

    electrode_mask[y_start:y_end, left_x] = True
    electrode_mask[y_start:y_end, right_x] = True

    # 4. 돌출된 전극 형상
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

    # 5. 왼쪽과 오른쪽 전극 구분
    left_mask = np.zeros((ny, nx), dtype=bool)
    right_mask = np.zeros((ny, nx), dtype=bool)

    left_mask[:, :nx // 2] = True
    right_mask[:, nx // 2:] = True

    left_electrode = electrode_mask & left_mask
    right_electrode = electrode_mask & right_mask

    # 6. 전극 전위 지정
    potential[left_electrode] = voltage
    potential[right_electrode] = 0.0

    # 7. SOR 계산 준비
    yy, xx = np.indices((ny, nx))
    parity = (xx + yy) % 2

    free_mask = ~electrode_mask

    converged = False
    iterations_used = 0
    max_delta = float("inf")

    # 8. SOR 반복 계산
    for step in range(iterations):

        old_potential = potential.copy()

        # 홀수·짝수 격자를 나누어 순차적으로 갱신
        for color in (0, 1):

            neighbor_average = 0.25 * (
                potential[1:-1, 2:]
                + potential[1:-1, :-2]
                + potential[2:, 1:-1]
                + potential[:-2, 1:-1]
            )

            update_mask = (
                free_mask[1:-1, 1:-1]
                & (parity[1:-1, 1:-1] == color)
            )

            center = potential[1:-1, 1:-1]

            # SOR 갱신식
            center[update_mask] += omega * (
                neighbor_average[update_mask]
                - center[update_mask]
            )

        # 9. 바깥 경계의 절연 조건 근사
        potential[0, :] = potential[1, :]
        potential[-1, :] = potential[-2, :]

        potential[:, 0] = potential[:, 1]
        potential[:, -1] = potential[:, -2]

        # 전극 전위는 항상 고정
        potential[left_electrode] = voltage
        potential[right_electrode] = 0.0

        # 10. 수렴 여부 확인
        max_delta = float(
            np.max(np.abs(potential - old_potential))
        )

        iterations_used = step + 1

        if max_delta < tolerance:
            converged = True
            break

    # 11. 전기장 계산: E = -grad(V)
    Ey, Ex = np.gradient(-potential)

    E_magnitude = np.sqrt(Ex**2 + Ey**2)

    # 12. 전극을 제외한 영역의 전기장 통계
    analysis_mask = ~electrode_mask
    field_values = E_magnitude[analysis_mask]

    max_field = float(np.max(field_values))
    average_field = float(np.mean(field_values))
    percentile_95 = float(np.percentile(field_values, 95))

    if average_field > 0:
        concentration_ratio = max_field / average_field
    else:
        concentration_ratio = 0.0

    # 13. 기존 app.py와 호환되는 결과 반환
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
        "max_delta": max_delta,
        "tolerance": tolerance,
        "solver": "SOR"
    }
