# src/markov.py
from typing import List, Tuple, Dict, Optional
import numpy as np

def build_transition_matrix(states: List[str],
                            base_rates: Optional[Dict[Tuple[str, str], float]] = None,
                            resource_influence: Optional[Dict[str, float]] = None) -> np.ndarray:
    n = len(states)
    idx = {s: i for i, s in enumerate(states)}
    P = np.zeros((n, n), dtype=float)

    for i, s in enumerate(states):
        if base_rates:
            for t in states:
                key = (s, t)
                if key in base_rates:
                    P[i, idx[t]] = max(0.0, float(base_rates[key]))

        if P[i].sum() == 0.0:
            stay_prob = 0.2
            forward_prob = 0.6 if i < n-1 else 0.0
            backward_prob = 0.2 if i > 0 else 0.0
            if i == n-1:
                stay_prob = 0.7
                forward_prob = 0.0
                backward_prob = 0.3 if n > 1 else 0.3
            P[i, i] = stay_prob
            if forward_prob > 0:
                P[i, i+1] = forward_prob
            if backward_prob > 0:
                P[i, i-1] = backward_prob

    if resource_influence and 'recovery_boost' in resource_influence:
        boost = float(resource_influence['recovery_boost'])
        if 'recovery' in idx:
            r_i = idx['recovery']
            for i in range(n):
                delta = boost * (1.0 - P[i, r_i])
                P[i, r_i] += delta
                row_sum = P[i].sum()
                if row_sum > 0:
                    P[i] /= row_sum

    for i in range(n):
        row_sum = P[i].sum()
        if row_sum == 0:
            P[i, i] = 1.0
        else:
            P[i] /= row_sum

    return P

def stationary_distribution(P: np.ndarray, tol: float = 1e-12, max_iter: int = 10000) -> np.ndarray:
    n = P.shape[0]
    pi = np.ones(n) / n
    for _ in range(max_iter):
        pi_next = pi @ P
        if np.linalg.norm(pi_next - pi, ord=1) < tol:
            return pi_next
        pi = pi_next
    return pi

def absorption_analysis(P: np.ndarray, absorbing_states: List[int]):
    n = P.shape[0]
    absorbing_set = set(absorbing_states)
    all_idx = list(range(n))
    transient_idx = [i for i in all_idx if i not in absorbing_set]
    absorbing_idx = [i for i in all_idx if i in absorbing_set]

    if len(absorbing_idx) == 0:
        raise ValueError("No absorbing states provided.")

    Q = P[np.ix_(transient_idx, transient_idx)]
    R = P[np.ix_(transient_idx, absorbing_idx)]
    I = np.eye(Q.shape[0])
    N = np.linalg.inv(I - Q)
    B = N @ R
    ones = np.ones((Q.shape[0], 1))
    t_expected_vec = (N @ ones).flatten()
    return Q, R, N, B, t_expected_vec, transient_idx, absorbing_idx

def expected_hitting_time(P: np.ndarray, start: int, target_states: List[int]) -> float:
    n = P.shape[0]
    absorbing = list(set(target_states))
    P_mod = P.copy()
    for a in absorbing:
        P_mod[a, :] = 0.0
        P_mod[a, a] = 1.0

    Q, R, N, B, t_expected_vec, transient_idx, absorbing_idx = absorption_analysis(P_mod, absorbing)

    if start in absorbing:
        return 0.0
    try:
        pos = transient_idx.index(start)
    except ValueError:
        return float('inf')
    return float(t_expected_vec[pos])

def simulate_chain(P: np.ndarray, start_state: int, steps: int = 100, rng: Optional[np.random.Generator] = None) -> List[int]:
    if rng is None:
        rng = np.random.default_rng()
    n = P.shape[0]
    current = start_state
    trajectory = [current]
    for _ in range(steps):
        probs = P[current]
        current = rng.choice(n, p=probs)
        trajectory.append(int(current))
    return trajectory

def simulate_multiple_chains(Ps: List[np.ndarray],
                             starts: List[int],
                             steps: int = 50,
                             rng: Optional[np.random.Generator] = None) -> List[List[int]]:
    if rng is None:
        rng = np.random.default_rng()
    m = len(Ps)
    trajectories = [[s] for s in starts]
    currents = starts[:]
    for _ in range(steps):
        for i in range(m):
            P = Ps[i]
            cur = currents[i]
            next_state = int(rng.choice(P.shape[0], p=P[cur]))
            trajectories[i].append(next_state)
            currents[i] = next_state
    return trajectories

if __name__ == "__main__":
    STATES = ['alert', 'deployment', 'active_response', 'recovery', 'standby']
    P = build_transition_matrix(STATES, resource_influence={'recovery_boost': 0.2})
    print("Matriz P:")
    np.set_printoptions(precision=3, suppress=True)
    print(P)

    pi = stationary_distribution(P)
    print("\nDistribución estacionaria (pi):")
    for s, p in zip(STATES, pi):
        print(f"  - {s}: {p:.4f}")

    absorbing_idx = [STATES.index('recovery'), STATES.index('standby')]
    Q, R, N, B, t_expected_vec, transient_idx, absorbing_idx = absorption_analysis(P, absorbing_idx)
    print("\nEstados transitorios (indices):", transient_idx)
    print("Probabilidades de absorción (B) shape:", B.shape)
    print("Tiempos esperados hasta absorción por estado transitorio:")
    for idx, t in zip(transient_idx, t_expected_vec):
        print(f"  - {STATES[idx]}: {t:.3f} pasos (esperados)")

    start = STATES.index('alert')
    T_hit = expected_hitting_time(P, start, [STATES.index('recovery'), STATES.index('standby')])
    print(f"\nTiempo esperado hasta resolución (desde 'alert'): {T_hit:.3f} pasos")

    traj = simulate_chain(P, start_state=start, steps=20)
    print("\nTrayectoria simulada (indices):", traj)
    print("Trayectoria (estados):", [STATES[i] for i in traj])

    Ps = [P, P]
    starts = [STATES.index('alert'), STATES.index('deployment')]
    multi = simulate_multiple_chains(Ps, starts, steps=10)
    print("\nSimulación paralela de 2 cadenas (por cadena, indices):")
    for i, t in enumerate(multi):
        print(f"  - cadena {i}: {t}")
