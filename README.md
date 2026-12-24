# RPO Projekt – Aplikacija za upravljanje stavb

Skupinski projekt pri predmetu Razvoj programske opreme (2026/27). Spletna aplikacija (PWA) za stanovalce, najemodajalce in upravnike stavb (pregled stroškov, prijava kvarov, obvestila, glasovanja in predlogi).

## Tehnološki sklad
- **Backend:** Python (Flask)
- **Frontend:** HTML, CSS, JavaScript
- **Podatkovna baza:** MySQL 8.0
- **Kontejnerizacija:** Docker in Docker Compose
- **Vodenje in dokumentacija:** ClickUp, GitHub Wiki, Discord

## Zagon okolja z Dockerjem

### Predpogoji
- Nameščen in zagnan **Docker Desktop**
- Nameščen **Git**

### Postopek zagona
1. Kloniraj repozitorij in preklopi na razvojno vejo `develop`:

~~~bash
git clone https://github.com/Ognjennnn/rpo-projekt.git
cd rpo-projekt
git checkout develop
~~~

2. Ustvari lokalno datoteko `.env` iz predloge (`.env` se nikoli ne pošilja v Git):
   - **Windows (PowerShell / CMD):** `copy .env.example .env`
   - **macOS / Linux:** `cp .env.example .env`

   Pred zagonom aplikacije je potrebno v datoteki `.env` nastaviti
   spremenljivko `SECRET_KEY`, ki se uporablja za varno podpisovanje
   uporabniških sej.

   Naključni skrivni ključ lahko generiramo z ukazom (potreben je Python):

   ~~~bash
   python3 -c "import secrets; print(secrets.token_hex(32))"
   ~~~

   Generirano vrednost vpišemo v datoteko `.env`:

   ~~~env
   SECRET_KEY=generirani_skrivni_kljuc
   ~~~

   Če datoteka `.env` že obstaja, vanjo samo dodamo manjkajočo
   spremenljivko `SECRET_KEY`.

   Skrivnega ključa in datoteke `.env` ne pošiljamo v Git.

3. Zaženi vse storitve:

~~~bash
docker compose up --build
~~~

4. Odpri brskalnik na `http://localhost:5000` (ob uspešnem zagonu se izpiše potrditev povezave z MySQL bazo).

### Uporaba in zaustavitev
- **Zaustavitev kontejnerjev:** `docker compose down`
- **Ponastavitev baze (po spremembah v mapi `db/`):** `docker compose down -v` in nato znova `docker compose up --build`
- **SQL skripte:** Vse `.sql` datoteke v mapi `db/` se samodejno izvedejo ob prvem zagonu prazne baze.

## Struktura projekta
- `backend/` – Python Flask aplikacija in odvisnosti (`requirements.txt`)
- `frontend/` – HTML predloge (`templates/`) in statične datoteke (`static/css`, `static/js`)
- `db/` – SQL skripte za inicializacijo MySQL baze
- `CONTRIBUTING.md` – pravila za delo z Gitom (veje, commiti, Code Review)

## Dokumentacija in pravila dela
- Podrobna pravila za Git in Code Review so v datoteki [CONTRIBUTING.md](CONTRIBUTING.md).
- Projektna dokumentacija (specifikacija, arhitektura, načrt dela) je na zavihku **Wiki** tega repozitorija.
