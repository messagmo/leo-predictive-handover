%%writefile src/baselines.py
"""baselines.py : stratégies de handover réactives (références de comparaison)."""
import numpy as np

# Paramètres : hystérésis du HHS (Highest SINR 2 dB, Highest Elevation 4°) ;
# RSS de type événement A3 (3 dB + persistance d'un pas) et LVT (reconnexion seulement
# si le satellite est perdu) : hypothèses de travail à justifier dans le rapport.
POLICIES = {
    "Highest SINR":      dict(metric="sinr", hysteresis=2.0, ttt_steps=1, forced_only=False),
    "Highest Elevation": dict(metric="el",   hysteresis=4.0, ttt_steps=1, forced_only=False),
    "RSS (A3)":          dict(metric="prx",  hysteresis=3.0, ttt_steps=2, forced_only=False),
    "LVT":               dict(metric="rem",  hysteresis=0.0, ttt_steps=1, forced_only=True),
}


def _best(metric_t, avail):
    """Indice du meilleur satellite parmi les disponibles (-1 s'il n'y en a aucun)."""
    if not avail.any():
        return -1
    return int(np.argmax(np.where(avail, metric_t, -np.inf)))


def run_policy(metric, visible, hysteresis=0.0, forced_only=False, ttt_steps=1):
    """Simule une stratégie réactive. Retourne le satellite serveur à chaque instant (-1 = aucun).

    - satellite perdu ou aucun serveur : reconnexion forcée au meilleur candidat ;
    - sinon (si forced_only est faux) : bascule quand le meilleur candidat dépasse le
      serveur de `hysteresis` pendant `ttt_steps` pas consécutifs.
    """
    n_t = visible.shape[1]
    serving = np.full(n_t, -1, dtype=int)
    cur, pending, count = -1, -1, 0
    for t in range(n_t):
        avail = visible[:, t]
        if not avail.any():
            cur, pending, count = -1, -1, 0
        elif cur == -1 or not avail[cur]:
            cur, pending, count = _best(metric[:, t], avail), -1, 0
        elif not forced_only:
            cand = _best(metric[:, t], avail)
            if cand != cur and metric[cand, t] > metric[cur, t] + hysteresis:
                count = count + 1 if cand == pending else 1
                pending = cand
                if count >= ttt_steps:
                    cur, pending, count = cand, -1, 0
            else:
                pending, count = -1, 0
        serving[t] = cur
    return serving


def run_all(arrays, policies=POLICIES):
    """arrays : dict avec 'visible' et les métriques 'sinr', 'el', 'prx', 'rem' (n_sat, n_temps)."""
    return {name: run_policy(arrays[p["metric"]], arrays["visible"], p["hysteresis"],
                             p["forced_only"], p["ttt_steps"])
            for name, p in policies.items()}
