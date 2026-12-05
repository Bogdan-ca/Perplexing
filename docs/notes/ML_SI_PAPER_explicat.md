# ML și paper, explicate (notițele Cristianei)

> Notițe personale, în română. Nu sunt spec oficial și nu se dau merge în main.
> Ultima actualizare: 5 dec 2026, seara (vezi secțiunea 10).

## 1. Ideea într-o propoziție

Partea de ML răspunde la o singură întrebare: **pentru fiecare tastă sau click de pe laptop, a existat în același moment o mișcare reală în corpul celui care poartă brățara?**

Pitch: „Pulsul arată că ești viu. Noi arătăm că tu ai făcut acțiunea."

## 2. Ce construim în seara asta

```
[Core2 + piezo + bandă de flexie + puls] ──USB──▶ [Python pe laptop: înregistrare + model] ──▶ [site: APROBAT / RESPINS]
```

- **Disc piezo:** simte vibrația (mușchi sau impactul tastei). Poziția o alegem din date: 1 minut la încheietură, 1 minut spre cot, ne uităm pe grafic.
- **Bandă de flexie pe arătător:** arată că degetul s-a mișcat. Arătătorul face click stânga, glisează pe touchpad și apasă o parte din taste (u, n, m, h, j, y).
- **Senzor de puls:** arată că e un om viu. Când degetul se mișcă, pulsul devine zgomot, deci regula e „puls valid văzut în ultimele 15 s", măsurat când mâna stă.
- **Modelul rulează pe laptop**, nu pe ESP32. În demo folosim USB, nu Bluetooth.

Ce am tăiat pentru seara asta (merge pe un slide „versiunea de produs"): aplicația Tauri, cloud, blockchain, identitatea (OWNER), ZK, semnarea criptografică.

## 3. Partea de ML, pas cu pas

**1. Aduni date.** Programul de înregistrare salvează, pe același ceas:
- semnalele brățării (piezo, flexie, puls), o mie de valori pe secundă;
- evenimentele de pe laptop: ce tastă sau click s-a întâmplat și când.

**2. Tai datele în exemple.** Un exemplu = o tastă (sau un click) plus bucata de semnal din jurul ei, de la 400 ms înainte până la 150 ms după.

**3. Calculezi features.** Un „feature" e un număr care rezumă semnalul. Exemple:
- cât de tare a vibrat piezo-ul față de liniște;
- cât de repede s-a îndoit degetul;
- cu câte milisecunde înaintea tastei a început mișcarea.

Features se iau **doar din semnalele corpului**, nu din ritmul tastării. Altfel modelul învață „ritm regulat = bot" în loc de „mușchi = om".

**4. Pui etichete.** Eticheta e răspunsul corect:
- tastele din segmentele în care a tastat omul = „om";
- tastele din segmentele de atac = „bot";
- exemple false făcute din cele bune: tastele omului mutate în timp cu 0,5–3 s față de semnal. Corpul s-a mișcat, dar nu în același moment. Asta trebuie să învețe modelul să respingă.

**5. Antrenezi modelul.** Primește rândurile de numere și etichetele și găsește regula care le separă. Folosim regresie logistică și gradient boosting. Durează secunde.

**6. Evaluezi cinstit: leave-one-participant-out.** Antrenezi pe 2 oameni, testezi pe al treilea, apoi rotești. Arată că merge pe un om pe care modelul nu l-a văzut (cum va fi jurorul).

**7. Scor de sesiune.** O singură tastă poate fi judecată greșit. Verdictul se dă pe ultimele 10 evenimente plus puls: **OM / BOT / FĂRĂ PULS**.

**8. Live.** Același model primește datele în timp real și trimite verdictul la site (format: `docs/DATA_FORMAT.md`).

## 4. Protocolul de înregistrare

Fiecare participant (ID: P01, P02…, fără nume) trece prin aceleași segmente:

| Segment | Durată | Ce se întâmplă | Ce ar trebui să vadă brățara |
|---|---|---|---|
| `rest` | 60 s | Mâna stă | Puls curat, nimic altceva |
| `typing` | 120 s | Copiază un text dat | Flexie și vibrație la taste |
| `mouse_click` | 90 s | Click pe ținte | Flexie la click |
| `touchpad` | 90 s | Mișcă și dă tap | Flexie la glisare și tap |
| `attack_bot_rest` | 60 s | Botul tastează, mâna stă pe masă | Puls da, flexie nu |
| `attack_bot_mimic` | 60 s | Botul tastează, omul mișcă degetele aiurea | Flexie da, dar nepotrivită în timp cu tastele |
| `attack_no_wearer` | 30 s | Brățara pe masă, botul tastează | Fără puls, fără flexie |

Cu doar 3 participanți paper-ul e slab. 5–8 voluntari de la alte echipe, câte 5 minute, îl întăresc mult. Acord verbal, doar ID-uri.

**Siguranță:** laptopul pe baterie, fără încărcător, cât timp senzorii ating pielea.

## 5. Simulatorul

O brățară falsă, făcută din cod, ca să verific programul de înregistrare înainte să fie gata cea reală.

- Trimite aceleași linii, în același format, cu valori inventate: zgomot, puls fals de ~70 bpm, un vârf pe flexie la fiecare tastă.
- Programul de înregistrare nu știe că e fals.
- Când vine brățara, schimb `--sim` cu `--port COMx`.

Limita: nu dovedește nimic despre corp. Arată doar că nu sunt greșeli de cod. **În paper intră doar cifre de pe brățara reală.**

## 6. Deciziile luate la Prompt 1 și de ce

| Întrebare | Decizie | De ce |
|---|---|---|
| Simulatorul poate pune vârful de flexie înainte de tastă? | Nu, îl pune după tastă | E doar test de „țevi"; fiziologia o arată brățara reală |
| Ce salvăm la o tastă: litera sau doar tipul? | Litera exactă, doar în timpul unui segment | Banda e pe arătător: trebuie să știm ce taste a apăsat el. Regula „fără coduri de tastă" e pentru produs, nu pentru studiu. `ml/data/` nu urcă pe GitHub |
| Unde tastează botul? | Într-o fereastră proprie (tkinter) | Altfel scrie în terminal și poate opri înregistrarea. Botul apasă doar litere și spații |
| Ce face simulatorul la atacuri? | Ignoră tastele cu flag-ul „injected" | Datele adevărate de atac vin de pe brățară |
| Cum tastează botul? | Ritm uman, cu pauze aleatoare, mouse pe curbe | Botul arată ca un om pentru calculator; doar corpul îl dă de gol |
| Alinierea ceasurilor | Offset + pantă | Ceasul brățării și al laptopului merg cu viteze puțin diferite (până la ~5 ms pe 2 minute). Primim și o cifră de precizie pentru paper |
| Git | Branch `ml` din main, push după fiecare etapă | Trei oameni, trei laptopuri: branch-ul și folderul `ml/` ne țin separați |
| Graficul de verificare | Semnale + media în jurul tastelor, salvat și ca PNG | Media arată în 10 secunde dacă senzorul prinde tastele |
| Textul de copiat | Română fără diacritice, același pentru toți, cu multe litere de arătător | Diferențele vin de la oameni, nu de la text |

**Despre flag-ul „injected":** Windows marchează tastele trimise de un program. Prinde doar boții simpli. Un bot care se dă drept tastatură fizică nu are flag, dar brățara îl prinde oricum, pentru că degetul nu s-a mișcat.

## 7. Paper-ul

Povestea experimentului, scrisă astfel încât altcineva să-l poată repeta. 4–6 pagini, în engleză.

| Secțiune | Ce scrie în ea | Când se scrie |
|---|---|---|
| Introduction | CAPTCHA a murit, AI-ul imită comportamentul, corpul nu | acum |
| Related Work | ce au făcut alții și ce e diferit la noi | acum, din `research_notes` |
| System | brățara, senzorii, cum ajung datele la laptop | acum |
| Method | protocolul, features, modelul, evaluarea | acum |
| Results | cifrele și graficele | după înregistrări |
| Limitations | om plătit, senzor păcălit, puțini participanți | acum |
| Conclusion | ce am arătat și ce urmează | la final |

Graficele din Results, fiecare cu întrebarea lui:
- **Cât de bine separă om de bot?** O curbă și o cifră între 0,5 (ghicește) și 1 (perfect).
- **Care senzor contează?** Doar piezo, doar flexie, ambele (ablație).
- **Pe ce merge mai bine?** Tastatură, click, touchpad.
- **Cu cât înainte de tastă se mișcă degetul?** Histogramă.
- **Ce atacuri prinde?** Procentul respins pentru fiecare.
- **Câte taste îi trebuie pentru un verdict sigur?**

Două reguli:
- **Nicio cifră inventată sau înfrumusețată.** Un rezultat slab raportat cinstit e mai bun decât un 99% care nu rezistă la întrebări.
- **Fiecare citare trebuie să existe.** Dacă sursa nu se găsește, se scrie `[CITATION NEEDED]`.

Fraza pentru studiu: „În studiu am înregistrat tastele doar pentru textul dat, cu acordul participanților. Produsul trimite doar momentul și tipul tastei."

## 8. Demo-ul (6 minute cu tot cu pitch)

1. Login → captcha „Ești uman?". Botul cu ritm de om încearcă → **RESPINS** (brățara nu arată nimic).
2. Omul mișcă degetele aiurea, botul tastează → **RESPINS** (mișcare există, dar nu se potrivește în timp). Ăsta e momentul care arată că modelul face ceva.
3. Omul cu brățara → **APROBAT**.

Botul e un script local, nu un agent LLM live. Înregistrăm un video de rezervă cu o rulare completă.

Fraza de scenă: „Botul nostru tastează cu ritm de om. Testele bazate pe comportament l-ar lăsa să treacă. Brățara îl prinde, pentru că niciun mușchi nu s-a mișcat."

## 9. Ordinea mea de lucru

1. Prompt 1 (înregistrare + simulator) și, în paralel, Prompt 3 (scheletul paper-ului).
2. Când vine brățara: mă uit pe grafic dacă se văd tastele în semnal. Dacă nu, îi spun imediat colegului de hardware.
3. Înregistrăm toți trei, plus voluntari.
4. Prompt 2: model + cifre + grafice.
5. Pun cifrele în paper.
6. Prompt 4: verdictul live pentru site.
7. Nu mai adăugăm nimic cu 1–2 ore înainte de submit. Video de rezervă, README actualizat, submit, somn.

## 10. Ce s-a schimbat de la prima versiune (seara de 5 dec)

Secțiunile de mai sus descriu planul inițial. Unde diferă, e valabil ce scrie aici.

### Hardware (final, de la Marius)

- Banda stă pe antebraț, la 5–8 cm sub cot. Mușchii care mișcă degetele sunt acolo, deci se văd și tastele, și click-ul, și touchpad-ul.
- Pe bandă e un **Arduino Nano 33 BLE Sense Rev2**: 4 discuri piezo, un senzor de presiune (FSR), senzorul de puls, banda de flexie de pe deget și senzorul de mișcare (IMU) de pe placă.
- **Core2** stă la încheietură și doar trece datele mai departe spre laptop, pe USB.
- La început e conectat un singur piezo. Canalele nelegate trimit 0.

### Formatul datelor

- Nu mai sunt linii de text. Brățara trimite pachete binare de 162 de octeți, la fiecare 10 ms. Un pachet are 10 măsurători pentru 7 canale (piezo1–4, fsr, pulse, flex), o citire de IMU, un număr de ordine și o sumă de control.
- Numărul de ordine arată dacă s-a pierdut un pachet. Suma de control arată dacă a ajuns stricat.
- `docs/DATA_FORMAT.md` (PR #1) descrie formatul vechi și nu mai e valabil. Formatul pentru site e în `ml/LIVE_API.md`, pe branch-ul `ml`.

### Verdictul are cinci valori

| Verdict | Când apare |
|---|---|
| `OM` | Evenimentele judecate au semnal de corp potrivit în timp, iar pulsul e valid |
| `BOT` | Evenimentele judecate nu au semnal de corp |
| `FARA_PULS` | Brățara nu vede puls (nu e purtată) |
| `NEVERIFICAT` | Peste 60% din ultimele 20 de evenimente nu pot fi judecate |
| `SE_VERIFICA` | Încă nu sunt destule evenimente |

### Taste care nu pot fi judecate

Brățara e pe o singură mână. Tastele celeilalte mâini și Space (apăsat cu degetul mare al oricărei mâini) nu au cum să apară în semnal. Modelul nu le dă scor. Dacă ar ghici, un om care tastează cu mâna cealaltă ar ieși „bot".

Urmarea pentru demo: **captcha-ul se face din click-uri și taste ale mâinii cu brățara** (de exemplu 3–4 ținte de click și un PIN). La text normal cu două mâini, verdictul sare între OM și NEVERIFICAT.

### Corecturi de corectitudine făcute în model

- Flag-ul „injected" de la Windows nu intră în features. Altfel modelul ar învăța flag-ul, nu corpul.
- Exemplele false făcute prin mutare în timp se aruncă dacă pică la mai puțin de 250 ms de o altă apăsare reală. Acolo corpul chiar s-a mișcat, deci eticheta „bot" ar fi greșită.
- Pulsul e o stare a sesiunii, calculată doar din trecut, nu un feature al fiecărei taste.
- Un bot care apasă doar taste nejudecabile primește NEVERIFICAT, nu OM.

### Verdictul live

- `ml/live.py` pornește un server la `ws://localhost:8765/live`. Trimite mesaje `signal`, `event`, `verdict` și `status`. Site-ul poate trimite `{"type":"reset"}` ca să înceapă o sesiune nouă.
- De la apăsare la mesaj trec ~250 ms. Pe scenă pare instant.
- Test pe simulator (date sintetice): eu 130 de evenimente judecate, toate ca om; botul 67 judecate, 1 ca om.

### Ce a arătat testul live și ce am hotărât

| Ce s-a văzut | Decizie |
|---|---|
| `FARA_PULS` după ~27 s de tastat fără pauză, deși pulsul exista | E greșeală de logică, se repară acum. Când mâna se mișcă, pulsul nu se poate măsura, deci starea rămâne cea dinainte. `FARA_PULS` apare doar dacă a fost liniște și tot nu s-a văzut puls |
| `NEVERIFICAT` pâlpâie la tastat cu două mâini | Captcha doar cu mâna cu brățara. Site-ul arată o singură decizie, la finalul captcha-ului |
| Verdictul rămâne ~8 evenimente pe sursa veche | Site-ul trimite `reset` la începutul fiecărei încercări |
| O tastă a botului a primit scor de om, pentru că am dat eu click la 90 ms după ea | Limită cunoscută, scrisă în paper: dacă omul și botul apasă în același moment, botul ia credit. Verdictul pe sesiune nu s-a schimbat |

### Blockchain

Facem varianta mică: un contract pe Base Sepolia care păstrează hash-ul verdictului unei sesiuni. Ce putem spune cinstit: „verdictul nu mai poate fi rescris după aceea". Nu spunem că blockchain-ul dovedește că ești om. Dacă nu merge, demo-ul rulează fără el.

Inelul (PULS) nu se mai face. README-ul încă îl descrie și trebuie rescris la final.

## 11. Cum se leagă modelul meu de restul sistemului (după update-ul de pe main, 5 dec ~23:00)

Pe `main` au apărut site-ul, serverul de verificare și contractele. Demo-ul nu mai e o pagină de login cu captcha, e un **examen online** cu panou de profesor. De citit: `docs/ARCHITECTURE.md`, apoi `docs/VERIFIER.md`.

Drumul unui click:

```
brățară ──USB──▶ aplicația de pe laptop (packages/relay) ──▶ verifier (Cloudflare) ──▶ panoul profesorului
                   - vede fiecare tastă și click din Windows        - compară cu ce a văzut pagina de examen
                   - JUDECĂTORUL: a fost mușchi în spate?           - dă verdictul și îl ancorează pe blockchain
                   - semnează o „pagină" pe secundă
```

- **Modelul meu este judecătorul.** Acum locul lui e ținut de reguli simple (`HubJudge` în `packages/relay/myosig_relay.py`): un vârf pe piezo între 250 și 40 ms înainte de apăsare. README-ul spune că regulile sunt „placeholder pentru modelul Cristianei".
- Judecătorul primește un eveniment și întoarce două valori: `bound` (da/nu) și `conf` (0–100).
- Serverul meu `ml/live.py` nu e folosit de site-ul lor. Rămâne pentru testele mele și ca rezervă.

Cele patru etichete ale verifier-ului, pentru fiecare input văzut de pagină:

| Etichetă | Înseamnă |
|---|---|
| `human` | Windows l-a văzut și brățara l-a legat de mușchi |
| `no_muscle` | Windows l-a văzut, dar pe braț nu s-a mișcat nimic |
| `injected` | Windows l-a marcat ca trimis de un program |
| `site_only` | L-a văzut doar pagina (bot în browser) |

Examenul trece dacă cel puțin 80% din inputuri sunt `human` și cel mult 2% sunt `injected` sau `site_only`.

**Problema deschisă:** aplicația de pe laptop păstrează doar clasa tastei („literă"), nu tasta. Judecătorul nu are de unde ști că o literă a fost apăsată cu mâna fără brățară, deci o trece `no_muscle`. Un om care tastează cu două mâini poate pica pragul de 80%. Examenul are un câmp de nume și o întrebare cu răspuns liber. Pe scenă: tastat doar cu mâna cu brățara, sau întrebări doar cu click.

Blockchain: contractele sunt testate local. Base Sepolia așteaptă ETH de test.

## 12. Noaptea de 5 spre 6 dec: ce s-a mai hotărât

- **Numele proiectului e Perplex**, nu MYOSIG. Redenumirea e pe `main`. Au rămas `myosig` doar adresele de pe Cloudflare, textele semnate și folderul cheii (`~/.myosig`), ca să nu se strice ce rulează online.
- **Hardware final:** 3 discuri piezo, senzor de presiune (FSR), puls, senzor de mișcare. Fără banda de pe deget și fără al patrulea piezo. Lista canalelor active stă într-un singur loc (`ACTIVE` din `ml/band.py`).
- **Modelul intră în aplicația colegilor ca `--judge model`** (`ml/judge.py` + 7 rânduri în `packages/relay/perplex_relay.py`, doar pe branch-ul `ml`).
- **Tastat cu două mâini:** demo-ul rulează cu `--key-context-s 1.5`. O tastă fără semnal trece dacă în ultimele 1,5 s a existat o tastă cu semnal. Pe date sintetice, tastele unui om ies „om" 68% fără regulă și 98% cu ea. Riscul acceptat: un robot USB care tastează în timp ce purtătorul tastează și el ar trece. Se scrie în paper la limitări.
- **Pulsul:** când mâna se mișcă, pulsul nu se poate măsura, deci starea rămâne cea dinainte. `FARA_PULS` apare doar după ~15 s de liniște fără puls. La pornire, până se poate măsura, verdictul e `SE_VERIFICA`.
- **`contact_ok` = `pulse_ok`:** nu avem senzor de contact; un puls valid e dovada că brățara atinge pielea.
- **Antrenare = live:** features se calculează la fel în ambele, din ultimele 20 s de semnal. Diferența măsurată: 0.
- **Proba cu verifier-ul local:** 68 de pagini trimise, 0 refuzate. Apăsările de taste nu au fost încă exersate în aplicația lor.

Toate cifrele de până acum sunt pe date sintetice. În paper intră doar cele de pe brățara reală.
