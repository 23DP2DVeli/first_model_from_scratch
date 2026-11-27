"""Datu tīrīšana: nolasa dati/coffee_ratings.csv un saglabā sakārtotu tirs.csv.
Oriģinālo failu šis skripts nemaina (tas tiek tikai nolasīts)."""
import os
import pandas as pd

MAPE = os.path.dirname(os.path.abspath(__file__))
IEVADE = os.path.join(MAPE, "dati", "coffee_ratings.csv")
IZVADE = os.path.join(MAPE, "tirs.csv")

d = pd.read_csv(IEVADE)
sakuma = len(d)
izmesti = {}  # iemesls -> izmesto rindu skaits

# 1. Atstājam tikai kolonnas, kas der prognozei; pārējās (īpašnieks, sertifikāta adrese u.c.) ir identifikatori vai teksts ar simtiem unikālu vērtību.
kolonnas = ["total_cup_points", "species", "country_of_origin", "owner", "farm_name",
            "altitude_mean_meters", "harvest_year", "grading_date", "variety",
            "processing_method", "color", "moisture", "category_one_defects",
            "category_two_defects", "quakers", "number_of_bags",
            "aroma", "flavor"]
d = d[kolonnas].copy()

# 2. Nogriežam atstarpes un pārvēršam tekstu mazajos burtos, jo šajos datos vienu un to pašu īpašnieku/valsti dažkārt raksta ar atšķirīgu burtu reģistru.
for k in ["species", "country_of_origin", "owner", "farm_name", "variety",
          "processing_method", "color"]:
    d[k] = d[k].str.strip().str.lower()

# 3. Izmetam rindu ar 0 kopējiem punktiem, jo kafijai, kas novērtēta ar 0 no ~100, tas ir ievades kļūda, nevis īsts vērtējums.
maska = d["total_cup_points"] <= 0
izmesti["total_cup_points = 0 (nederīgs vērtējums)"] = int(maska.sum())
d = d[~maska]

# 4. Izmetam rindas bez izcelsmes valsts, jo valsts ir viena no galvenajām pazīmēm un to nevar saprātīgi uzminēt.
maska = d["country_of_origin"].isna()
izmesti["nav izcelsmes valsts"] = int(maska.sum())
d = d[~maska]

# 5. Meklējam dublikātus (vienāds īpašnieks, ferma, datums, punkti, aromāts, garša u.c.), jo identiska partija treniņā un testā ļautu modelim "špikot"; šajos datos tādu izrādījās 0, bet pārbaude bija jāveic.
atslegas = ["owner", "farm_name", "country_of_origin", "altitude_mean_meters",
            "harvest_year", "grading_date", "total_cup_points", "variety",
            "processing_method", "aroma", "flavor"]
maska = d.duplicated(subset=atslegas, keep="first")
izmesti["dublikāti"] = int(maska.sum())
d = d[~maska]

# 6. Nereālus augstumus (<100 m vai >4000 m, piem. 190164 vai 1) pārvēršam par trūkstošu vērtību, jo tās ir mērvienību/ievades kļūdas (kafiju neaudzē 190 km augstumā), bet pārējā rinda ir derīga.
nereals = (d["altitude_mean_meters"] < 100) | (d["altitude_mean_meters"] > 4000)
nereali_augstumi = int(nereals.sum())
d.loc[nereals, "altitude_mean_meters"] = float("nan")

# 7. Mitrumu 0 uzskatām par trūkstošu, jo svaigi novāktai kafijai mitrums nevar būt 0 % — šeit nulle tiek lietota kā "nav izmērīts".
nulle_mitrums = int((d["moisture"] == 0).sum())
d.loc[d["moisture"] == 0, "moisture"] = float("nan")

# 8. No harvest_year ar regulāro izteiksmi izvelkam pirmo 4 ciparu gadu, jo kolonna sajauc formātus ("2014", "2013/2014", "March 2010", "4T/10").
gads = d["harvest_year"].astype("string").str.extract(r"(20\d\d)")[0]
nepareizi_gadi = int(d["harvest_year"].notna().sum() - gads.notna().sum())
d["harvest_year"] = pd.to_numeric(gads)

# 9. Izveidojam mērķa kolonnu augsta_kvalitate (1, ja kopējie punkti >= 83), jo modelim vajag jā/nē atbildi, un 83 dod aptuveni 40/60 sadalījumu.
d["augsta_kvalitate"] = (d["total_cup_points"] >= 83).astype(int)

d.to_csv(IZVADE, index=False)

print(f"Rindu sākumā:  {sakuma}")
for iemesls, skaits in izmesti.items():
    print(f"  izmestas ({iemesls}): {skaits}")
print(f"Rindu beigās:  {len(d)}  (izmestas kopā {sakuma - len(d)})")
print("Rindas netika izmestas, bet labotas:")
print(f"  nereāli augstumi -> trūkstošs: {nereali_augstumi}")
print(f"  mitrums 0 -> trūkstošs:        {nulle_mitrums}")
print(f"  nesaprotams ražas gads -> trūkstošs: {nepareizi_gadi}")
print(f"Saglabāts: {IZVADE}")
