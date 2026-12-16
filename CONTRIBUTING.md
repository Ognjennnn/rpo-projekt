# Navodila za delo z Git repozitorijem

## 1. Branch strategija (poenostavljen Git Flow)
- `main` – stabilna verzija izdelka, pripravljena za predstavitev in oddajo.
- `develop` – glavna razvojna veja, v katero se združuje delo vseh članov.
- `feature/<kratek-opis>` – nova funkcionalnost (npr. `feature/prijava-kvarov`).
- `fix/<kratek-opis>` – odprava napak (npr. `fix/povezava-baza`).
- `docs/<kratek-opis>` – dopolnitve dokumentacije (npr. `docs/docker-navodila`).

Neposreden `git push` v veji `main` in `develop` ni dovoljen.

## 2. Commit pravila (Conventional Commits)
Uporabljamo format `tip: kratek opis spremembe`:
- `feat:` nova funkcionalnost (npr. `feat: dodan obrazec za obvestila`)
- `fix:` popravek napake (npr. `fix: odpravljen konflikt vrat v compose`)
- `docs:` spremembe dokumentacije
- `chore:` konfiguracija, Docker in infrastruktura
- `refactor:` preoblikovanje kode brez spremembe delovanja

## 3. Code Review postopek
1. Iz veje `develop` ustvari novo vejo (`git checkout -b feature/ime-naloge`).
2. Po končanem delu odpri **Pull Request (PR)** v vejo `develop` in kratko opiši spremembe ter način testiranja.
3. Vsaj **en drug član ekipe** pregleda kodo, preveri delovanje in potrdi PR (**Approve**).
4. Po potrditvi se sprememba združi (**Merge**) in izvorna veja se samodejno izbriše.