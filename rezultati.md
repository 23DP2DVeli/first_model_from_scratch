# Rezultāti

## 1. Kas ir šie dati un no kurienes tie nāk?
Datu kopa *Coffee Ratings* satur 1339 kafijas partiju profesionālus degustācijas vērtējumus (Coffee Quality Institute). Katra rinda ir viena partija: valsts, ferma, augstums, šķirne, apstrādes metode, mitrums, defektu skaits, kā arī degustatoru punkti (aromāts, garša u.c.) un kopējie punkti (`total_cup_points`). Avots: TidyTuesday repozitorijs (2020-07-07), lejupielādēts 2026-11-27 (sk. `dati/AVOTS.txt`).

## 2. Kas ar datiem bija nepareizi un ko es izdarīju?
Sākumā bija **1339** rindas, beigās **1337**; izmestas tikai **2** rindas:
- 1 rinda ar `total_cup_points = 0` (kafijai nevar būt 0 punktu — ievades kļūda);
- 1 rinda bez izcelsmes valsts (valsti nevar uzminēt);
- dublikāti: **0** (pārbaudīju, bet identisku rindu nebija).

Daudz svarīgākas bija problēmas, kur rindas **nemetu ārā, bet laboju**, lai nezaudētu datus:
- **25** nereāli augstumi (piem. 190164 m vai 1 m — mērvienību kļūdas) pārvērsti par trūkstošu vērtību;
- **264** rindās mitrums bija 0 %, kas fiziski nav iespējams — tā ir slēpta "nav izmērīts" vērtība, tāpēc pārvērsta par trūkstošu;
- `harvest_year` bija sajaukti formāti ("2014", "2013/2014", "March 2010", "4T/10"): izvilku 4 ciparu gadu, **16** vērtības nebija nolasāmas;
- teksta kolonnām (valsts, šķirne u.c.) nogriezu atstarpes un izlīdzināju burtu reģistru;
- trūkstošās vērtības (piem. šķirne, augstums) modelī aizpildu: skaitļus ar mediānu, kategorijas ar "nezināms".

## 3. Ko modelis prognozē un cik labi?
Modelis (RandomForest) prognozē, vai partijas kopējie punkti ir ≥ 83 (`augsta_kvalitate` = 1). Pazīmēs **neiekļāvu** punktus, aromātu un garšu, jo tie ir paša mērķa sastāvdaļas (tā būtu datu noplūde).

| | Precizitāte testā (268 rindas) |
|---|---|
| Modelis | **0.724** |
| Bāzes līnija (vienmēr "nav augsta kvalitāte") | **0.597** |
| Starpība | **+0.127** |

Modelis bāzes līniju pārspēj. Starpība (~13 procentpunkti) ir vērā ņemama, bet ne milzīga: testā ir tikai 268 rindas, tāpēc viens skaitlis svārstās par vairākiem procentpunktiem. Pārbaudei veicu 5 daļu krusteniskajā validācijā — vidēji ~0.685, tātad pārsvars pār bāzes līniju (~0.60) saglabājas, bet pie 0.72 daļa ir veiksme ar konkrēto sadalījumu.

## 4. Kuras divas kolonnas bija svarīgākās un vai tas ir loģiski?
Pēc permutāciju svarīguma: **`country_of_origin`** (0.077) un **`variety`** (0.027). Valsts krietni apsteidz visu pārējo.
Tas ir loģiski: valsts nosaka klimatu, augsni, augstumu un vietējo apstrādes praksi, un datos redzamas lielas atšķirības — Kolumbijā 65 % partiju ir ≥ 83 punkti, Meksikā tikai 18 %. Šķirne arī ir saprotama: dažādām šķirnēm ir atšķirīgs garšas profils, un tās audzē dažādos reģionos (tāpēc tā daļēji pārklājas ar valsti). Piesardzība: valsts var kalpot arī kā aizstājējs tam, kā konkrētā organizācija vai laikmets vērtēja kafiju, nevis tikai īstai kvalitātei.

## 5. Konkrēta kļūdaina rinda
Rinda `tirs.csv` ar indeksu 624 (Gvatemala, ferma *finca medina*, šķirne caturra, washed/wet, 1500 m, raža 2012): patiesie punkti **82.67** → klase 0, bet modelis prognozēja 1.
Mana versija, kāpēc: pēc pazīmēm šī partija izskatās kā tipiska Gvatemalas mazgātā kafija, un tādu partiju apmēram puse pārsniedz 83 punktus (Gvatemala + caturra + washed: 54 %, 26 rindas), tāpēc modelis būtībā metās monētu. Turklāt 82.67 ir tikai 0.33 punktus zem sliekšņa — mērķis ir mākslīgi sagriezts nepārtraukts skaitlis, un partija, kas "pietrūka" par ceturtdaļpunktu, no kafijas viedokļa nav atšķirīga no tās, kas "sasniedza".

## 6. Ko ar šo modeli NEDRĪKST darīt?
To nedrīkst izmantot, lai **nopirktu vai noraidītu kafijas partiju (vai noteiktu cenu) tikai pēc modeļa atbildes**, piemēram, atsakot fermerim tāpēc, ka ferma ir "Meksikā". Iemesls: modelis kļūdās ~28 % gadījumu, un tas lielā mērā vērtē valsti, nevis konkrēto partiju; labs Meksikas kafijas ražotājs tiktu netaisnīgi sodīts. Turklāt dati ir tikai 1337 partijas no viena laikmeta (galvenokārt 2010–2018).

## Pašvērtējums
Izdevās izveidot pilnu ķēdi no neapstrādātiem datiem līdz modelim, atklāt slēptās problēmas (mitrums 0 %, nereāli augstumi) un nepieļaut noplūdi, neiekļaujot punktus un degustācijas vērtējumus pazīmēs. Neizdevās panākt lielu precizitāti (0.72 pret 0.60) — pazīmes par izcelsmi vienkārši nepasaka visu par kvalitāti, un slieksnis 83 ir patvaļīgs. Nākamreiz izmēģinātu vairākus slieksņus un otru modeli salīdzināšanai, kā arī pārbaudītu, vai rezultāts nemainās ar citu `random_state`.
