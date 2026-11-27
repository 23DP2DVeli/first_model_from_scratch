# Pirmais modelis no nulles — kafijas kvalitātes prognoze

Projekts nolasa neapstrādātu kafijas degustācijas datu kopu (1339 partijas), iztīra to un apmāca vienu
scikit-learn modeli (RandomForest), kas pēc partijas izcelsmes un apstrādes pazīmēm prognozē, vai
kafijas kopējais vērtējums ir **vismaz 83 punkti** (`augsta_kvalitate`). Modelis tiek salīdzināts ar
bāzes līniju (vienmēr nosaukt biežāko klasi).

## Palaišana
```bash
pip install -r requirements.txt
python 01_tirisana.py    # dati/coffee_ratings.csv -> tirs.csv (+ izvada, cik rindu izmests un kāpēc)
python 02_modelis.py     # tirs.csv -> precizitāte, bāzes līnija, svarīgākās kolonnas
```
Vajadzīgs Python 3.9+ un bibliotēkas: `pandas`, `scikit-learn`.

## Faili
- `dati/` — oriģinālā datu kopa un `AVOTS.txt` (avots, datums, licence)
- `01_tirisana.py` — datu tīrīšana
- `02_modelis.py` — modelis
- `tirs.csv` — sakārtotie dati
- `rezultati.md` — rezultātu interpretācija un pašvērtējums
