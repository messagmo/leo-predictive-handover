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
