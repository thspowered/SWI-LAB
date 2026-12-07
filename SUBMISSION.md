# Final project submission / Záverečné odovzdanie — SWI-LAB

Rozcestník k existujúcim artefaktom projektu, nie nová správa. Cesty sú
relatívne ku koreňu repozitára. Čo nie je hotové alebo overené, je uvedené
ako medzera.

## 1. Identifikácia

- **Projekt / rezervačná doména:** SWI-LAB — rezervácia laboratórnych
  prístrojov (Instrument, Reservation, User, Certification); kto, aký
  prístroj a na aký čas, bez prekryvu potvrdených rezervácií a iba pre
  certifikovaného používateľa. [README.md](README.md) *Doména*,
  [docs/intent-and-change.md](docs/intent-and-change.md) *Project Frame*.
- **Tím / cvičná skupina:** SWI-LAB / pondelok 14:15–15:45
- **Členovia (meno, osobné číslo):** Tomáš Hrubý (HRU0273), Tomáš Krišica
  (KRI0343)
- **Repozitár:** https://github.com/thspowered/SWI-LAB (verejný — PR,
  review, issues a behy CI sú dostupné tam)
- **Odovzdaná verzia:** tag **`final-submission`** na merge commite
  [PR #22](https://github.com/thspowered/SWI-LAB/pull/22) (`main`); ZIP je
  obsah tohto tagu (`git archive`), bez histórie `.git`. Kód aplikácie
  **`ea55a6f`**, verzia **0.4.1**, od C10 nezmenený; wheel
  `swilab-0.4.1-py3-none-any.whl`, SHA256
  `71239070d792617b1fb4f88064956bad88c09d3dc392b1b74b786f8b7bdf345b`.
  Historické baseline (tag → commit, v repozitári na GitHube):
  `c02-baseline-v0.2` → `38486dc`, `c03-architecture` → `63ec3f7`,
  `c05-detailed-design` → `c7df7a0`, `c08-controlled-change` → `10677ca`,
  `c09-release` → `fd8a16f` (RC 0.4.0), `c11-plan-validacie` → `bad9a8d`.
- **Build, spustenie, testy:** [README.md](README.md) *Ako to spustiť*
  (venv z `requirements-dev.lock`, `docker compose up -d --wait db`,
  `pytest`, `uvicorn swilab.main:app`). Celá kontrola ako v CI jedným
  príkazom `scripts/ci_check.sh` — README *C09 → Príkazy* (6 krokov: lock,
  testy, testy pri inom pásme, mutácie, test cases cez HTTP, wheel).
  **Z rozbaleného ZIPu** (bez `.git`) sa čas zostavenia zadá zvonka — je to
  čas commitu s kódom `ea55a6f`:
  `SOURCE_DATE_EPOCH=1795368600 scripts/ci_check.sh`; wheel vyjde s tým
  istým SHA256 ako vyššie.
- **Testovacie dáta a konfigurácia:** jediná premenná `DATABASE_URL`
  (`.env.example` → `.env`); databáza PostgreSQL 16 z `docker-compose.yml`
  na porte 5433, bez volume (`ADR-02`). Testy si dáta zakladajú samé
  (`tests/conftest.py`). Dáta pre validáciu: `scripts/c11_seed.py reset` /
  `stav` (README *C11*). Ukážka všetkých operácií: `scripts/demo.py`
  (README *Operácie*). Pozor: `pytest`, `demo.py` a `c08_baseline_tc.py`
  tabuľky mažú.

## 2. Stav produktu

Posledný beh celej kontroly: **2026-12-06** na commite `ed66fec` (vetva PR #21, kód
`ea55a6f`), čistý venv z locku — `322 passed` pri UTC aj pri
`PGTZ=Europe/Prague`, 51 mutácií / 0 prežilo, `TC-C08-01..03` PASS, wheel
zhodný s C10 ([evidence, *C12 → Testovaná verzia*](docs/evidence-and-evolution.md)).
CI na GitHube beží pri každom push do `main` (`.github/workflows/ci.yml`),
posledný beh na `c7514b9` `success`.

| Funkcia / pravidlo | Specified | Designed | Implemented | Verified | Dôkaz alebo známa medzera |
|---|---|---|---|---|---|
| **Create Reservation** (OP-01) | YES — [spec](docs/specification.md) §3, REQ-01, REQ-02 | YES — [diagrams](docs/diagrams.md) §3.1; [architektúra](docs/architecture-and-decisions.md) G2 | YES — `api/reservations.py::create_reservation` → `services/reservations.py::create_reservation` | YES | `tests/test_operations.py::test_create_produces_draft`, `test_create_rejects_*`, `test_create_start_boundary` (hranica `starts_at == now`, nález F-02); `tests/test_api.py::test_http_create_reservation` |
| **Check Availability** (OP-02) | YES — §4, REQ-03, REQ-13 | YES — diagrams §3.2; G2 *Availability Query* | YES — `check_availability` (API aj služba) | YES | `test_availability_interval_boundaries`, `test_availability_reports_conflicting_reservation`, `test_draft_and_cancelled_do_not_block`, `test_availability_rejects_*` (`test_operations.py`); `test_expired_request_does_not_block` (`test_approval.py`) |
| **Confirm Reservation** (OP-03) | YES — §5, REQ-04, REQ-05, REQ-06, REQ-10, REQ-16 | YES — diagrams §3.3; C03 H1, H2, ADR-01; C05 `confirm_decision` | YES — `confirm_reservation` | YES | deklarovaná funkcia — časť 3 |
| **Cancel Reservation** (OP-04) | YES — §6, REQ-07, REQ-08, REQ-09, REQ-14; BR-03 | YES — diagrams §3.4; C05.6 detailná sekvencia *Cancel*, tabuľka `cancel_decision` | YES — `cancel_reservation` | YES | `test_cancel_confirmed_frees_instrument`, `test_cancel_confirmed_boundary` (60 min), `test_cancel_is_idempotent`, `test_cancel_by_foreign_student_is_forbidden` (`test_operations.py`); `test_http_cancel_*` (`test_api.py`) |
| **Schvaľovanie** (C02 v0.2: OP-05 approve / reject; v0.4: lehota 48 h, CR-08) | YES — §7, REQ-11, REQ-12, REQ-15; BR-07, BR-08; [change-impact-c02.md](docs/change-impact-c02.md) | YES — diagrams §2 a §3.5; C05 `expiry_decision`; DD-8, DD-9 | YES — `decide_reservation`, `expire_request_if_dead`, `rules.decision_deadline` | YES | `tests/test_approval.py` (41 testovacích funkcií, napr. `test_supervisor_approves_request`, `test_supervisor_rejects_request_and_frees_instrument`, `test_approval_rechecks_overlap`, `test_expiry_boundary`, `test_approval_at_the_48h_boundary`); `TC-C08-01`, `TC-C08-03`. **Medzera I-01:** bez oznámení (TBD-03) a bez čítacej operácie (TBD-09) sa vedúci o žiadosti nedozvie — end-to-end použiteľné iba cez API s poznaným ID |
| **BR-02 — invariant exkluzívneho prístroja** | YES — §2 BR-02 | YES — ADR-01 (jediný vlastník, zámok nad riadkom prístroja); C05 *Invariant Guard* | YES — `_lock_instrument` (`FOR NO KEY UPDATE`), `_overlapping_blocking`, `enter_blocking_state` | YES | `tests/test_concurrency_req05.py` (súbeh na PostgreSQL), `tests/test_architecture_conformance.py`; meranie I-02 — 50 súbežných potvrdení, BR-02 drží. **Prijatý dôsledok ADR-01:** databáza invariant nevynucuje (zápis mimo aplikácie ho obíde); dotaz na prekryv bez indexu (R-08) |
| **Ostatné pravidlá** BR-01, BR-03 až BR-08 | YES — spec §2 | YES — C05.4, C05.8 | YES, BR-06 PARTLY — `domain/rules.py`, `domain/transitions.py` | YES | `tests/test_transitions.py`, `tests/test_lifecycle_contracts.py`; mutácie `scripts/mutation_check.py`. **PARTLY BR-06:** identita je UUID v požiadavke, prihlasovanie produkt nemá (zjednodušenie v0.1) |

## 3. Deklarovaná dokončená funkcionalita

- **Vybraná funkcionalita:** **Confirm Reservation (OP-03)** — tá istá
  inžinierska línia ako C03 (AS-IS aj TO-BE), C05, technické review C07,
  C08/C09 (CR-08) a C10.
- **Cieľ používateľa, rozsah a úspech:** študent (alebo vedúci za neho) chce
  mať prístroj na konkrétny čas naozaj zabezpečený. Úspech je rezervácia
  v stave `CONFIRMED`, ktorá prístroj blokuje a s ničím sa neprekrýva
  (BR-02); pri prístroji so schvaľovaním žiadosť `PENDING_APPROVAL`
  s termínom rozhodnutia v odpovedi (REQ-10, AC-06).
- **Hlavný a alternatívne / chybové scenáre:** spec §5 *Hlavný úspešný
  scenár* (kroky 1–7) a *Alternatívne / chybové výsledky* — neznáma
  rezervácia, cudzí žiadateľ, zdrojový stav nie je `DRAFT`, neaktívny
  prístroj, certifikát (BR-04), prekryv `409 OVERLAP` (ostáva `DRAFT`),
  `ALREADY_STARTED`; súbeh REQ-05; žiadosť REQ-10; REQ-16. Test case
  `TC-C08-02` (prekryv s potvrdenou rezerváciou, negatívny).

| Artefakt / tvrdenie | Presná cesta a lokátor |
|---|---|
| Požiadavky, scenáre, akceptačné podmienky | [docs/specification.md](docs/specification.md) §5 *OP-03 — Confirm Reservation* (REQ-04, REQ-05, REQ-06, REQ-10, REQ-16, príklady overenia), §10 *Kontrola prijatia požiadaviek*; `AC-01`–`AC-10` z CR-08 v [docs/intent-and-change.md](docs/intent-and-change.md) *C08 — Controlled Change: CR-08* |
| Use case, aktivita, stavy; pravidlá a invarianty | [docs/diagrams.md](docs/diagrams.md) §1 (prípady užitia), §2 (stavový diagram), §3.3 (aktivita OP-03); spec §2 BR-01, BR-02, BR-04, BR-05, BR-06, BR-08 |
| Architektúra (vlastníctvo, rozhrania, statický a runtime pohľad), ADR | [docs/architecture-and-decisions.md](docs/architecture-and-decisions.md) *C03 — Architektúra*: B (drivery D-1–D-4), C2 (odpovednosti), D–E3 (dve alternatívy tým istým scenárom), **ADR-01** (+ *Doplnenie 2026-11-22* — meranie I-02), G1 kontext, G2 statická architektúra, G3 vlastníctvo prechodov, G4 runtime. Historický AS-IS: *C03 časť A* (A1–A8) a delta *J* — nie je to aktuálny návrh |
| Návrhová sekvencia a triedny diagram | tamtiež **H1** *Návrhový sekvenčný diagram — Confirm Reservation*, **H2** *Návrhový triedny diagram*, I *Cross-view kontrola* |
| Detailný návrh (jednotka, kontrakt, logika, vetvy) | *C05 — Detailed Design*, jednotka Reservation Lifecycle: C05.4 *Transition Policy*, *Invariant Guard* (`enter_blocking_state()`), *Predpoklady alokácie*; C05.8 tabuľka `confirm_decision`, *Poradie zamietnutí (DD-7)*, *Súbeh*; termín rozhodnutia *DD-8*, *DD-9* (časť *C09 — Návrh zmeny CR-08*) |
| Implementácia a perzistentný stav | `src/swilab/api/reservations.py::confirm_reservation` (`POST /reservations/{id}/confirm`) → `src/swilab/services/reservations.py::confirm_reservation` → `_lock_reservation`, `_require_authorized`, `domain/transitions.py::confirm_decision`, `_require_allocatable`, `_lock_instrument`, `_overlapping_blocking`, `enter_blocking_state`; `domain/rules.py::decision_deadline`; `src/swilab/models.py` (tabuľka `reservations`, stĺpec `decision_deadline`, obmedzenie `ck_reservations_request_has_deadline`) |
| Verifikačné prípady (pozitívne aj negatívne / hraničné) | `tests/test_operations.py`: `test_confirm_allocates_instrument`, `test_confirm_rejects_overlap_and_keeps_draft`, `test_confirm_allows_adjacent_interval`, `test_confirm_rejects_wrong_category_certification`, `test_confirm_is_not_idempotent`, `test_confirm_by_foreign_student_is_forbidden`, `test_supervisor_confirms_foreign_reservation`, `test_confirm_after_start_is_rejected`, `test_confirm_rejects_inactive_instrument`; `tests/test_api.py`: `test_http_confirm_reservation`, `test_http_confirm_without_certification_is_rejected`; `tests/test_approval.py`: `test_confirm_on_guarded_instrument_creates_request`, `test_confirm_rejects_overlap_with_live_request`, `test_confirm_ignores_expired_request`, `test_http_confirm_of_a_request_returns_its_decision_deadline`; `tests/test_concurrency_req05.py::test_concurrent_conflicting_confirmations`; `tests/test_transitions.py::test_confirm_decision_table_for_draft`, `test_confirm_decision_judges_state_before_time`; `tests/test_lifecycle_contracts.py::test_confirm_enters_exactly_the_state_the_policy_chose`; `TC-C08-02` (`scripts/c08_baseline_tc.py`, HTTP + stav čítaný novým spojením z databázy); C10 situácie úspešné potvrdenie a zamietnutá kolízia (`scripts/c10_provoz.py`) |
| Vykonané výsledky / oracle / testovaná verzia | 2026-12-06 na `ed66fec` (kód `ea55a6f`): `scripts/ci_check.sh` — `322 passed` (UTC aj `Europe/Prague`), 51 mutácií / 0 prežilo (pre potvrdenie najmä M6, M11, R1), `TC-C08-01..03` PASS; [evidence](docs/evidence-and-evolution.md) *C05 → Unit/component tests executed*, *C08 → TC-C08-01..03*, *C09* (tabuľka expected / actual AC-01–AC-10) |
| Súvisiace nálezy, zmeny, prevádzková a validačná evidencia | nálezy z C06 **F-01** (pásmo databázy, oprava `8b1083b`) a **F-02** (hranica, `fe6c298`) — evidence *C07*; **CR-08** (C08 rozhodnutie, C09 implementácia, termín rozhodnutia v odpovedi potvrdenia); odpovede cez Reservation Store — [PR #16](https://github.com/thspowered/SWI-LAB/pull/16); prevádzka **C10** — situácie úspešné potvrdenie, zamietnutá kolízia, výpadok databázy (F-04 opravené, I-04 otvorené); **I-02** — 50 súbežných potvrdení, p95 276 ms, hranica 1 s; prezentácia `docs/SWI-LAB_confirm_krok_za_krokom.pptx` ([PR #10](https://github.com/thspowered/SWI-LAB/pull/10)); validácia **C12** (2026-12-06, jeden účastník mimo tímu): úloha A1 — rezervácia `CONFIRMED`, ale o hodinu neskôr (čas zadaný so `Z`), účastník o tom nevedel → **NESPRÁVNE PRESVEDČENIE**; evidence *C12*, zistenie Z-1, výpisy [docs/c12-vypisy.md](docs/c12-vypisy.md) |

- **Známe obmedzenia v tomto rozsahu:** bez prihlasovania — identita je UUID
  v požiadavke (BR-06); ID rezervácie má používateľ iba z odpovede, čítacia
  operácia nie je (TBD-09, I-01); BR-02 chráni zámok v aplikácii, nie
  databáza (ADR-01, prijatý dôsledok); dotaz na prekryv bez indexu (R-08);
  `/health` nekontroluje databázu (I-04); **C12 Z-1:** nový používateľ cez
  `/docs` zadal pražský čas so `Z` (UTC) a potvrdil rezerváciu o hodinu
  neskôr, než chcel — operácia je správna podľa špecifikácie, cieľ
  používateľa nedosiahnutý; navrhnutá úprava (príklad času s `+01:00`, veta
  v README a na kartách) nie je implementovaná.

## 4. Index existujúcich výstupov

| Zadanie | Kde to je, verzia / dôkaz / medzera |
|---|---|
| **C01** — Project Frame, review, engineering spike, walking skeleton | Project Frame a future pressure: [docs/intent-and-change.md](docs/intent-and-change.md) *Project Frame*, *Selected future pressure*. Review zmeny: [issue #1](https://github.com/thspowered/SWI-LAB/issues/1) → [PR #2](https://github.com/thspowered/SWI-LAB/pull/2). Spike: [evidence](docs/evidence-and-evolution.md) úvod (*Question / unknown* → *Decision*), `tests/test_persistence_spike.py`; rozhodnutia v [architecture-and-decisions.md](docs/architecture-and-decisions.md) *Stack* až *Open / neriešené v C01*. Walking skeleton: README *CP1 walking skeleton*. README *C01 Definition of Done*. Neskorší nález F-01 ukázal, že záver spiku závisel od pásma servera — opravené (C07). |
| **C02** — špecifikácia v0.1/v0.2, zmena schvaľovania, overenie správania | [docs/specification.md](docs/specification.md) — dnes v0.4, *História verzií*; schválenie §11, v0.1 [PR #3](https://github.com/thspowered/SWI-LAB/pull/3); [docs/diagrams.md](docs/diagrams.md); dopad zmeny [docs/change-impact-c02.md](docs/change-impact-c02.md) (commit `ada6d6e` pred `e6df8cf`); evidence *Prijatá baseline* až *Nezávislá revízia baseline v0.2*; aplikácia [PR #4](https://github.com/thspowered/SWI-LAB/pull/4), [PR #5](https://github.com/thspowered/SWI-LAB/pull/5); tag `c02-baseline-v0.2`; README *C02 Definition of Done*. Text v0.1 je v histórii (merge PR #3), v0.2 pod tagom `c02-baseline-v0.2`. |
| **C03–C04** — AS-IS, architektúra, rozhodnutia, návrh, implementácia / súlad | AS-IS: architecture *C03 časť A* (A1–A8, [PR #6](https://github.com/thspowered/SWI-LAB/pull/6)). Architektúra: *C03 — Architektúra* B–J, ADR-01 ([PR #7](https://github.com/thspowered/SWI-LAB/pull/7)). Evidence *C03 — Architecture Evidence* (implementácia, behaviour verification, conformance rule); `tests/test_architecture_conformance.py`; tag `c03-architecture`; README *C03 Definition of Done*. C04 sa samostatne nevyžaduje; future pressure z C01 zmerané v I-02. |
| **C05** — detailný návrh, odvodené testy, vykonanie, súlad DD a kódu | architecture *C05 — Detailed Design* (C05.1–C05.9); evidence *C05 — DD Verification Evidence* (*Tests derived from DD*, *Unit/component tests executed*, *Design ↔ implementation mismatch*, *Resolution*, *Nezávislá kontrola*); `tests/test_transitions.py`, `tests/test_lifecycle_contracts.py`, `scripts/mutation_check.py`; [PR #8](https://github.com/thspowered/SWI-LAB/pull/8); tag `c05-detailed-design`; README *C05 Definition of Done*. |
| **C06** — posudok iného tímu, prijaté nálezy a rozhodnutie vlastníka | Náš posudok tímu Hospoda Devs: [docs/c06-posudok-hospoda-devs.md](docs/c06-posudok-hospoda-devs.md) (ich `a8f1052`, 2026-10-26, F1–F3). Prijaté nálezy a naše rozhodnutia: evidence *C07 — Vyhodnotenie nálezov z C06* (F-01, F-02, F-03 — ACCEPT, opravy `8b1083b`, `fe6c298`, spec v0.3; zamietnutý kandidát). |
| **C07/C08 (CP1)** — A technické review, B riziká, C šesťslajdový status report | A: evidence *C07 — Vyhodnotenie nálezov z C06*. B: evidence *Registr rizík — C07/C08* (R-01–R-08, *Otvorené issues* I-01–I-04). C: pôvodný status report `docs/SWI-LAB_C08_Project_Status.pptx` (6 slajdov, reporting baseline `b17d58c`, prezentácia 2026-11-02; „C08" v názve súboru je toto zadanie C07/C08). [PR #9](https://github.com/thspowered/SWI-LAB/pull/9); prezentácia potvrdenia [PR #10](https://github.com/thspowered/SWI-LAB/pull/10). |
| **C08** — Controlled Change, baseline testy, dopad / varianty, rozhodnutie | [docs/intent-and-change.md](docs/intent-and-change.md) *C08 — Controlled Change: CR-08* (CR, impact matrix, options matrix, rozhodnutie ACCEPT A, odovzdanie do C09); evidence *C08 — Controlled Change: baseline a overenie dnešného správania* (krok 0 baseline `b0974e7`, `TC-C08-01..03`); `scripts/c08_baseline_tc.py`; peer review [PR #11](https://github.com/thspowered/SWI-LAB/pull/11); tag `c08-controlled-change`; README *C08* a *C08 Definition of Done*. |
| **C09** — výsledok zmeny, review, integrácia / regresia, build / CI, čistý checkout, release | README *C09 — Integration, CI and Release Record* (tabuľka *Záznam*); evidence *C09 — Integrácia, CI a reprodukovateľný release* (vetva A: lock, skript, artefakt, CI; vetva B: CR-08, rollback, identita artefaktu, review a nezávislá reprodukcia); ADR-02, DD-8, DD-9; `.github/workflows/ci.yml`, `scripts/ci_check.sh`, `requirements*.lock`, `scripts/cr08_*.sql`; [PR #12](https://github.com/thspowered/SWI-LAB/pull/12)–[#15](https://github.com/thspowered/SWI-LAB/pull/15); tag `c09-release` (RC 0.4.0 **CONDITIONAL**, wheel `cf090f0b…`). |
| **C10** — štyri prevádzkové situácie, pozorované výsledky a logy | evidence *C10 — Prevádzka* (*C10 — záznam*, *Návrh pred behom*, behy 3–5, *Čo C10 nepokrýva*); `scripts/c10_provoz.py`, `src/swilab/logs.py`, `tests/test_provoz.py`; README *C10* a *C10 Definition of Done*; [PR #17](https://github.com/thspowered/SWI-LAB/pull/17); verzia 0.4.1. Meranie ADR-01: evidence *I-02*, `scripts/i02_*.py`, [PR #18](https://github.com/thspowered/SWI-LAB/pull/18). |
| **C11** — všetky štyri plány validácie A–D | evidence *C11 — Plán validácie A–D*; karty účastníka [docs/c11-karty-ucastnika.md](docs/c11-karty-ucastnika.md); `scripts/c11_seed.py`; README *C11* a *C11 Definition of Done*; [PR #19](https://github.com/thspowered/SWI-LAB/pull/19), [PR #20](https://github.com/thspowered/SWI-LAB/pull/20); tag `c11-plan-validacie`. |
| **C12** — vykonaná validácia, zistenia, záver | evidence *C12 — Vykonaná validácia* (výber a zmeny protokolu pred vykonaním, záznam, odchýlky, zistenia Z-1–Z-5, rozhodnutie); vyplnené formuláre A a B v časti *C11*; výpisy stavu a požiadavky [docs/c12-vypisy.md](docs/c12-vypisy.md). 2026-12-06, kód `ea55a6f`, jeden účastník mimo tímu: metóda A vykonaná celá — A1 NESPRÁVNE PRESVEDČENIE, A2 ÚSPECH; z B iba praktická sonda bez rozhovoru — čakanie na vedúceho pochopené, čas o hodinu inak |

## 5. Záverečné technické zhodnotenie

- **Čo sa dá naozaj dodať a predviesť:** HTTP API s piatimi operáciami
  (OP-01–OP-05) nad PostgreSQL, verzia 0.4.1, reprodukovateľný wheel
  (rovnaký hash v C10 aj 2026-12-06). Dôkazy: celá kontrola
  `scripts/ci_check.sh` (časť 2), CI na GitHube, test cases cez HTTP so
  stavom čítaným z databázy (C08, C09), prevádzkové situácie (C10), meranie
  súbehu (I-02).
- **Najdôležitejšie rozhodnutie a jeho cena:** **ADR-01** — BR-02 vynucuje
  jediný vlastník v aplikácii pod zámkom nad riadkom prístroja, nie
  `EXCLUDE` constraint v databáze. Cena: potvrdenia toho istého prístroja sa
  serializujú (zmerané v I-02: p95 276 ms pri 50 súbežných, hranica 1 s,
  ADR-01 sa neotvára) a zápis mimo aplikácie invariant obíde.
- **Čo je neúplné, zlyhalo alebo nie je overené:** I-01 — schvaľovanie nie je
  použiteľné end-to-end bez oznámení a čítacej operácie (vedúci sa o žiadosti
  nedozvie, žiadosť po 48 h prepadne — R-07); I-04 — `/health` nehlási
  výpadok databázy; R-08 — dotaz na prekryv bez indexu; bez prihlasovania
  (BR-06); lehota 48 h cez víkend (`CA-1`); **C12 Z-1** — nový používateľ
  zadá čas so `Z` a potvrdí iný termín, než chce, bez toho, aby to zistil;
  validácia mala jedného účastníka (evidence *C12*, obmedzenia).
- **Rozhodnutie o vydaní:** **CONDITIONAL** —
  pre rozsah „HTTP API pre integrujúceho vývojára, päť operácií": funkčné
  a overené testami, mutáciami, test cases cez HTTP a prevádzkou (časti 2
  a 3). Podmienky sú obmedzenia vyššie, najmä I-01, I-04 a Z-1 z C12: pre
  používateľa bez znalosti zápisu času nie je `/docs` bezpečné rozhranie —
  klient (portál) musí čas posielať s pásmom. Nadväzuje na RC 0.4.0
  `c09-release` (CONDITIONAL).
