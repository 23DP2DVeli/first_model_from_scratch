"""Modelis: nolasa tirs.csv, sadala treniņa/testa daļās un apmāca vienu scikit-learn modeli."""
import os
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance

MAPE = os.path.dirname(os.path.abspath(__file__))
d = pd.read_csv(os.path.join(MAPE, "tirs.csv"))

# Pazīmes: tikai tas, ko zina pirms degustācijas. Punktus, aromātu un garšu NEIEKĻAUJAM, jo tie ir paša mērķa sastāvdaļas (noplūde).
skaitliskas = ["altitude_mean_meters", "harvest_year", "moisture",
               "category_one_defects", "category_two_defects", "quakers", "number_of_bags"]
kategorialas = ["country_of_origin", "variety", "processing_method", "color", "species"]
X = d[skaitliskas + kategorialas]
y = d["augsta_kvalitate"]

# Dalām 80 % treniņam / 20 % testam; stratify saglabā klašu proporciju abās daļās.
X_tren, X_tests, y_tren, y_tests = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

priekspstrade = ColumnTransformer([
    ("skait", SimpleImputer(strategy="median"), skaitliskas),
    ("kat", Pipeline([("imp", SimpleImputer(strategy="constant", fill_value="nezināms")),
                      ("ohe", OneHotEncoder(handle_unknown="ignore"))]), kategorialas),
])
modelis = Pipeline([("pre", priekspstrade),
                    ("rf", RandomForestClassifier(n_estimators=300, min_samples_leaf=3,
                                                  random_state=42))])
modelis.fit(X_tren, y_tren)

prognoze = modelis.predict(X_tests)
precizitate = (prognoze == y_tests).mean()
# Bāzes līnija: vienmēr nosaucam biežāko klasi, kāda ir TRENIŅA datos.
biezakais = y_tren.mode()[0]
baze = (y_tests == biezakais).mean()

print(f"Modeļa precizitāte testā: {precizitate:.3f}   |   Bāzes līnija: {baze:.3f}")
print(f"Starpība: {precizitate - baze:+.3f}")
print("Modelis bāzes līniju", "PĀRSPĒJ." if precizitate > baze else "NEPĀRSPĒJ.")

# Svarīgākās kolonnas: jaucam katru sākotnējo kolonnu testa datos un skatāmies, cik krīt precizitāte.
rez = permutation_importance(modelis, X_tests, y_tests, n_repeats=30, random_state=42)
svarigums = pd.Series(rez.importances_mean, index=X.columns).sort_values(ascending=False)
print("\nKolonnu svarīgums (precizitātes kritums, jaucot kolonnu):")
print(svarigums.round(4).to_string())
print("\nDivas svarīgākās kolonnas:", ", ".join(svarigums.index[:2]))

# Kļūdainās rindas (lai rezultati.md varētu aprakstīt vienu konkrētu).
kluda = X_tests[prognoze != y_tests].copy()
kluda["patiesais"] = y_tests[prognoze != y_tests]
kluda["prognoze"] = prognoze[prognoze != y_tests]
kluda["punkti"] = d.loc[kluda.index, "total_cup_points"]
print(f"\nKļūdainu rindu testā: {len(kluda)} no {len(y_tests)}")
print(kluda.head(8).to_string())
