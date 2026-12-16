# Navodila za delo z Git repozitorijem in kodo

## 1. Branch strategija in sledljivost
Vsaka sprememba mora biti povezana z nalogo v **ClickUpu** (ID naloge v imenu veje):
- `main` – stabilna verzija izdelka za predstavitev in oddajo.
- `develop` – glavna razvojna veja, iz katere vedno ustvarjamo nove veje.
- `feature/TASK-<id>-<kratek-opis>` – nova funkcionalnost (npr. `feature/TASK-12-prijava-okvar`).
- `fix/TASK-<id>-<kratek-opis>` – odprava napake (npr. `fix/TASK-15-povezava-baza`).
- `docs/TASK-<id>-<kratek-opis>` – dokumentacija in konfiguracija.

Neposreden `git push` v veji `main` in `develop` ni dovoljen.

## 2. Organizacija kode (brez konfliktov)
- Vsak modul ima svojo datoteko v mapi `backend/routes/<modul>.py` (Flask **Blueprint**) in svoj HTML v `frontend/templates/`, ki deduje iz `base.html`.
- Povezavo z bazo uvozimo iz `backend/db.py` (`get_db_connection`).
- Nov Blueprint samo registriramo z eno vrstico v `backend/app.py`.
- Datoteke `.env`, gesla in API ključi se **nikoli** ne dodajajo v Git.

## 3. Commit pravila (Conventional Commits)
Uporabljamo format `tip: kratek opis spremembe`:
- `feat:` nova funkcionalnost (npr. `feat: dodan obrazec za prijavo okvar`)
- `fix:` popravek napake (npr. `fix: popravljen SQL poizvedba za obvestila`)
- `docs:` spremembe dokumentacije
- `chore:` konfiguracija, Docker in infrastruktura
- `test:` dodani ali posodobljeni testi
- `refactor:` preoblikovanje kode brez spremembe delovanja

## 4. Pull Request, Code Review in avtomatizirana preverjanja (CI)
1. Pred začetkom posodobi razvojno vejo (`git checkout develop` in `git pull origin develop`) ter odpri novo vejo (`git checkout -b feature/TASK-xx-opis`).
2. Spremembe naj bodo majhne in pregledljive. Po končanem delu odpri **Pull Request (PR)** v vejo `develop` in izpolni samodejno predlogo (vključno z ID-jem ClickUp naloge).
3. Samodejna preverjanja (**GitHub Actions CI**) morajo uspešno zaključiti.
4. Vsaj **en drug član ekipe** pregleda kodo (logika, robni primeri, varnost) in potrdi PR (**Approve**).
5. Po potrditvi se sprememba združi (**Merge**) in izvorna veja se izbriše.