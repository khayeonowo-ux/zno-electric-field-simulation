import numpy as np


def solve_electric_field(
    voltage=1.0, electrode_shape="평평한 전극",
    nx=120, ny=80, iterations=10000, tolerance=1e-6,
):
    """균일 매질의 2차원 라플라스 방정식 개념 모델. 길이는 격자 단위."""
    if voltage <= 0:
        raise ValueError("전압은 0보다 커야 합니다.")
    if nx < 20 or ny < 20:
        raise ValueError("격자 크기는 각각 20 이상이어야 합니다.")

    V = np.zeros((ny, nx), dtype=float)
    fixed = np.zeros((ny, nx), dtype=bool)
    y0, y1 = int(ny * 0.25), int(ny * 0.75)
    fixed[y0:y1, 0] = True
    V[y0:y1, 0] = voltage
    fixed[y0:y1, nx - 1] = True
    V[y0:y1, nx - 1] = 0.0

    if electrode_shape == "돌출된 전극":
        depth = max(3, int(nx * 0.12))
        half_h = max(2, int(ny * 0.07))
        cy = ny // 2
        ys = slice(cy - half_h, cy + half_h + 1)
        fixed[ys, :depth] = True
        V[ys, :depth] = voltage
        fixed[ys, nx - depth:] = True
        V[ys, nx - depth:] = 0.0
    elif electrode_shape != "평평한 전극":
        raise ValueError("지원하지 않는 전극 구조입니다.")

    # 선형 초기 전위와 고정 전극 전위를 설정
    V[:] = np.linspace(voltage, 0.0, nx)[None, :]
    cols = np.indices(fixed.shape)[1]
    V[fixed & (cols < nx // 2)] = voltage
    V[fixed & (cols >= nx // 2)] = 0.0

    converged = False
    used_iterations = iterations
    for step in range(iterations):
        # 가장자리 값 복제로 전극이 없는 외곽의 절연 경계를 근사
        p = np.pad(V, 1, mode="edge")
        new_v = 0.25 * (
            p[1:-1, :-2] + p[1:-1, 2:]
            + p[:-2, 1:-1] + p[2:, 1:-1]
        )
        new_v[fixed] = V[fixed]
        error = float(np.max(np.abs(new_v - V)))
        V = new_v
        if error < tolerance:
            converged = True
            used_iterations = step + 1
            break

    # E = -grad(V); 격자 간격은 1로 둠
    dV_dy, dV_dx = np.gradient(V, 1.0, 1.0)
    Ex, Ey = -dV_dx, -dV_dy
    magnitude = np.hypot(Ex, Ey)
    values = magnitude[~fixed]
    max_field = float(np.max(values))
    average_field = float(np.mean(values))
    percentile_95 = float(np.percentile(values, 95))
    ratio = max_field / average_field if average_field > 0 else 0.0

    return {
        "potential": V, "Ex": Ex, "Ey": Ey,
        "E_magnitude": magnitude, "electrode_mask": fixed,
        "max_field": max_field, "average_field": average_field,
        "percentile_95": percentile_95,
        "concentration_ratio": ratio,
        "iterations_used": used_iterations, "converged": converged,
    }
