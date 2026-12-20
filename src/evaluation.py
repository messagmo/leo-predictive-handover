"""evaluation.py : métriques de comparaison des stratégies de handover."""
import numpy as np


def handover_events(serving, visible):
    """Événements (t, source, cible, forcé) : changements de satellite serveur.
    Un handover est « forcé » si l'ancien satellite n'est plus visible."""
    events = []
    for t in range(1, len(serving)):
        a, b = serving[t - 1], serving[t]
        if a >= 0 and b >= 0 and a != b:
            events.append((t, a, b, not visible[a, t]))
    return events


def ping_pong(events, window_steps):
    """Nombre de retours A->B puis B->A en moins de window_steps pas."""
    n = 0
    for k in range(1, len(events)):
        t0, a0, b0, _ = events[k - 1]
        t1, a1, b1, _ = events[k]
        if a1 == b0 and b1 == a0 and (t1 - t0) <= window_steps:
            n += 1
    return n


def segment_lengths(serving):
    """Durées (en pas) des périodes consécutives avec le même satellite serveur."""
    lens, run, prev = [], 0, -2
    for s in serving:
        if s >= 0 and s == prev:
            run += 1
        else:
            if prev >= 0 and run:
                lens.append(run)
            run = 1 if s >= 0 else 0
        prev = s
    if prev >= 0 and run:
        lens.append(run)
    return lens


def evaluate(serving, sinr, visible, step_s, bw_hz=250e6, gamma_min_db=0.0,
             ho_interruption_ms=59.0, msg_per_ho=10, pp_window_s=60.0):
    """Métriques d'une stratégie sur la fenêtre simulée.

    Hypothèses (à justifier dans le rapport) :
    - disponibilité : satellite serveur et SINR >= gamma_min_db ;
    - débit : borne de Shannon B*log2(1+SINR), réduite du temps d'interruption ;
    - interruption par handover (59 ms) et messages par handover (10) : procédure
      de handover de base de l'article PreHO (hors étapes internes) ;
    - ping-pong : retour au satellite précédent en moins de pp_window_s.
    """
    n_t = len(serving)
    duree_s = (n_t - 1) * step_s
    heures = duree_s / 3600.0
    conn = serving >= 0
    idx = np.where(conn, serving, 0)
    s_db = np.where(conn, sinr[idx, np.arange(n_t)], np.nan)

    events = handover_events(serving, visible)
    n_ho = len(events)
    n_forces = sum(1 for e in events if e[3])
    n_pp = ping_pong(events, int(round(pp_window_s / step_s)))
    lens = segment_lengths(serving)

    dispo = conn & (s_db >= gamma_min_db)
    frac_interruption = min(n_ho * ho_interruption_ms / 1000.0 / duree_s, 1.0)
    rate = np.where(conn, bw_hz * np.log2(1 + 10 ** (np.nan_to_num(s_db) / 10)), 0.0)

    return {
        "handovers/h": round(n_ho / heures, 1),
        "dont forcés/h": round(n_forces / heures, 1),
        "ping-pong/h": round(n_pp / heures, 1),
        "durée moy. connexion (s)": round(float(np.mean(lens)) * step_s, 1) if lens else np.nan,
        "SINR moyen (dB)": round(float(np.nanmean(s_db)), 2) if conn.any() else np.nan,
        "disponibilité (%)": round(100 * float(dispo.mean()), 1),
        "sans serveur (% du temps)": round(100 * float((~conn).mean()), 1),
        "débit moyen (Mbit/s)": round(float(rate.mean()) / 1e6 * (1 - frac_interruption), 1),
        "interruption (s/h)": round(n_ho * ho_interruption_ms / 1000.0 / heures, 2),
        "signalisation (msg/h)": round(n_ho * msg_per_ho / heures, 0),
    }
