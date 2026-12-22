# Journal du projet

## Étape 1 : environnement
- Colab, dépôt GitHub, bibliothèques installées (sgp4, skyfield, gymnasium).
- 10 611 satellites Starlink téléchargés depuis CelesTrak.

## Étape 2 : orbit.py
- Filtre du HHS (14,9 à 15,2 tours/jour, |B*| ≤ 1e-4) : 57 satellites gardés sur 10 611, trop peu.
- Plage élargie à 14,9 à 16,0 tours/jour : 10 576 satellites gardés.
- Visibilité à 5° d'élévation depuis Riyad : 226,4 satellites visibles en moyenne (min 209, max 248).
- Validation croisée avec Skyfield : écart d'élévation de 0,0006° sur un satellite visible.
  
## Étape 3 : canal satellite
- Modèle choisi : SINR avec pluie selon Laws et Parsons.
- Hypothèses : bande Ku à 10,75 GHz, bande passante de 250 MHz, NF de 0,8 dB.
- EIRP + Gt calé à 91,3 dBm pour obtenir 14,3 dB pour le meilleur satellite.
- Gaz à 0,1 dB au zénith, pluie par Laws et Parsons sans réduction de trajet, interférence nulle.
- Limite : modèle simplifié, pas de réduction de trajet pour la pluie et interférences négligées.

## Étape 4 : mobilité
- Scénarios : fixe, véhicule (100 km/h), train (300 km/h), point de départ Riyad (24.7136, 46.6753), 1 h, pas de 10 s.
- Hypothèses de modélisation : durées moyennes d'obstruction (60 s pour le véhicule, 20 s pour le train), obstruction des satellites sous 40°, angle d'élévation minimal de 25°.
- Résultats : 
    - fixe : 0.0% obstruction, 39.1 satellites visibles en moyenne, 0.0% sans satellite, 91 changements de meilleur SINR / h
    - véhicule : 16.3% obstruction, 34.9 satellites visibles en moyenne, 0.0% sans satellite, 95 changements de meilleur SINR / h
    - train : 3.0% obstruction, 37.7 satellites visibles en moyenne, 0.0% sans satellite, 89 changements de meilleur SINR / h
- Remarque : à 300 km/h, l'utilisateur parcourt 0,08 km/s contre 7,5 km/s pour un satellite : la mobilité change surtout l'environnement (obstructions), pas la géométrie.
- Analyse : le véhicule subit le plus d'obstructions malgré sa vitesse plus faible, à cause de durées d'obstruction longues. Le train a moins d'obstructions totales car elles sont courtes. Aucun scénario ne coupe totalement le lien, mais la mobilité augmente la fréquence de handover ~90-95/h.

## Étape 5 : stratégies de référence (baselines)
- Module `src/baselines.py` : quatre stratégies réactives comparées sur les trois scénarios (1 h, pas de 10 s, angle d'élévation minimal de 25°).
- Paramètres : Highest SINR (hystérésis 2 dB) et Highest Elevation (4°) repris du HHS ; RSS (A3) (3 dB, persistance de 2 pas) et LVT (changement seulement si le satellite est perdu) sont des hypothèses de travail.
- Sans interférence, le SINR et la puissance reçue ne diffèrent que d'une constante : la différence entre Highest SINR et RSS (A3) vient seulement de l'hystérésis et de la persistance.

| Stratégie         | Fixe           | Véhicule       | Train          |
|------             |------          |------          |------          |
| Highest SINR      | 54 (13,84 dB)  | 56 (13,83 dB)  | 56 (13,82 dB)  |
| Highest Elevation | 110 (13,70 dB) | 112 (13,67 dB) | 114 (13,64 dB) |
| RSS (A3)          | 43 (13,03 dB)  | 44 (13,25 dB)  | 41 (13,03 dB)  |
| LVT               | 15 (10,89 dB)  | 17 (11,05 dB)  | 15 (10,81 dB)  |

Chaque case donne les handovers par heure, puis le SINR moyen entre parenthèses.

- Classement par fréquence de handover, identique dans les trois scénarios : LVT < RSS (A3) < Highest SINR < Highest Elevation.
- Compromis (terminal fixe) : LVT réduit les handovers de 72 % par rapport à Highest SINR (15 contre 54) au prix de 3 dB de SINR moyen ; RSS (A3) les réduit de 20 % pour 0,8 dB.
- Highest Elevation fait deux fois plus de handovers que Highest SINR pour un SINR moyen plus faible.
- La mobilité de l'utilisateur change peu les résultats (écart d'au plus 4 handovers/h pour une même stratégie), comme à l'étape 4. Aucune coupure : 0 % du temps sans serveur.
- Remarque : dans l'article HHS (5°, 2 h), Highest SINR bascule plus que Highest Elevation (environ 195 contre 155 par heure) ; ici c'est l'inverse. Notre SINR n'a ni ombrage ni interférence, donc Highest SINR bascule moins. À tester avec du bruit de canal.


## Étape 6 : métriques complètes
- Module `src/evaluation.py` : handovers/h (dont forcés), ping-pong/h, durée moyenne de connexion, SINR moyen, disponibilité, temps sans serveur, débit moyen, interruption et signalisation.
- Hypothèses : handover forcé = l'ancien satellite n'est plus visible ; ping-pong = retour au satellite précédent en moins de 60 s ; disponibilité = SINR ≥ 0 dB ; débit = borne de Shannon sur 250 MHz, réduite du temps d'interruption ; 59 ms d'interruption et 10 messages par handover (procédure de base de l'article PreHO).
- terminal fixe :

| Stratégie | Handovers/h | Dont forcés/h | Durée moy. connexion (s) | SINR moyen (dB) | Débit (Mbit/s) | Interruption (s/h) | Signalisation (msg/h) |
|---|---|---|---|---|---|---|---|
| Highest SINR | 51 | 0 | 69,4 | 13,91 | 1168,9 | 3,01 | 510 |
| Highest Elevation | 115 | 0 | 31,1 | 13,55 | 1138,8 | 6,79 | 1150 |
| RSS (A3) | 43 | 10 | 82,0 | 13,15 | 1109,8 | 2,54 | 430 |
| LVT | 15 | 15 | 225,6 | 10,53 | 907,6 | 0,89 | 150 |

- Les scénarios véhicule et train donnent des résultats voisins ; en véhicule, RSS (A3) a plus de handovers forcés (19 contre 10 en fixe), à cause des obstructions.
- Ping-pong nul, disponibilité de 100 % et 0 % de temps sans serveur dans tous les cas : à 25° d'élévation et avec un seuil de 0 dB, ces métriques ne départagent pas les stratégies. Elles le feront avec de la pluie, des interférences ou un angle plus bas.
- Compromis : LVT réduit les handovers de 71 % par rapport à Highest SINR (15 contre 51) mais perd 3,4 dB de SINR et 22 % de débit ; RSS (A3) les réduit de 16 % pour 0,8 dB. Highest Elevation fait 2,3 fois plus de handovers que Highest SINR pour un SINR plus faible. Aucune stratégie ne combine peu de handovers et un SINR élevé.
- Cible du prédicteur (hypothèse H2) : au moins 30 % de handovers en moins par rapport à Highest SINR avec au plus 1 dB de perte, soit au plus 36 handovers/h pour au moins 12,9 dB (terminal fixe).
- Remarque : les nombres de handovers varient de quelques unités d'une exécution à l'autre (la géométrie des satellites dépend de l'heure de départ) ; il faudra moyenner sur plusieurs heures de départ.
  

## Étape 7 : prédicteur (planification par programmation dynamique)
- Module `src/predictor.py` : à chaque pas de 10 s, le prédicteur planifie sur un horizon glissant le satellite à servir en maximisant la somme des SINR moins λ par handover (programmation dynamique à rebours), exécute le premier choix et se rabat sur le meilleur SINR réel si ce satellite est masqué par une obstruction imprévue.
- Paramètres : horizon (0 à 360 s) et λ (coût d'un handover, en dB·pas).
- Hypothèses : géométrie des satellites supposée parfaitement connue (TLE exacts, trajectoire de l'utilisateur connue) ; les obstructions ne sont pas prévisibles ; λ et l'horizon sont choisis sur le terminal fixe.
- Contrôle : horizon 0 s et λ = 2 redonnent exactement Highest SINR (55 handovers/h, 13,92 dB).
- Terminal fixe, grille horizon × λ : 6 configurations sur 30 atteignent H2 (au moins 30 % de handovers en moins, au plus 1 dB de perte), toutes avec un horizon de 120 s ou 360 s. Aucune configuration à 10, 30 ou 60 s ne l'atteint (meilleur résultat à 60 s : 42 handovers/h, soit −24 %, sans perte de SINR).
- Exécution du 22 décembre 2026, handovers par heure (SINR moyen en dB) :

| Stratégie | Fixe | Véhicule | Train |
|---|---|---|---|
| Highest SINR | 55 (13,92) | 58 (13,95) | 54 (13,96) |
| Highest Elevation | 114 (13,46) | 112 (13,49) | 121 (13,50) |
| RSS (A3) | 44 (13,21) | 43 (13,38) | 41 (13,28) |
| LVT | 15 (10,47) | 17 (10,67) | 15 (10,69) |
| Prédictif 60 s (λ=40) | 42 (13,92) | 41 (13,98) | 40 (13,91) |
| Prédictif 120 s (λ=20) | 32 (13,76) | 36 (13,75) | 31 (13,72) |
| Prédictif 360 s (λ=40) | 25 (13,26) | 29 (13,21) | 23 (13,13) |

- Gain de handovers par rapport à Highest SINR : 120 s : −42 % (fixe), −38 % (véhicule), −43 % (train), pour une perte de SINR d'au plus 0,24 dB ; 360 s : −50 à −57 % pour une perte de 0,66 à 0,83 dB ; 60 s : −24 à −29 %, sans perte de SINR.
- H2 est donc atteinte dans les trois scénarios avec un horizon de 120 s, mais pas avec les 10 à 60 s prévus au départ : il faut anticiper d'au moins 2 minutes.
- Le prédicteur à 120 s fait moins de handovers que RSS (A3) avec un meilleur SINR (13,76 contre 13,21 dB en fixe). LVT fait moins de handovers mais perd plus de 3 dB.
- Signalisation à 120 s : 310 à 360 messages/h contre 540 à 580 pour Highest SINR.
- Les obstructions imprévues augmentent les handovers forcés du prédicteur à 120 s (9 par heure en véhicule, 4 en train, contre 2 en fixe) et réduisent un peu le gain.
- Remarque : les « forcés » du terminal fixe sont des changements planifiés au moment exact où le satellite se couche ; ils sont comptés comme forcés par définition.
- Limites : prédiction idéale, une seule heure de départ, paramètres choisis sur le terminal fixe. À traiter à l'étape 9 (plusieurs heures de départ, erreurs de prédiction).
