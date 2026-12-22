"""predictor.py : handover prédictif par planification (programmation dynamique) sur un horizon glissant."""
import numpy as np

PENALITE_DB = 1000.0   # utilité d'un satellite non visible dans le plan (jamais choisi s'il en existe un visible)


def plan_first_action(u, cur, lam):
    """Premier satellite du meilleur plan sur l'horizon.

    u   : utilité prédite (n_sat, H+1), en dB par pas (PENALITE_DB négatif si non visible)
    cur : satellite serveur actuel (-1 s'il n'y en a pas)
    lam : coût d'un handover, en dB·pas (un handover est jugé utile s'il fait gagner plus de lam dB·pas)

    On maximise la somme des utilités moins lam par handover (programmation dynamique à rebours).
    """
    n_sat, n_k = u.shape
    W = u[:, -1].copy()                                   # valeur restante depuis le dernier pas
    for k in range(n_k - 2, -1, -1):
        W = u[:, k] + np.maximum(W, W.max() - lam)        # rester, ou changer pour le meilleur
    if cur >= 0:
        W = W - lam * (np.arange(n_sat) != cur)           # changer dès maintenant coûte lam
    return int(np.argmax(W))


def run_predictive(sinr_pred, vis_pred, sinr_true, vis_true, horizon_steps=6, lam=10.0):
    """Handover prédictif à horizon glissant.

    *_pred : géométrie et canal prédits (ciel clair) ; *_true : réalité (avec obstructions).
    À chaque pas, on planifie sur `horizon_steps` pas à venir, on exécute le premier choix,
    et si ce satellite est en réalité indisponible (obstruction imprévue), on se rabat sur
    le meilleur SINR réel (repli réactif).
    """
    n_t = vis_true.shape[1]
    util = np.where(vis_pred, sinr_pred, -PENALITE_DB)
    serving = np.full(n_t, -1, dtype=int)
    cur = -1
    for t in range(n_t):
        t1 = min(t + horizon_steps, n_t - 1)
        j = plan_first_action(util[:, t:t1 + 1], cur, lam)
        avail = vis_true[:, t]
        if avail[j]:
            cur = j
        elif avail.any():
            cur = int(np.argmax(np.where(avail, sinr_true[:, t], -np.inf)))
        else:
            cur = -1
        serving[t] = cur
    return serving
