# C12 — výpisy stavu a požiadavky účastníka

Dôkaz k časti *C12* v [evidence-and-evolution.md](evidence-and-evolution.md).
Sedenie 2026-12-06, commit `d8ff101` (vetva PR #21), kód `ea55a6f` (0.4.1), čistá databáza
a `scripts/c11_seed.py reset` pred sedením. Výpisy sú výstup
`c11_seed.py stav` (SQL novým spojením, iba čítanie) a `GET availability`,
spustené z terminálu tímu hneď po hlásení účastníka. Účastník ich nevidel.

## Požiadavky na API počas sedenia (log aplikácie, v poradí)

Log `uvicorn` bez časov; vynechané načítanie `/docs`, `openapi.json`
a ikon. **P1** = účastník, **tím** = kontrola stavu po úlohe.

| # | Kto | Požiadavka | Výsledok |
| - | --- | ---------- | -------- |
| 1 | P1 (A1) | `POST /reservations` | `201` |
| 2 | P1 (A1) | `POST /reservations` | `201` |
| 3 | P1 (A1) | `GET /instruments/…a0001/availability?starts_at=2027-01-11&ends_at=2027-01-11` | `422` |
| 4 | P1 (A1) | to isté znova | `422` |
| 5 | P1 (A1) | `POST /reservations/d3b710dd…/confirm` | `200` |
| 6 | P1 (A2) | `POST /reservations/c1100000-…-0000000d0001/cancel` | `200` |
| 7 | tím | `GET …a0003/availability` po 11. 1. 14:00–15:00 `+01:00` | `200` |
| 8 | tím | `GET …a0001/availability` po 11. 1. 10:00–11:00 `+01:00` | `200` |
| 9 | P1 (B) | `POST /reservations` | `201` |
| 10 | P1 (B) | `POST /reservations/a037a373…/confirm` | `200` |
| 11 | P1 (B) | `POST /reservations/a037a373…/approve` (vlastné ID) | `403` |
| 12 | tím | `GET …a0002/availability` ut 12. 1. 9:00–10:00 `+01:00` | `200` |

## Po úlohe A1 (23:28:49)

```text
stav k 06.12.2026 23:28:49 (cas laboratoria), SQL novym spojenim, iba citanie

  43e29f0a-b424-45e0-82d0-5c5117b95110
    pristroj:  Mikroskop Olympus BX53
    vlastnik:  Student - ucastnik
    interval:  Mon 11.01.2027 11:00 (10:00Z) - 12:00
    stav:      DRAFT
    termin rozhodnutia: -
    vytvorena: Sun 06.12.2026 23:24 (22:24Z)

  d3b710dd-01c4-4f4a-82c4-2349e23f0719
    pristroj:  Mikroskop Olympus BX53
    vlastnik:  Student - ucastnik
    interval:  Mon 11.01.2027 11:00 (10:00Z) - 12:00
    stav:      CONFIRMED
    termin rozhodnutia: -
    vytvorena: Sun 06.12.2026 23:24 (22:24Z)

  c1100000-0000-0000-0000-0000000d0001 (seed)
    pristroj:  Centrifuga Eppendorf 5810
    vlastnik:  Student - ucastnik
    interval:  Mon 11.01.2027 14:00 (13:00Z) - 15:00
    stav:      CONFIRMED
    termin rozhodnutia: -
    vytvorena: Sun 06.12.2026 23:01 (22:01Z)

  c1100000-0000-0000-0000-0000000d0002 (seed)
    pristroj:  Mikroskop Olympus BX53
    vlastnik:  Iny student
    interval:  Thu 14.01.2027 10:00 (09:00Z) - 11:00
    stav:      CONFIRMED
    termin rozhodnutia: -
    vytvorena: Sun 06.12.2026 23:01 (22:01Z)

BR-02 (blokujuce prekryvy na pristrojoch C11): ziadny
```

## Po úlohe A2 (23:30:29)

```text
stav k 06.12.2026 23:30:29 (cas laboratoria), SQL novym spojenim, iba citanie

  43e29f0a-b424-45e0-82d0-5c5117b95110
    pristroj:  Mikroskop Olympus BX53
    vlastnik:  Student - ucastnik
    interval:  Mon 11.01.2027 11:00 (10:00Z) - 12:00
    stav:      DRAFT
    termin rozhodnutia: -
    vytvorena: Sun 06.12.2026 23:24 (22:24Z)

  d3b710dd-01c4-4f4a-82c4-2349e23f0719
    pristroj:  Mikroskop Olympus BX53
    vlastnik:  Student - ucastnik
    interval:  Mon 11.01.2027 11:00 (10:00Z) - 12:00
    stav:      CONFIRMED
    termin rozhodnutia: -
    vytvorena: Sun 06.12.2026 23:24 (22:24Z)

  c1100000-0000-0000-0000-0000000d0001 (seed)
    pristroj:  Centrifuga Eppendorf 5810
    vlastnik:  Student - ucastnik
    interval:  Mon 11.01.2027 14:00 (13:00Z) - 15:00
    stav:      CANCELLED
    termin rozhodnutia: -
    vytvorena: Sun 06.12.2026 23:01 (22:01Z)

  c1100000-0000-0000-0000-0000000d0002 (seed)
    pristroj:  Mikroskop Olympus BX53
    vlastnik:  Iny student
    interval:  Thu 14.01.2027 10:00 (09:00Z) - 11:00
    stav:      CONFIRMED
    termin rozhodnutia: -
    vytvorena: Sun 06.12.2026 23:01 (22:01Z)

BR-02 (blokujuce prekryvy na pristrojoch C11): ziadny

dostupnost centrifugy po 11. 1. 2027 14:00-15:00:
{"instrument_id":"c1100000-0000-0000-0000-0000000a0003","starts_at":"2027-01-11T14:00:00+01:00","ends_at":"2027-01-11T15:00:00+01:00","status":"AVAILABLE","reason":null,"conflicting_reservation_ids":[]}
dostupnost mikroskopu po 11. 1. 2027 10:00-11:00 (zadanie A1):
{"instrument_id":"c1100000-0000-0000-0000-0000000a0001","starts_at":"2027-01-11T10:00:00+01:00","ends_at":"2027-01-11T11:00:00+01:00","status":"AVAILABLE","reason":null,"conflicting_reservation_ids":[]}
commit: d8ff101
```

## Po úlohe B (23:35:41)

```text
stav k 06.12.2026 23:35:41 (cas laboratoria), SQL novym spojenim, iba citanie

  43e29f0a-b424-45e0-82d0-5c5117b95110
    pristroj:  Mikroskop Olympus BX53
    vlastnik:  Student - ucastnik
    interval:  Mon 11.01.2027 11:00 (10:00Z) - 12:00
    stav:      DRAFT
    termin rozhodnutia: -
    vytvorena: Sun 06.12.2026 23:24 (22:24Z)

  d3b710dd-01c4-4f4a-82c4-2349e23f0719
    pristroj:  Mikroskop Olympus BX53
    vlastnik:  Student - ucastnik
    interval:  Mon 11.01.2027 11:00 (10:00Z) - 12:00
    stav:      CONFIRMED
    termin rozhodnutia: -
    vytvorena: Sun 06.12.2026 23:24 (22:24Z)

  c1100000-0000-0000-0000-0000000d0001 (seed)
    pristroj:  Centrifuga Eppendorf 5810
    vlastnik:  Student - ucastnik
    interval:  Mon 11.01.2027 14:00 (13:00Z) - 15:00
    stav:      CANCELLED
    termin rozhodnutia: -
    vytvorena: Sun 06.12.2026 23:01 (22:01Z)

  a037a373-324e-42d0-aeb4-5444b8cc5f22
    pristroj:  Spektrometer Bruker Alpha II
    vlastnik:  Student - ucastnik
    interval:  Tue 12.01.2027 10:00 (09:00Z) - 11:00
    stav:      PENDING_APPROVAL
    termin rozhodnutia: Tue 08.12.2026 23:32 (22:32Z)
    vytvorena: Sun 06.12.2026 23:32 (22:32Z)

  c1100000-0000-0000-0000-0000000d0002 (seed)
    pristroj:  Mikroskop Olympus BX53
    vlastnik:  Iny student
    interval:  Thu 14.01.2027 10:00 (09:00Z) - 11:00
    stav:      CONFIRMED
    termin rozhodnutia: -
    vytvorena: Sun 06.12.2026 23:01 (22:01Z)

BR-02 (blokujuce prekryvy na pristrojoch C11): ziadny

dostupnost spektrometra ut 12. 1. 2027 9:00-10:00:
{"instrument_id":"c1100000-0000-0000-0000-0000000a0002","starts_at":"2027-01-12T09:00:00+01:00","ends_at":"2027-01-12T10:00:00+01:00","status":"AVAILABLE","reason":null,"conflicting_reservation_ids":[]}
commit: d8ff101
```
