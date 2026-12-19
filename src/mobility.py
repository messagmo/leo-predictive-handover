"""mobility.py : trajectoires (fixe, véhicule, train) et obstructions de l'utilisateur."""
import numpy as np

R_EARTH_M = 6371000.0

# Hypothèses de modélisation (à justifier et à faire varier dans l'analyse)
SCENARIOS = {
    "fixe":     dict(speed_kmh=0,   heading_noise=0.0,  mean_block_s=0,  mean_open_s=1),
    "vehicule": dict(speed_kmh=100, heading_noise=0.3,  mean_block_s=60, mean_open_s=120),
    "train":    dict(speed_kmh=300, heading_noise=0.05, mean_block_s=20, mean_open_s=300),
}


def destination(lat_deg, lon_deg, bearing_deg, dist_m):
    """Point atteint depuis (lat, lon) en suivant un cap sur une distance (sphère)."""
    p1, l1, th = np.radians(lat_deg), np.radians(lon_deg), np.radians(bearing_deg)
    d = dist_m / R_EARTH_M
    p2 = np.arcsin(np.sin(p1) * np.cos(d) + np.cos(p1) * np.sin(d) * np.cos(th))
    l2 = l1 + np.arctan2(np.sin(th) * np.sin(d) * np.cos(p1), np.cos(d) - np.sin(p1) * np.sin(p2))
    return np.degrees(p2), (np.degrees(l2) + 180) % 360 - 180


def blockage_series(n, step_s, mean_block_s, mean_open_s, seed=0):
    """Série booléenne (True = zone d'obstruction), durées exponentielles alternées."""
    out = np.zeros(n, dtype=bool)
    if mean_block_s <= 0:
        return out
    rng, state, t = np.random.default_rng(seed), False, 0
    while t < n:
        dur = max(1, int(rng.exponential(mean_block_s if state else mean_open_s) / step_s))
        out[t:t + dur] = state
        t += dur
        state = not state
    return out


def make_scenario(name, lat0, lon0, duration_s, step_s, heading0_deg=90.0, alt_m=0.0, seed=0):
    """Trajectoire et obstructions d'un scénario ; mêmes n_temps que orbit.time_grid."""
    p = SCENARIOS[name]
    n = len(np.arange(0, duration_s + 1e-9, step_s))
    rng = np.random.default_rng(seed)
    heading = heading0_deg + np.concatenate([[0.0], np.cumsum(rng.normal(0, p["heading_noise"] * np.sqrt(step_s), n - 1))])
    step_m = p["speed_kmh"] / 3.6 * step_s
    lat, lon = np.empty(n), np.empty(n)
    lat[0], lon[0] = lat0, lon0
    for i in range(1, n):
        lat[i], lon[i] = destination(lat[i - 1], lon[i - 1], heading[i - 1], step_m)
    return {"name": name, "lat": lat, "lon": lon, "alt_m": np.full(n, float(alt_m)),
            "blocked": blockage_series(n, step_s, p["mean_block_s"], p["mean_open_s"], seed + 1),
            "speed_kmh": p["speed_kmh"]}


def apply_blockage(visible, el_deg, blocked, el_block_deg=40.0):
    """Pendant une obstruction, les satellites sous el_block_deg sont masqués."""
    return visible & ~(blocked[None, :] & (el_deg < el_block_deg))
