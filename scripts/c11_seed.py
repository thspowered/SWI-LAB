"""C11 - testovacie data, reset a overenie skutocneho stavu pre validaciu A-D.

Plan validacie je v docs/evidence-and-evolution.md, cast C11. Karty pre
ucastnika su v docs/c11-karty-ucastnika.md. Tento skript je INTERNY - patri
timu, ucastnik ho nedostane (obsahuje ocakavany pociatocny stav).

Prikazy:
    python scripts/c11_seed.py reset          # pred kazdym ucastnikom a metodou
    python scripts/c11_seed.py stav           # skutocny stav rezervacii C11
    python scripts/c11_seed.py stav --id UUID # jedna rezervacia podrobne

reset:
  - zmaze IBA data C11 (pristroje, pouzivatelia, certifikaty a vsetky
    rezervacie na tychto pristrojoch alebo tychto pouzivatelov) a vlozi ich
    znova s pevnymi ID; ostatne data v databaze nechava,
  - na konci overi, ze pociatocny stav zodpoveda planu (navratovy kod 1, ak nie).
stav:
  - cita SQL NOVYM spojenim, iba citanie - neodpoved, ktoru videl ucastnik,
  - casy vypisuje v case laboratoria (Europe/Prague) aj v UTC,
  - kontroluje BR-02 rovnakym dotazom ako C08 a C10.

Tabulky vytvara aplikacia pri starte (create_all, ADR-02) - aplikacia musi
aspon raz nabehnut skor nez reset. Pozor: pytest nad tou istou databazou
(port 5433) tabulky zmaze - pocas sedenia s ucastnikom ho nespustat.

Databaza: rovnaka ako aplikacia - DATABASE_URL z prostredia, inak z .env,
inak z .env.example. Z bezpecnosti iba lokalna databaza (localhost / 127.0.0.1).

Skript neimportuje balik swilab - rovnako ako c08_baseline_tc.py a c10_provoz.py.
"""

import argparse
import os
import pathlib
import sys
import uuid
from datetime import UTC, datetime
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

import psycopg

REPO = pathlib.Path(__file__).resolve().parent.parent
LAB = ZoneInfo("Europe/Prague")


def _database_url() -> str:
    """Ta ista databaza ako aplikacia: DATABASE_URL z prostredia, potom .env
    (ten cita aj aplikacia, swilab/config.py), az potom .env.example.
    Keby skript cital iny subor nez aplikacia, readback by pri odlisnom .env
    ukazoval stav inej databazy, nez do ktorej pise ucastnik."""
    url = os.environ.get("DATABASE_URL")
    for name in (".env", ".env.example"):
        path = REPO / name
        if url or not path.exists():
            continue
        for line in path.read_text().splitlines():
            if line.startswith("DATABASE_URL="):
                url = line.split("=", 1)[1].strip().strip("\"'")
    if not url:
        sys.exit("DATABASE_URL nie je nastavena v prostredi, v .env ani v .env.example")
    url = url.replace("postgresql+psycopg://", "postgresql://")
    if urlsplit(url).hostname not in ("localhost", "127.0.0.1"):
        sys.exit(f"z bezpecnosti iba lokalna databaza, nie {urlsplit(url).hostname}")
    return url


DATABASE_URL = _database_url()


def _id(kind: str, number: int) -> uuid.UUID:
    """Citatelne pevne ID: c1100000-...-0000000<druh><cislo>."""
    return uuid.UUID(f"c1100000-0000-0000-0000-0000000{kind}{number:04d}")


def lab(day: int, hour: int) -> datetime:
    """Cas laboratoria v januari 2027 (SEC, UTC+01:00)."""
    return datetime(2027, 1, day, hour, 0, tzinfo=LAB)


# --- pevne data C11 (zhodne s tabulkou v evidence, cast C11) -----------------

MIKROSKOP = _id("a", 1)
SPEKTROMETER = _id("a", 2)
CENTRIFUGA = _id("a", 3)
INSTRUMENTS = [
    # id, nazov, kategoria, miestnost, schvalovanie
    (MIKROSKOP, "Mikroskop Olympus BX53", "MICROSCOPE", "B2.10", False),
    (SPEKTROMETER, "Spektrometer Bruker Alpha II", "SPECTROMETER", "B2.14", True),
    (CENTRIFUGA, "Centrifuga Eppendorf 5810", "CENTRIFUGE", "B2.12", False),
]

UCASTNIK = _id("b", 1)
INY_STUDENT = _id("b", 2)
VEDUCI = _id("b", 3)
USERS = [
    (UCASTNIK, "Student - ucastnik", "c11-ucastnik@swilab.test", "STUDENT"),
    (INY_STUDENT, "Iny student", "c11-iny-student@swilab.test", "STUDENT"),
    (VEDUCI, "Veduci laboratoria", "c11-veduci@swilab.test", "SUPERVISOR"),
]
CERTIFIED = [UCASTNIK, INY_STUDENT]
CATEGORIES = ["MICROSCOPE", "SPECTROMETER", "CENTRIFUGE"]
CERT_VALID_UNTIL = datetime(2027, 6, 30, tzinfo=UTC)

#: A2: potvrdena rezervacia ucastnika, ktoru ma zrusit.
R_A2 = _id("d", 1)
#: D: obsadeny termin, na ktory ucastnik v pribehu narazi.
R_D = _id("d", 2)
SEEDED = [
    # id, pristroj, vlastnik, zaciatok, koniec, stav
    (R_A2, CENTRIFUGA, UCASTNIK, lab(11, 14), lab(11, 15), "CONFIRMED"),
    (R_D, MIKROSKOP, INY_STUDENT, lab(14, 10), lab(14, 11), "CONFIRMED"),
]

C11_INSTRUMENTS = [row[0] for row in INSTRUMENTS]
C11_USERS = [row[0] for row in USERS]
NAMES = {row[0]: row[1] for row in INSTRUMENTS} | {row[0]: row[1] for row in USERS}

#: BR-02 a BR-08 (v0.4) do SQL - ten isty dotaz ako C08 a C10, na pristrojoch C11.
BLOCKING_OVERLAP_PAIRS = """
    SELECT a.id, b.id
    FROM reservations a
    JOIN reservations b
      ON a.instrument_id = b.instrument_id AND a.id < b.id
    WHERE a.instrument_id = ANY(%s)
      AND a.starts_at < b.ends_at AND b.starts_at < a.ends_at
      AND (a.state = 'CONFIRMED'
           OR (a.state = 'PENDING_APPROVAL'
               AND a.decision_deadline > now() AND a.starts_at > now()))
      AND (b.state = 'CONFIRMED'
           OR (b.state = 'PENDING_APPROVAL'
               AND b.decision_deadline > now() AND b.starts_at > now()))
"""


def connect() -> psycopg.Connection:
    try:
        conn = psycopg.connect(DATABASE_URL, connect_timeout=5)
    except psycopg.OperationalError as exc:
        sys.exit(f"databaza nebezi ({exc.__class__.__name__}): docker compose up -d --wait db")
    conn.execute("SET TIME ZONE 'UTC'")
    return conn


def require_schema(conn: psycopg.Connection) -> None:
    tables = {row[0] for row in conn.execute(
        "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'"
    )}
    missing = {"instruments", "users", "certifications", "reservations"} - tables
    if missing:
        sys.exit(f"chybaju tabulky {sorted(missing)} - najprv raz spusti aplikaciu "
                 "(uvicorn swilab.main:app), ta ich vytvori")


# --- reset ---------------------------------------------------------------------


def reset() -> int:
    with connect() as conn:
        require_schema(conn)
        with conn.transaction():
            conn.execute(
                "DELETE FROM reservations WHERE instrument_id = ANY(%s) OR user_id = ANY(%s)",
                (C11_INSTRUMENTS, C11_USERS),
            )
            conn.execute("DELETE FROM certifications WHERE user_id = ANY(%s)", (C11_USERS,))
            conn.execute("DELETE FROM users WHERE id = ANY(%s)", (C11_USERS,))
            conn.execute("DELETE FROM instruments WHERE id = ANY(%s)", (C11_INSTRUMENTS,))
            with conn.cursor() as cur:
                cur.executemany(
                    "INSERT INTO instruments (id, name, category, location, is_active, "
                    "requires_approval) VALUES (%s, %s, %s, %s, true, %s)",
                    INSTRUMENTS,
                )
                cur.executemany(
                    "INSERT INTO users (id, full_name, email, role) VALUES (%s, %s, %s, %s)",
                    USERS,
                )
                cur.executemany(
                    "INSERT INTO certifications (id, user_id, category, valid_until) "
                    "VALUES (gen_random_uuid(), %s, %s, %s)",
                    [(u, c, CERT_VALID_UNTIL) for u in CERTIFIED for c in CATEGORIES],
                )
                cur.executemany(
                    "INSERT INTO reservations (id, instrument_id, user_id, starts_at, ends_at, "
                    "state, created_at) VALUES (%s, %s, %s, %s, %s, %s, now())",
                    SEEDED,
                )
    print("reset: data C11 vlozene znova (ostatne data v databaze nezmenene)\n")
    rows = show()
    expected = {(r[0], r[1], r[2], r[3], r[4], r[5]) for r in SEEDED}
    actual = {(r[0], r[1], r[2], r[3], r[4], r[5]) for r in rows}
    if actual == expected:
        print("\nPOCIATOCNY STAV OK - zodpoveda planu C11")
        return 0
    print("\nPOCIATOCNY STAV NESEDI s planom C11 - nepouzivat, zistit pricinu")
    return 1


# --- stav ----------------------------------------------------------------------


def fmt(value: datetime | None) -> str:
    if value is None:
        return "-"
    local = value.astimezone(LAB)
    return f"{local:%a %d.%m.%Y %H:%M} ({value.astimezone(UTC):%H:%MZ})"


def show(reservation_id: uuid.UUID | None = None) -> list[tuple]:
    with connect() as conn:
        require_schema(conn)
        if reservation_id is not None:
            rows = conn.execute(
                "SELECT id, instrument_id, user_id, starts_at, ends_at, state::text, "
                "decision_deadline, created_at FROM reservations WHERE id = %s",
                (reservation_id,),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT id, instrument_id, user_id, starts_at, ends_at, state::text, "
                "decision_deadline, created_at FROM reservations "
                "WHERE instrument_id = ANY(%s) OR user_id = ANY(%s) "
                "ORDER BY starts_at, created_at",
                (C11_INSTRUMENTS, C11_USERS),
            ).fetchall()
        pairs = conn.execute(BLOCKING_OVERLAP_PAIRS, (C11_INSTRUMENTS,)).fetchall()

    print(f"stav k {datetime.now(LAB):%d.%m.%Y %H:%M:%S} (cas laboratoria), "
          f"SQL novym spojenim, iba citanie")
    if not rows:
        print("  ziadna rezervacia" + (f" s id {reservation_id}" if reservation_id else " C11"))
    seeded = {r[0] for r in SEEDED}
    for rid, inst, user, start, end, state, deadline, created in rows:
        tag = " (seed)" if rid in seeded else ""
        print(f"\n  {rid}{tag}")
        print(f"    pristroj:  {NAMES.get(inst, inst)}")
        print(f"    vlastnik:  {NAMES.get(user, user)}")
        print(f"    interval:  {fmt(start)} - {end.astimezone(LAB):%H:%M}")
        print(f"    stav:      {state}")
        print(f"    termin rozhodnutia: {fmt(deadline)}")
        print(f"    vytvorena: {fmt(created)}")
    print(f"\nBR-02 (blokujuce prekryvy na pristrojoch C11): "
          f"{'ziadny' if not pairs else pairs}")
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="C11 - testovacie data a stav")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("reset", help="vratit data C11 do pociatocneho stavu")
    stav = sub.add_parser("stav", help="skutocny stav rezervacii C11")
    stav.add_argument("--id", type=uuid.UUID, help="iba jedna rezervacia")
    args = parser.parse_args()
    if args.command == "reset":
        return reset()
    show(args.id)
    return 0


if __name__ == "__main__":
    sys.exit(main())
