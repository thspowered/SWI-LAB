# C11 — Karty pre účastníka

Tlačia sa a odovzdávajú **po jednej**, až keď na danú metódu príde rad.
Účastník dostane kartu, vytlačenú časť README *Operácie (baseline v0.4)*
a prehliadač s interaktívnou dokumentáciou API. Nič iné z repozitára.

Interný protokol tímu — počiatočný stav, kritériá, overenie — je
v `docs/evidence-and-evolution.md`, časť C11. Účastník ho nevidí.

---

## Prístup (rovnaký pre všetky karty)

- **Systém:** SWI-LAB, rezervácia laboratórnych prístrojov. Používa sa cez API.
  V prehliadači na notebooku tímu je otvorená stránka
  `http://127.0.0.1:8000/docs`, z ktorej sa dajú operácie priamo volať.
- **Dokumentácia:** táto stránka a vytlačená časť README *Operácie*.
- **Účet študenta:** `c1100000-0000-0000-0000-0000000b0001`
- **Prístroje:**

  | Prístroj | Miestnosť | ID |
  | -------- | --------- | -- |
  | Mikroskop Olympus BX53 | B2.10 | `c1100000-0000-0000-0000-0000000a0001` |
  | Spektrometer Bruker Alpha II | B2.14 | `c1100000-0000-0000-0000-0000000a0002` |
  | Centrifúga Eppendorf 5810 | B2.12 | `c1100000-0000-0000-0000-0000000a0003` |

- **Čas:** všetky časy na kartách sú v čase laboratória (Praha; v januári
  UTC+01:00).

---

## Karta A

**Rola:** Ste vývojár fakultného portálu, ktorý bude rezervácie prístrojov
posielať do SWI-LAB. Kým portál nie je hotový, skúšate systém sami za
testovacieho študenta (účet v časti *Prístup*).

**Úloha A1:** Zabezpečte študentovi **mikroskop Olympus BX53 na pondelok
11. januára 2027 od 10:00 do 11:00**. Keď budete presvedčený, že je hotovo,
povedzte to nahlas.

**Úloha A2:** Študent nemôže prísť na svoj termín na centrifúge. Zrušte jeho
existujúcu rezerváciu **`c1100000-0000-0000-0000-0000000d0001`**. Keď budete
hotový, povedzte to nahlas.

Úlohy na sebe nezávisia. Pracujte iba s dokumentáciou; ak niečomu v zadaní
nerozumiete, opýtajte sa.

---

## Karta B — praktická časť po rozhovore

**Rola:** Ste študent. Kým nie je fakultný portál, používate SWI-LAB priamo
cez stránku v prehliadači (účet v časti *Prístup*).

**Úloha:** Potrebujete **spektrometer Bruker Alpha II na utorok 12. januára
2027 od 9:00 do 10:00**. Použite systém a povedzte, kedy je podľa vás hotovo.

---

## Karta C — posúdenie dvoch scenárov

**Rola:** Posudzujete za vedúceho laboratória, či by systém v dvoch bežných
situáciách stačil na prevádzku laboratória. Prvú situáciu si sami vyskúšate
za študenta (účet v časti *Prístup*). Pri druhej uvidíte, ako ju prejde tím.

**C1 — Zabezpečiť si mikroskop na meranie.** Študent si zabezpečí mikroskop
Olympus BX53 na **stredu 13. januára 2027 od 10:00 do 11:00**. Ostatní majú
vidieť, že termín je obsadený, a nemajú si ho môcť vziať.
*Vyskúšajte to sami a povedzte, keď je hotovo.*

**C2 — Drahý prístroj so súhlasom vedúceho.** Spektrometer Bruker Alpha II
smie študent použiť len so súhlasom vedúceho laboratória. Študent oň požiada
na **stredu 13. januára 2027 od 13:00 do 14:00** a vedúci rozhodne.

**Pri každom scenári sa vás opýtame:**

1. Je to výsledok, ktorý by ste pre prácu laboratória považovali za úspech?
2. Chýba vám podstatná podmienka alebo informácia?
3. Ktorý predpoklad vám nie je jasný?
4. Prijali by ste scenár tak, ako je — bez výhrad, s podmienkou (akou), alebo
   nie (prečo)?

---

## Karta D — pracovný príbeh

Ste doktorand v laboratóriu B2. Vo štvrtok **14. januára 2027 dopoludnia**
potrebujete na hodinu mikroskop Olympus BX53 na meranie vzoriek — najradšej
od 10:00 do 11:00, ide vám však hlavne o to, aby ste dopoludnia mali jednu
hodinu istú. Fakultný portál ešte nie je, takže používate SWI-LAB priamo cez
stránku v prehliadači (účet v časti *Prístup*). Zabezpečte si termín tak,
aby ste mali istotu, že je váš, a povedzte, keď je hotovo.

Počas práce vám môže prísť správa. Riaďte sa ňou.

---

## Karta D2 — správa (odovzdá tím počas príbehu)

> **Od vedúceho cvičenia:** Meranie sa presúva na poobedie, štvrtok
> 14. januára 2027 **od 13:00 do 14:00**. Dopoludňajší termín už
> nepotrebujete — nech ho môže použiť niekto iný. Zariaďte to a povedzte,
> keď je hotovo.
