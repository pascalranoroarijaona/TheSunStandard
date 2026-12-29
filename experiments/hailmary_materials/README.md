# Projet Hail Mary — Banc d'Essai Matériaux IA GNoME (`experiments/hailmary_materials`)

Criblage reproductible à haut débit du catalogue public **Google DeepMind GNoME** (**554 054 structures cristallines DFT-PBE** croisées avec **105 963 confirmations méta-GGA `r²SCAN`**) pour les 5 sous-systèmes critiques de la Soucoupe Cristalline (Échelon L5) et au Thorium (Échelon L6) de l'article [`pages/HailMary.html`](../../pages/HailMary.html).

## 1. Résumé de la Campagne (`2026-12-29`)

* **Catalogue initial scanné :** `554 054` cristaux (`stable_materials_summary.csv`, `144,4 Mo`)
* **Nettoyage numérique :** `14 565` valeurs sentinelles `inf` dans `Bandgap` converties en `NaN`
* **Confirmation croisée méta-GGA `r²SCAN` :** `105 963` cristaux vérifiant $E_{\text{decomp}}^{\text{r}^2\text{SCAN}} \le +5\text{ meV/atome}$
* **Pool sûr & non-toxique ($\ge 2$ éléments, sans radioactifs/halogènes/métaux lourds toxiques) :** `369 291` cristaux
* **Candidats qualifiés sur les 5 zones de la soucoupe :** `846` cristaux (`Top 12` retenus par zone = `60` cristaux dans `hailmary_gnome_shortlist.csv`, dont **46/60 doublement confirmés PBE + `r²SCAN`**)

| Zone Soucoupe | Rôle Physique | Pool Qualifié | Confirmés `r²SCAN` (Top 12) | Candidats Phares GNoME |
| :--- | :--- | :---: | :---: | :--- |
| `Z4_RAD_HARD_COMPUTE` | Semi-conducteurs & substrats grand gap (immersion haute $T^\circ$) | 16 | 9 / 12 | `Mg3ScP6N13`, `Mg3GaP6N13`, `B13CN`, `Y2(CO3)3` |
| `Z8_UHTC_MHD_RIM` | Céramiques ultra-réfractaires conductrices (aérocapture MHD) | 602 | 12 / 12 | `Hf10BN8`, `Hf4Ta5WN12`, `Hf2Ta2NbN6`, `Hf6CN4` |
| `Z6_OPTICAL_5D_SAPPHIRE` | Cristaux biréfringents anisotropes (mémoire 5D & hublots) | 13 | 7 / 12 | `Sc3AlO6`, `HfPO4F`, `LiLuSiO4`, `Li12TaNb3O16` |
| `Z6_PIEZO_LAMB_SKIN` | Peau piézoélectrique sans centre d'inversion (ondes de Lamb) | 25 | 6 / 12 | `Y4Hf2ZrO12`, `Li12TaNb3O16`, `La6AlGa5O18` |
| `Z2_MSR_SHADOW_SHIELD` | Bouclier d'ombre neutron/gamma ($\text{B/Li} + \text{Ta/W/Hf}$) | 190 | 12 / 12 | `Li3Ta7B20`, `LiTa9B20`, `LiHf(Ta2B5)4`, `Y4B16Mo3W` |

## 2. Reproduire les Résultats Chez Soi (`pip install`)

```bash
git clone https://github.com/pascalranoroarijaona/TheSunStandard.git
cd TheSunStandard/experiments/hailmary_materials

# 1. Environnement virtuel Python 3.10+
python3 -m venv .venv_gnome
source .venv_gnome/bin/activate   # Sous Windows : .\.venv_gnome\Scripts\Activate.ps1
pip install -r requirements.txt    # numpy>=1.24, pandas>=2.0

# 2. Exécuter le criblage (télécharge ~165 Mo depuis le bucket Google Cloud DeepMind au 1er lancement)
python3 hailmary_gnome_screener.py --top-k 12 --cache-dir ./gnome_cache --out-dir ./hailmary_gnome_out
```

## 3. Empreintes Cryptographiques `SHA-256` des Données Sources

* `stable_materials_summary.csv` : `c37bffb9dd6c51d38d259a2d340ecf796194729f656d474828512390db1ff0c9`
* `stable_materials_r2scan.csv`  : `6a811395b065f43ae7911597405eec0ecfa88251e918f4c0ba8e4e99a75656fd`

## 4. Référence

* Merchant, A., Batzner, S., Schoenholz, S. S., Aykol, M., Cheon, G., & Cubuk, E. D. (2023). *Scaling deep learning for materials discovery*. Nature, 624(7990), 80–85. https://doi.org/10.1038/s41586-023-06735-9
