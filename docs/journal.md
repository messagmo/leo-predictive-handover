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


  
