# Când e gata brățara: ce facem, în ordine

> Scris pentru Bogdan și Marius, noaptea de 5 spre 6 dec 2026. Partea de ML (Cristiana) e pe branch-ul `ml`, în folderul `ml/`.
> **Ora limită: brățara trebuie să meargă cel târziu pe la 7:00.** De la primul semnal bun până la submit (11:00) sunt aproximativ 3 ore de lucru.

## 0. Treziți-o pe Cristiana

Imediat ce ceasul trimite semnal de pe braț, pe cablu USB. Nu așteptați să meargă toate cele 3 discuri: un singur disc ajunge pentru prima probă.

## 1. Ce trebuie să fie adevărat înainte de înregistrări

| Condiție | Cum verifici |
|---|---|
| Ceasul (Core2) are firmware-ul `packages/firmware/band` și e legat pe **USB** la laptopul de înregistrare | apare un port COM |
| Ceasul trimite linii `S,seq,t_us,p1,…` (formatul din `docs/DATA_FORMAT.md`, secțiunea 1) | `# STAT` arată `rate=1000`, `drops=0` |
| Sursa e cea corectă: `hub` dacă merge Arduino → Core2 (`hub_fps=100`), altfel `local` | butonul C de pe ecran |
| **Niciun alt program nu ține portul deschis** (aplicația Windows, `capture.py`, `live_plot.py`, Serial Monitor) | un singur program poate citi portul |
| Laptopul e **pe baterie**, fără încărcător, cât timp senzorii ating pielea | siguranță |
| Brățara e pe mâna cu care se folosește mouse-ul | |

Înregistrările se fac pe cablu, nu pe Bluetooth: prin Bluetooth semnalul brut nu ajunge la laptop.

## 2. Pregătirea laptopului de înregistrare (o singură dată, 5 minute)

```
git fetch origin
git checkout ml
python -m venv ml\.venv
ml\.venv\Scripts\Activate.ps1
pip install -r ml\requirements.txt
```

## 3. Prima probă (10 minute)

```
python ml\band.py --port COMx --seconds 3
```

Trebuie să scrie aproximativ `3000 samples in 3 s (want 3000), format text, 0 lost`.

| Ce apare | Ce înseamnă |
|---|---|
| ~3000 eșantioane, `format text`, 0 pierdute | merge, continuați |
| 0 eșantioane | port greșit, alt program ține portul, sau firmware vechi |
| multe pierdute | de rezolvat înainte de orice înregistrare |

Apoi 20 de secunde de tastat și graficul:

```
python ml\record.py --port COMx --participant P01 --only typing --seconds 20
python ml\plot_session.py <folderul scris de comanda de mai sus>
```

**Ce căutăm pe grafic:** un vârf pe piezo în jurul apăsărilor de taste. Dacă nu se vede, mutați discurile (mai spre cot, pe partea cu mușchi, banda mai strânsă) și repetați. Nu treceți mai departe fără vârf vizibil.

## 4. Înregistrarea completă (12 minute de om)

```
python ml\record.py --port COMx --participant P01
```

Programul conduce singur prin 7 segmente (8,5 minute): repaus, tastat, click pe ținte, touchpad, apoi trei atacuri (botul tastează cât mâna stă; botul tastează cât miști degetele aiurea; brățara pe masă).

- Fiecare om primește alt cod: `P01`, `P02`, `P03`. Fără nume.
- Între oameni brățara se pune la loc cât mai la fel.
- Minimum: toți trei. Orice voluntar în plus (5 minute de explicat + 9 de înregistrat) întărește paper-ul.
- Datele rămân în `ml\data\`, care nu urcă pe GitHub. **Nu ștergeți folderul.**

## 5. Antrenare și cifre (5 minute, lucrează calculatorul)

```
python ml\train.py --data ml\data --hand right
python ml\report.py
```

Iese `ml\results.md` și graficele din `ml\figures\`. Acolo e și comparația pentru paper: **regula din ceas față de modelul antrenat**, pe aceleași evenimente.

## 6. Ce urmează din cifre (Cristiana + voi)

| Ce | Cine | Timp |
|---|---|---|
| Cifrele și graficele intră în paper (branch `paper`), compilare în Overleaf | Cristiana | 45–60 min |
| Praguri mai bune pentru regula din ceas (`k`, fereastra), scoase din înregistrări | Cristiana + Bogdan | 20 min |
| Pragul de trecere al verifier-ului (80%) verificat pe o sesiune reală de om | Marius | 15 min |
| Video de rezervă cu o rulare completă a demo-ului | toți | 15 min |
| README verificat, paper pe `main`, submit | toți | 30 min |

## 7. Dacă brățara întârzie peste 7:00

Varianta scurtă, o oră: pașii 3–5 doar cu un singur om. Paper-ul spune atunci cinstit „un participant, studiu pilot”.

## 8. De hotărât de voi, nu de ML

1. **Demo-ul merge pe Bluetooth**, cu regula din ceas? Atunci modelul antrenat apare în paper și dă pragurile, dar nu rulează live.
2. **Tastat cu două mâini în demo:** tastele mâinii fără brățară nu pot fi legate de mușchi și trag procentul în jos. Fie examenul rămâne pe click-uri, fie pragul se calculează pe tipuri de input (cum propuneți deja în `docs/BAND_TESTS.md`, secțiunea 8).
3. Numele proiectului în fișierele noi (`packages/app`, firmware): pe `main` s-a făcut redenumirea în Perplex, dar codul urcat după aceea folosește iar MYOSIG.
