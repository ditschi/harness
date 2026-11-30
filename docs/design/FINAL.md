> **Note (English):** This is the original German design document, copied unchanged except for redactions.
> Personal data (own usage/cost figures, private repository names) is replaced with `[redacted]`.
> For an English summary see [OVERVIEW.md](OVERVIEW.md); deviations decided later are listed there.
> Section references like `efficiency/jury/FINAL.md` point to [EFFICIENCY.md](EFFICIENCY.md).

# Jury-Ergebnis: Framework für AI-gestützte Projektentwicklung

Stand 2026-11-30 · **Version 6 – Effizienz-Nachtrag, Jury-Konsens (siehe efficiency/jury/FINAL.md)** · Basis: Version 5 (final, Gegencheck Qualität bestanden)

**Gemittelte Punkte** (Details §1): **X 7,71 · Y 7,94 · Z 7,87** von 10. Das Ergebnis ist ein Best-of aus allen drei Vorschlägen.

**Grundlage:**
- die Vorschläge der Teams X, Y und Z
- die Verdicts der drei Juror:innen: Pragmatik (Vorsitz), Qualität, Wartbarkeit & Einstieg
- der Faktencheck zu OpenRouter und EU-Hosting
- das Critical Review

Das Dokument ist eigenständig verständlich. Fachbegriffe sind beim ersten Auftreten kurz erklärt und zusätzlich im **Glossar (Anhang A)** gesammelt. Quellen stehen in **Anhang B** als [Q1], [Q2] ….

---

## 0. Kurzfassung

**Die Idee:** Eine Regel gilt erst, wenn eine Maschine sie prüft. Agents arbeiten in einem Grundgerüst, das Prüfskripte („Gates“) bewachen. Lange Anweisungstexte allein halten keinen Agent im Harness.

**Ablauf:**
1. Idee kurz erfragen.
2. Specs aus konkreten Beispielen schreiben. Du nimmst sie per Befehl ab (signiert).
3. Rote Tests schreiben. Du sperrst sie per Befehl, danach darf sie der Agent nicht mehr unbemerkt ändern.
4. Code schreiben.
5. Gate grün → archivieren.
6. Der Agent pusht seinen Branch, damit CI früh läuft. **Du** bringst ihn mit `harness merge` (Berührung) nach `main`.

In der Stufe **Voll** kommen vorher dazu: Architektur aus erprobten Standard-Bauplänen und ein „Walking Skeleton“, also ein dünner, echter Durchstich durch alle Schichten.

**Zwei Projektstufen:**
- **Lite** ist der Default für Wochenendprojekte (konkret in §2.1).
- **Voll** ist für alles, was lange lebt oder Hardware bzw. Homelab-Kerninfrastruktur betrifft.

Das Kernversprechen gilt in beiden Stufen, **sofern dein Freigabe-Schlüssel eine Berührung oder Bestätigung verlangt** (FIDO2, oder `ssh-add -c` mit passphrase-geschützter Schlüsseldatei) **und das Repo serverseitig geschützt ist** (GitHub-Ruleset; einmalige Einrichtung, §4.2):
- **Die Grenze heißt „nach `main` bringen“, nicht „pushen“.** Der Agent darf eigene Branches (`agent/*`) pushen, damit CI früh läuft. `main`, Tags, Force-Push und Löschen verbietet ein Ruleset auf dem Server. Nach `main` kommt nur, was du per `harness merge` mit Berührung freigibst. Rulesets sind für öffentliche Repos kostenlos; private Repos brauchen GitHub Pro oder Forgejo, sonst gilt der Fallback „Agent pusht nicht“.
- Jeder Agent-Commit ist mit einem eigenen **Agent-Schlüssel** signiert und trägt Session-Trailer. „Von einem Agent erstellt“ ist damit nachweisbar.
- Abnahmen und Testsperren sind **mit diesem Schlüssel signiert und liegen im Repo**. Ohne deine Berührung kann der Agent sie nicht fälschen, und `harness merge` wie CI prüfen die Signaturen, auf jedem Rechner.
- Jede Änderung an Specs, gesperrten Tests, Gate-Konfiguration oder Workflows fällt dir beim Merge auf. Workflows auf Agent-Branches bekommen keine Secrets.
- Verbindlich prüft `harness merge` aus deiner Shell. CI ist die zweite Instanz: Der Agent *kann* den CI-Workflow ändern, aber **nicht unbemerkt**.
- **Nicht abgedeckt:** andere Wege zum Git-Server (schreibende MCP-Server, angemeldeter Browser, HTTPS-Tokens). Dagegen hilft nur, dem Agent keine schreibenden Zugänge zu geben (§4.2).

| Frage | Antwort der Jury (einstimmig) |
|---|---|
| **OpenSpec behalten?** | **Kombinieren.** Wir behalten das OpenSpec-Format und den Change-Ablauf. Darüber kommt ein schmales Overlay: Jedes Szenario bekommt eine feste ID und genau eine Prüfmethode. Die Beispiel-Tabellen werden zu Testdaten. Das Gate `spec_trace` ist nur dann grün, wenn jedes abgenommene Szenario in *diesem* CI-Lauf einen grünen Nachweis hat und sich sein Text seit deiner Abnahme nicht geändert hat. Wir forken kein OpenSpec-Schema, die OpenSpec-CLI ist optional. |
| **Claude Code + Opus?** | **Ja, als Hauptwerkzeug.** **Opus `medium` plant, schreibt die Gate-Tests und setzt um. Gespart wird über kleine Kontexte und billige Subagents** (Sonnet per Default, Suche auf Haiku); Sonnet als Ausführer nur im Experiment und nur mit Tests von Opus (§2.5, §6.1). Der Kern im Repo ist werkzeugneutral. Codex CLI oder OpenCode können einspringen, dann wechselt nur die dünne Werkzeug-Schicht. |
| **Budget?** | **Claude Max behalten.** Dazu Pay-per-Use für ein Review durch ein zweites Modell und für die EU-Spur. **Einheitlich brutto: ≈ 113–130 €/Monat** (Max allein 107,10 € brutto). Zahlst du tatsächlich [redacted] (z.B. netto), sind es etwa 16 % weniger. Zuerst Kontext-Deckel, Hinweis-Hook und Subagent-Default (§12, Abend 0), dann 4–8 Wochen messen (Maßstab: $ je Commit bzw. Change). Testmonat Pro + ChatGPT Plus (≈ 45 € brutto) nur, wenn die Wochenspitze < 10 % **und** die Sessionspitze < 20 % liegt. |
| **Datenschutz-Spur?** | **Ja, gestuft:** <br>• *öffentlich*: Normalwerkzeug <br>• *privat*: Mistral oder Scaleway direkt; für Claude-Qualität Claude Code über **AWS Bedrock EU** <br>• *geheim*: gar nicht oder nur lokal <br>Private Daten liegen nie im Repo, eine Sandbox-Lesesperre hält den Coding-Agent fern (hart erst mit den optionalen managed settings). **OpenRouter:** Zero Data Retention (der Anbieter speichert nichts) und Provider-Filter gibt es auf allen Plänen. EU-Routing gibt es nur im Business-Tarif (8 % Gebühr, self-serve). Business bleibt eine Option, kein Standard. |

**Aufwand:**
- **Lite:** realistisch **10–17 Abende**. Ein echtes Projekt läuft ab dem ersten Abend parallel mit (§12).
- **Voll:** weitere 10–15 Abende, verteilt über echte Projekte.

Gebaut wird erst, was ein echtes Projekt zum zweiten Mal gebraucht hätte. **Los geht es mit §12.**

---

## 1. Punkte und warum Best-of statt Sieger

| | Gewicht | Pragmatik X / Y / Z | Qualität X / Y / Z | Wartbarkeit X / Y / Z | **Mittel X / Y / Z** |
|---|---|---|---|---|---|
| K1 Testbarkeit der Specs | 20 % | 7 / 7 / 9 | 7 / 7 / 9 | 8 / 7 / 9 | 7,3 / 7,0 / **9,0** |
| K2 Workflow | 15 % | 8 / 9 / 8 | 8 / 9 / 8 | 8 / 8 / 7 | 8,0 / **8,7** / 7,7 |
| K3 Harness + Durchsetzung | 15 % | 9 / 8 / 8 | 9 / 8 / 8 | 9 / 8 / 7 | **9,0** / 8,0 / 7,7 |
| K4 Werkzeugneutralität | 10 % | 8 / 8 / 7 | 8 / 9 / 8 | 8 / 8 / 7 | 8,0 / **8,3** / 7,3 |
| K5 Budget & Datenschutz | 10 % | 7 / 9 / 7 | 8 / 9 / 7 | 8 / 9 / 7 | 7,7 / **9,0** / 7,0 |
| K6 Einfachheit | 15 % | 7 / 6 / 9 | 6 / 7 / 8 | 6 / 7 / 8 | 6,3 / 6,7 / **8,3** |
| K7 Pflegbarkeit | 10 % | 8 / 9 / 7 | 8 / 8 / 7 | 8 / 9 / 8 | 8,0 / **8,7** / 7,3 |
| K8 Fundiertheit | 4 % | 8 / 9 / 7 | 7 / 9 / 7 | 8 / 8 / 7 | 7,7 / **8,7** / 7,0 |
| K9 Migration | 1 % | 7 / 9 / 8 | 7 / 9 / 7 | 7 / 9 / 7 | 7,0 / **9,0** / 7,3 |
| **Gewichtete Summe** | | 7,69 / 7,90 / 8,01 | 7,60 / 8,05 / 7,95 | 7,84 / 7,86 / 7,65 | **7,71 / 7,94 / 7,87** |

Die Summen liegen innerhalb von 0,25 Punkten, und jede Juror:in hatte einen anderen Spitzenreiter. Einig sind sich alle drei aber darin, wer in welchem Bereich am besten ist:
- **Z:** Spec-Mechanik und leichter Einstieg
- **X:** Grundgerüst und ehrliches Durchsetzungsmodell
- **Y:** Workflow, Budget und Datenschutz sowie Pflege. Y stützt sich auf eine Auswertung deiner bisherigen Sitzungen.

Ein Sieger 1:1 würde zwei dieser Stärken verschenken.

---

## 2. Workflow: Idee → Plan → Grundgerüst → Agent-Arbeit

### 2.1 Lite konkret (der Default)

**Dateien im Projekt:**

```
AGENTS.md            managed Kern (≤ 50 Z.) + gerenderte Pack-Blöcke (je ≤ 10) + Projektabschnitt (≤ 20)
CLAUDE.md            eine Zeile: @AGENTS.md
justfile             Befehle (siehe unten), importiert die Pack-Rezepte
mise.toml            pinnt just, uv, gitleaks + Pack-Werkzeuge
.copier-answers.yml  Framework-Version (= harness-Version), Stufe, Packs, Datenklasse
.claude/settings.json            generated von `harness sync` (Hooks, projektbezogene Deny-Regeln)
.agents/skills/{spec,change}/    zwei Skills; .claude/skills ist ein Symlink darauf
.agents/agents/explore.md        Such-Subagent (Haiku, read-only); .claude/agents ist ein Symlink darauf
packs/<pack>/        pack.just, pack.toml (Testpfade, Bericht), examples-Loader
docs/idea.md         kurze Idee (Skill `spec` legt sie beim ersten Mal an)
openspec/specs/  openspec/changes/  openspec/trace.lock
openspec/approvals/  signierte Abnahme- und Sperr-Datensätze (je Change eine TOML-Datei + .sig)
tests/   spikes/   .github/workflows/ci.yml
```

**Außerhalb des Projekts:**
- **`harness`**: eine kleine, versionierte Python-CLI aus deinem Framework-Repo (nur Standardbibliothek). Sie enthält `spec_trace`, die Prüfung geschützter Pfade, Abnahme, Sperre, `push`, Hooks und Generator. Einmal global per Git-URL installiert (§7). Hooks rufen das installierte Programm auf.
- **Einmalige Einrichtung je Rechner und Repo** (`harness setup`, §4.2): Freigabe-Schlüssel mit Berührung/Bestätigung, Agent-Schlüssel je Repo (Deploy-Key für `agent/*`, signiert Agent-Commits), Ruleset per `gh api`, Liste deiner erlaubten Signaturschlüssel in `~/.config/harness/allowed_signers` (dotfiles) und als CI-Variable, Lesesperren in deinen Nutzer-Einstellungen. Root-eigene managed settings sind eine **optionale** Härtung.

**Befehle:**

| Befehl | Wer | Was |
|---|---|---|
| `just setup` | du, einmal je Projekt | mise install, `harness` in Projektversion installieren, `harness sync` |
| `just check` | Agent | Format, Lint, Tests mit JUnit-Bericht, `spec_trace` (Branch-Modus), gitleaks. Schreibt bei Grün den Gate-Stempel. |
| `just accept <change>` | **du** | zeigt den Text-Diff seit der letzten Abnahme und nimmt ab (`--wording` für reine Umformulierungen). Schreibt den Abnahme-Datensatz und **signiert ihn mit deinem Freigabe-Schlüssel** (Berührung). |
| `just lock-tests <change>` | **du** | zeigt die roten Tests (Namen, Fehlschlag-Grund), signiert die Datei-Hashes und erzeugt den Sperr-Commit mit Vermerk `Test-Lock: <change>`. |
| `just push` | Agent | gitleaks, dann Push des eigenen Branches `agent/<change>`; CI läuft. Erlaubt nach der Abnahme und nach `archive`. |
| `just archive <change>` | Agent | nur wenn grün: Gate + alle Szenarien des Changes verifiziert + Sperr-Commit vorhanden + Tasks abgehakt → Delta wandert nach `openspec/specs/` |
| `harness merge <branch>` | **du** | prüft zuerst die Signaturen, führt die Tests frisch aus (ohne Zugriff auf deinen Schlüssel), prüft Trace im main-Modus und geschützte Pfade, listet Agent-Commits und Workflow-Änderungen kurz, merged nach `main` und pusht (Berührung) |
| `harness push` | **du** | nur **Fallback** für Repos ohne Server-Schutz: dieselben Prüfungen, der Agent pusht dort gar nicht |

**Ablauf einer Änderung:**
1. Skill `spec` stellt 3–5 Fragen.
2. Er legt `openspec/changes/<id>/` an (Delta-Spec + `tasks.md` + Change-Art).
3. Du: `just accept <id>`.
4. Opus-Agent (Planer oder Opus-Ausführer): rote Tests schreiben. Ein Sonnet-Ausführer schreibt nie Gate-Tests (§2.5).
5. Du: `just lock-tests <id>` (Tests kurz überfliegen, ~1 Minute).
6. Ausführer (eigene Session, ab ≥ 3 Karten im Worktree; Modell nach §6.1): implementieren, `just check`, `just archive <id>`, `just push`.
7. Du: `harness merge agent/<id>`.

**Was Lite schützt** (mit Freigabe-Schlüssel samt Berührung/Bestätigung und Ruleset):
- Der Agent kann nichts nach `main` oder in Tags bringen (Ruleset auf dem Server).
- Er kann deine Abnahme und deine Testsperre nicht fälschen oder unbemerkt abschwächen.
- Spec-Drift, fehlende, geskippte oder nicht gelaufene Nachweise werden rot.
- Änderungen an Gate-Konfiguration und CI siehst du beim Merge.

**Was Lite ehrlich *nicht* schützt:**
- Architektur-Erosion: Es gibt keine Architekturregeln.
- Leere Alibi-Tests: Das fängt nur dein Blick beim Sperren, Mutation gibt es nicht.
- „Fertig“ ohne Beleg aus der echten Umgebung: kein `prove` bzw. `verify-local`.
- Neues Verhalten, das als `fix:` getarnt durchrutscht. `harness merge` markiert aber mini-Commits mit neuen Tests ohne Szenario-ID.
- Schreibende MCP-Server, angemeldeter Browser, HTTPS-Tokens: nur durch Zugangs-Hygiene (§4.2).
- Ein Secret, das der Agent auf einen Branch eines **öffentlichen** Repos pusht, ist veröffentlicht. gitleaks und GitHub Push Protection fangen bekannte Muster, aber nicht alles.
- **Ohne Freigabe-Schlüssel mit Berührung/Bestätigung oder ohne Ruleset** gilt das Kernversprechen nicht; `harness doctor` sagt es dir.

Den ersten Change solltest du trotzdem als dünnen Ende-zu-Ende-Durchstich schneiden.

### 2.2 Voll: die Differenz zu Lite

Voll ergänzt:
- Skills `idee`, `architektur`, `skeleton`, `atdd`, `prove`, `adr`
- Architekturregeln in `arch/`, ADRs, `contracts/`
- Beleg-Logger `just prove` und `just verify-local` mit Protokoll
- Subagents (`spec-critic`, `test-writer`, `reviewer`), jeder mit explizitem `model:`
- Change-Art „kritisch“ mit Fremdreview und Mutation in CI
- Linter-Grenzen mit Begründungspflicht für Unterdrückungen
- pfadbasierte „kritisch“-Auslöser
- Evidence-Workflow für Hardware
- `gate-probe` beim Walking Skeleton

### 2.3 Phasen

**Rollen:**
- **Mensch:** du.
- **Skill:** eine Anleitung, die der Hauptagent ausführt.
- **Subagent:** ein Agent mit eigenem Kontext.
- **Session (v6):** ein Arbeitsabschnitt mit eigenem Kontext, als Planer oder Ausführer; endet mit Übergabe (§2.5).
- **Werkzeug:** ein deterministisches Skript oder CI.

| Phase | Wer macht was | Artefakte | Gate (Ausgang) | Lite |
|---|---|---|---|---|
| **P0 Idee** | Skill `idee` (Voll) bzw. `spec` (Lite, Kurzform) stellt nummerierte Fragen Q1…Qn mit Empfehlung und Standardantwort. Du antwortest gesammelt („Q3 b, Rest Empfehlung“). | `docs/idea.md`: Problem, Nutzer, 1–3 messbare Erfolgskriterien, Nicht-Ziele, Datenklasse | du bestätigst | Kurzform |
| **P1 Plan** | derselbe Skill | `docs/backlog.md`: Slices in Tracer-Bullet-Reihenfolge (das Riskanteste zuerst); Unklares wird ein Spike | du wählst Slice 1, dann `copier copy` | optional |
| **P1b Spike** | du und Agent frei, ohne Gates | `spikes/<datum>-<thema>/` + 5 Zeilen Fazit; Code wird nie übernommen | – | ja |
| **P2 Architektur** | Skill `architektur` (§4.1) | `docs/architecture.md`, 2–5 ADRs, `arch/`-Regeln, `contracts/` | ADRs accepted; ein absichtlicher Verstoß wurde einmal rot gezeigt | 5 Zeilen im Projektabschnitt von AGENTS.md |
| **P3 Walking Skeleton** | Skill `skeleton` | 1 Szenario Ende-zu-Ende über die echte Schnittstelle, CI, Deploy/Flash; bei HW/Homelab ein `verify-local`-Protokoll | CI grün; `gate-probe` einmal grün (alle eingebauten Verstöße wurden rot) | als erster Change, ohne Skill |
| **P4 Feature-Schleife** | siehe unten | Change-Ordner, Code, Tests | CI grün auf dem Agent-Branch, du mergst | ja |
| **P5 Release** (optional) | du | Tag | `spec_trace --strict`: keine Drafts, keine offenen Fragen | ja |
| **P6 Pflege** | du, quartalsweise | `copier update` (hebt auch die `harness`-Version); Abschaltkandidaten prüfen (§11) | – | ja |

### 2.4 Feature-Schleife und Archivierungs-Reihenfolge (eindeutig)

| # | Schritt | Wer | Zustand |
|---|---|---|---|
| 1 | Change anlegen: `openspec/changes/<id>/` mit Delta-Spec, `tasks.md`, Kopfzeile `art: mini\|normal\|kritisch`, optional `exec-model:`; Auftragskarten (Ziel, Dateien, Prüfbefehl, IDs) und Übergabe-Block (§2.5). Optional ein eigener Worktree (separates Arbeitsverzeichnis). | Skill `change`/`spec` | Szenarien = **draft** |
| 2 | Kritik (Voll): `spec-critic` sucht Untestbares | Subagent | |
| 3 | **Abnahme des Deltas im Change-Ordner:** `just accept <id>`. Je Szenario wird der Text-Hash festgehalten, je Change `art` und die Change-ID, signiert in `openspec/approvals/<id>.toml`. | **du** | **accepted** |
| 4 | Rote Akzeptanztests schreiben (**Szenario-ID im Testnamen**), rote Ausgabe zeigen. **Gate-Tests schreibt immer Opus:** der Planer oder, solange der Ausführer Opus ist, auch der Ausführer; bei „kritisch“ der separate Subagent `test-writer` (Opus). Nie ein Sonnet-Ausführer. | Opus-Agent | |
| 4b | **`just lock-tests <id>`**: Sperr-Commit mit `Test-Lock: <id>`, signierte Datei-Hashes. Ab hier ist **jede** Änderung an diesen Dateien FAIL, bis du sie mit `just lock-tests` neu sperrst. `Test-Change-Reason:` dokumentiert nur noch. | **du** | Tests **gesperrt** |
| 5 | Implementieren entlang `tasks.md`, abhaken. Gesperrte Tests bleiben unangetastet. | Ausführer-Session (Modell nach §6.1) | |
| 6 | `just check` grün → Gate-Stempel. Der Stop-Hook schickt den Agent einmal zurück, wenn Code geändert wurde und der Stempel fehlt. Fehlerpfad: zweimal am selben roten Test gescheitert → Ursache suchen, höchstens 3 Hypothesen, dann an dich eskalieren. Ein Sonnet-Ausführer übergibt schon nach 2× Rot an eine neue Opus-Session. | Agent, Hook | **verified** auf dem Branch |
| 7 | Fremdreview gegen Spec + Diff: bei „kritisch“ immer, sonst nur bei Diff > 400 Zeilen oder wenn der Change erst nach Eskalation grün wurde. Kein Routine-Review durch Opus | Subagent | |
| 8 | **`just archive <id>`:** Gate grün + alle Szenarien des Changes verified + Sperr-Commit vorhanden (bei normal/kritisch) + alle Tasks abgehakt → `openspec archive`. Der archivierte Text muss hash-gleich zur Abnahme sein. Lock-Einträge für REMOVED-Szenarien fallen nur weg, wenn das REMOVED Teil des abgenommenen Deltas war. | Agent | Spec liegt in `openspec/specs/` |
| 9 | Agent: `just push` → CI auf `agent/<id>`. Du: `harness merge agent/<id>`: Signaturen prüfen, Tests frisch, Trace main-Modus. **Immer** eine Kurzzeile („abgenommen: S-…; gesperrt: …“), ausführlich bei Auffälligkeiten → CI, inklusive Mutation bei „kritisch“ | **du**, CI | |

**Folgen dieser Reihenfolge:**
- `openspec/specs/` enthält auf `main` nur verifiziertes Verhalten.
- Bis zum Archivieren ist der Change „aktiv“. `tasks.md` bleibt Fortschrittslog.
- Auf `main` ist jedes Szenario in `openspec/specs/` ohne Abnahme oder ohne grünen Nachweis **FAIL**, ohne Ausnahme.

**Change-Art „mini“:** Fix, Refactoring oder Dependency-Update, ohne Change-Ordner, mit Präfix `fix:`/`chore:`/`refactor:`. Ein Bugfix bekommt zuerst einen Regressionstest. **Restrisiko:** Getarntes neues Verhalten fällt nur im Diff auf.

**WIP-Limit:** höchstens 3 offene Changes. Der SessionStart-Hook zeigt sie mit Alter, ebenso offene Tasks, die letzten Commits des Branches (`git log`) und ab v6 den Übergabe-Block des aktiven Changes. Die Sitzungsübergabe hängt also nicht allein am Abhaken. „Small Batches“: 1 Change ≈ 1 PR bzw. Push, höchstens etwa 1 Tag Arbeit.

**Hardware:** Schaltplan und Layout entwirfst du in KiCad. Der Agent prüft und dokumentiert: ERC/DRC, BOM, Pinbelegung gegen Firmware, Leistungsbudget, Bring-up-Checkliste.


### 2.5 Sessions und Kontext-Disziplin (v6)

Kontext ist der größte Kostentreiber: ~90 % deines Verbrauchs sind Cache-Lesen und -Schreiben, der Hauptkontext liegt im Median bei 225k, und ohne Einstellung verdichtet Claude Code erst bei ~967k. Die Modellwahl bei der Umsetzung bewegt höchstens ~5–10 %. Details, Zahlen und Messweg stehen in `efficiency/jury/FINAL.md`.

**Rollen:**
- **Planer:** eine Opus-Session auf dem Haupt-Checkout. Er schreibt Delta-Spec, `tasks.md` und die roten Gate-Tests, wenn der Ausführer Sonnet ist. Nach `accept`/`lock-tests` wird er geschlossen.
- **Ausführer:** eine **eigene Desktop-Session mit Worktree-Schalter** auf Branch `agent/<id>`, **nie ein Subagent**. Ein Subagent hat kein `/clear`, ist schlecht steuerbar und wuchs bei dir bis 966k. Eine Session je Change, nicht je Einzelaufgabe.
- **Sucher:** der Subagent `Explore` auf Haiku, read-only, Antwort ≤ 30 Zeilen.

**Eine oder zwei Sessions:** Planer und Ausführer sind nur getrennt bei ≥ 3 Auftragskarten, bei mehr als ~50k Kontext nach der Spec oder wenn Sonnet ausführt. Sonst bleibt es eine Session. mini ist immer eine Session.

**Übergabe:** ein Block in `tasks.md` (`<!-- harness:handoff -->`), ≤ 10 Zeilen, wird überschrieben statt angehängt. Er enthält Stand, verworfene Wege, nächsten Schritt und Prüfbefehl; die Historie steht in `git log`. Der SessionStart-Hook zeigt ihn.

**Neustart-Regel:**
- Meldet der Hook ≥ 150k **und** folgen noch ≥ ~15 Runden: Übergabe schreiben, dann neue Session bzw. `/clear`. Ein Neustart kostet ≈ 0,3–0,85 $ und lohnt sich erst danach.
- Nach > 1 h Pause eine Session über 100k nicht fortsetzen.
- Irrweg: `/rewind`. Schwer aufschreibbarer Debug-Stand: `/compact <Fokus>`, solange der Cache warm ist.
- `idleCompaction` bleibt an.
- Modell nur beim Start wählen, Effort jederzeit (auf den 5.5-Modellen cache-neutral).

**Durchsetzung, auch in Desktop:**
- **Nutzer-Settings:** `"autoCompactWindow": 200000` (harter Deckel), `"env": {"CLAUDE_CODE_SUBAGENT_MODEL": "sonnet"}`.
- **Hook `context-budget`** (UserPromptSubmit, `systemMessage` ab 150k).
- **Agent-Dateien mit explizitem `model:`.** Die Env-Variable stuft sonst `test-writer`, `spec-critic` und `reviewer` still herab; `doctor` prüft.
- **Nicht darauf bauen:** `claude --agent` (gibt es in Desktop nicht), Statuszeile, `/autocompact` und `/config` in Desktop.
- **„Planer ohne Code-Recht“** ist Gewohnheit. Eine Branch-Allowlist im PreToolUse-Guard ist Ausbau (#25), Frühwarnung wie alle Hooks, hart bleibt `harness merge`.

**Weitere Regeln:** knappe Gate-Ausgabe (grün 1 Zeile, rot ≤ 40 Zeilen, Log in Datei), Start-Kontext < 35k (`/context`: MCP-Server und Plugins in Coding-Projekten aus), höchstens 2 Opus-Sessions gleichzeitig.

---

## 3. Testbare Specs: Spec- und Trace-Modell

### 3.1 Werkzeugvergleich (Stand 29.11.2026)

**Spec-Driven Development (SDD):** Erst wird das Verhalten aufgeschrieben, dann implementiert der Agent. Die Schwäche: Markdown driftet. **Executable Specs:** Die Beispiele der Spec werden als Tests ausgeführt.

| Werkzeug / Methode | Stand | Urteil | Quelle |
|---|---|---|---|
| **OpenSpec** | v2.2.0 (24.11.2026); v2.x installiert Workflow-Skills bzw. Commands je Agent; Thoughtworks Radar **Trial** (11/2026, mit Warnung vor Doku-Wucher) | **Format und Change-Ablauf übernehmen**, CLI optional | [Q1] [Q2] |
| GitHub Spec Kit | v1.4.x, ~153k Sterne; Radar **Assess** (04/2026): ausschweifendes Markdown, „context rot“ | verwerfen; die Idee „Constitution“ steckt in AGENTS.md + Gates | [Q3] [Q4] |
| Kiro (AWS) | GA, Credit-Modell 0–200 $; erzeugt Property-Tests aus EARS-Anforderungen | Werkzeug verwerfen (IDE-Bindung), **Ideen übernehmen** | [Q5] |
| BMAD Method | v7.0.0 vom 29.11.2026 (Neuaufbau) | verwerfen: Persona-Zeremonie, instabil | [Q6] |
| Tessl | Registry in Beta, „Spec-as-Source“ nicht GA | beobachten | [Q7] |
| Gherkin/Cucumber | sehr reif | Sprache ja, Laufzeit mit Glue-Code nein | – |
| Spec by Example, Property-, Approval-, Contract-Tests | reif | **Kern** (siehe §3.3 und §8) | [Q8] |

### 3.2 Format

```markdown
---
art: normal          # mini | normal | kritisch – Teil des Abnahme-Hashes
---
### Requirement: R-THERM-01 Regelung auf Sollwert
WHILE der Modus heat aktiv ist, the thermostat SHALL öffnen unter Soll − 0,3 K und schließen über Soll + 0,3 K.

#### Scenario: [S-THERM-01a] Ventil öffnet unterhalb der Hysterese
- **GIVEN** Sollwert 21,0 °C, Ventil zu
- **WHEN** die Temperatur auf 20,6 °C fällt
- **THEN** öffnet das Ventil

| Ist (°C) | Ventil vorher | Ventil nachher |
|---|---|---|
| 20,6 | zu | auf |
| 21,4 | auf | zu |

- **VERIFY**: test/example
```

- **EARS** = Satzschablone „WHEN/WHILE … SHALL …“. **GIVEN/WHEN/THEN** = Gherkin-Sprache ohne Cucumber. IDs werden nie wiederverwendet.
- **Verknüpfung Test ↔ Szenario über die ID im Testnamen**, z.B. `test_S_THERM_01a_oeffnet()` oder `it("S-THERM-01a öffnet …")`. Sie steht so in jedem JUnit-Bericht, sprachneutral und ohne Kommentar-Parser. Der `examples`-Loader hängt sie bei parametrisierten Tests automatisch an.
- **Spec-Frontmatter:** nur flache `key: value`-Zeilen.
- **Beispiele als Testdaten, für jeden Stack:** `harness examples` exportiert jede Beispiel-Tabelle nach `build/examples/S-….json`. Jeder Stack-Pack bringt einen dünnen Loader mit, z.B. `examples("S-THERM-01a")` in Python, ein Import in TypeScript oder ein generierter C-Header für Unity.

### 3.3 Prüfmethoden (genau eine je Szenario, „T/A/I/D“ aus dem Systems Engineering)

| VERIFY | Bedeutung | Pflichtnachweis | Beispiele SW / HW / Homelab |
|---|---|---|---|
| `test/example` | konkrete Ein- und Ausgabe-Paare | Testfall mit der ID im Namen, **im JUnit-Bericht dieses Laufs „passed“** | Unit- oder Akzeptanztest / Firmware-Logik auf dem PC / Testinfra gegen Container |
| `test/property` | Invariante über viele zufällige Eingaben | dto. | Hypothesis, fast-check / Regler-Invariante / Policy-Invariante |
| `test/approval` | Ausgabe gegen eine von dir freigegebene Datei | dto. **+** Datei `S-….approved.*` | API-Ausgabe / Netzliste, BOM / `tofu plan` |
| `test/contract` | Schnittstellenvertrag, auf beiden Seiten geprüft | dto. | JSON Schema / MQTT-Payload, Pinmap / Inventar-Schema |
| `analysis` | Berechnung oder ausführbarer Check | `harness run-check <ID> -- <befehl>` schreibt Exit-Code und Ausgabe als JUnit-Testfall; „passed“ in diesem Lauf | Kostenrechnung / Leistungsbudget, ngspice / Molecule-Idempotenz, ERC/DRC |
| `inspection` | Hinsehen oder Messen am Objekt | `evidence/S-….md` mit aktuellem Spec-Hash und Board-Revision `rev:` | Sichtprüfung, Durchgangsmessung |
| `demo` | Vorführung | wie inspection, plus Log | HIL-Lauf (Test am echten Board), Restore-Drill |

Vorrang: automatisiert vor manuell. Simulation (Wokwi, Renode, Container) zählt als automatisiert. Ändert sich die Anforderung, verfällt die Evidence. **Szenarien, die nur am echten Gerät laufen** (keine Simulation), bekommen `demo`: `just verify-local` schreibt den lokalen JUnit-Bericht mit Tree-Hash als Evidence nach `docs/verification/`, und `harness merge` akzeptiert ihn bei gleichem Stand.

### 3.4 Lebenszyklus und Gate `spec_trace`

**Zustände:**
- **draft:** nicht abgenommen.
- **accepted:** Hash in `trace.lock`.
- **verified:** accepted, und der Nachweis ist in *diesem* Lauf grün.

**Laufzeit- statt Textsuche:** Ein Szenario zählt nur, wenn Testfälle mit seiner ID im Namen im JUnit-XML-Bericht stehen. JUnit-XML liefern praktisch alle Runner (pytest, vitest/jest, cargo-nextest, ctest; Unity über einen Konverter). Für parametrisierte Tests gilt: *alle* Fälle „passed“, keiner skipped, Anzahl = Zeilen der Beispiel-Tabelle. Geskippte oder nicht gelaufene Tests sind automatisch kein Nachweis.

**Frischer Bericht:** `harness merge` und CI löschen alte Berichte und starten `_pack-test` selbst in einem frischen Temp-Verzeichnis. `just check` darf einen vorhandenen Bericht nur nutzen, wenn er den Tree-Hash des aktuellen Stands trägt. Berichte stehen in `.gitignore`.

**`trace.lock`** speichert je Szenario-ID `{text_hash, change_id}`. Je Change liegt in `openspec/approvals/<id>.toml` ein Datensatz `{art, Szenario-Hashes, Sperr-Commit, Test-Datei-Hashes}` mit SSH-Signatur (`ssh-keygen -Y sign`). Jeder Datensatz trägt eine **laufende Nummer und den Hash seines Vorgängers**, sodass sich ältere Abnahmen oder Sperren nicht zurückspielen lassen. Eine Lock-Änderung ohne passenden, gültig signierten Datensatz ist FAIL. `art` hängt am Change und überlebt das Archivieren. Weil alles im Repo liegt, prüfen CI und jeder Rechner dasselbe.

| Modus | Wo | FAIL bei |
|---|---|---|
| `check` | Branch, `just check` | Text-Drift nach der Abnahme · Nachweis skipped/fehlt im Bericht · Testfall mit unbekannter ID · Szenario ohne ID · ungültige VERIFY-Zeile · ID im Lock, aber gelöscht |
| `check --main` | `harness merge`, CI auf `main` | zusätzlich: **jedes** Szenario in `openspec/specs/`, das nicht accepted *und* verified ist (keine Ausnahme) |
| `check --strict` | Release | zusätzlich: offene `> OPEN:`-Fragen, Drafts in offenen Changes |

Der **Change-Modus** (`spec_trace <change>`) erzwingt die ADDED- und MODIFIED-Szenarien eines Changes und meldet Altbestand ohne Test nur. Das hilft bei Migration und schrittweisem Ausbau.

### 3.5 Bedrohungsmodell und Härtungen

**Bedrohungsmodell:** Der Agent ist ein *eifriger Praktikant*. Er nimmt Abkürzungen:
- Test anpassen statt Code reparieren
- Spec still umdeuten
- Gate abschwächen
- „fertig“ melden ohne Beweis

Er täuscht aber nicht gezielt und verschleiert nichts. Das Framework macht jede dieser Abkürzungen entweder **unmöglich** (Ruleset auf dem Server), **rot** (Gate) oder **beim Merge maschinell erkannt** (Signaturprüfung). Gegen gezielte Täuschung *und* blindes Bestätigen einer unerwarteten Berührung hilft nichts.

| Angriff | Gegenmittel | Stufe |
|---|---|---|
| Sandbox über `.claude/settings.local.json` abschalten (gitignored, hat Vorrang) | Ändert nichts am Kern: Merge nach `main` und Signaturen brauchen deine Berührung. `doctor` und SessionStart warnen bei Sandbox- oder Permission-Schlüsseln in `settings.local.json`. Die optionalen managed settings verhindern es ganz. | Lite |
| Gate-Code oder -Konfiguration ändern (justfile, Packs, CI-Workflow, `.claude/`, `mise.toml`, Versions-Pin) | Gate-Logik läuft aus dem **installierten `harness`**, nie aus Repo-Dateien. Die Schutzliste ist eingebaut (Repo kann nur erweitern). `harness merge` meldet jede Änderung daran und prüft `ci.yml` gegen die Release-Fassung. | Lite |
| `trace.lock` oder Abnahme-Datensatz selbst schreiben oder eine ältere, gültig signierte Fassung zurückspielen | Kette aus laufender Nummer und Vorgänger-Hash bricht → FAIL. Ohne gültige Signatur eines Schlüssels aus `allowed_signers` → FAIL, in `harness merge` *und* CI. `allowed_signers` liegt außerhalb des Repos (dotfiles, CI-Variable). | Lite |
| Gesperrten Test abschwächen, auch mit selbst gesetztem `Test-Change-Reason:` | Jede Änderung seit dem Sperr-Commit ist FAIL bis zur neuen, signierten Sperre. | Lite |
| Repo-Code, der in `harness merge` mit deinen Rechten läuft (Testcode, `conftest.py`) | Signaturen werden **vor** dem Testlauf geprüft. Tests laufen mit temporärem `HOME` und ohne `SSH_AUTH_SOCK`. Restrisiko: Bei `ssh-add -c` erscheint eine unerwartete Bestätigungsanfrage, die du ablehnen musst. | Lite |
| Über schreibenden GitHub-MCP, angemeldeten Browser oder HTTPS-Token pushen bzw. mergen | **Zugangs-Hygiene:** keine Forge-Schreibrechte in MCP-Konfigurationen (generierte Deny-Regeln für schreibende `mcp__github__*`-Werkzeuge, `doctor` meldet MCP-Server mit Forge-Token), Agent-Browser-Profil nicht bei der Forge angemeldet, `gh` nur mit Lese-Token. **Restrisiko**, wenn du das nicht einhältst. | Lite |
| Direkt auf `main` oder einen anderen Nicht-`agent/*`-Branch (z.B. `gh-pages`) pushen, Tag setzen, Force-Push, Löschen | Rulesets „Restrict creations/updates/deletions“ + „Block force pushes“ auf **allen Branches außer `agent/**`** und auf **allen Tags**, Enforcement „active“. Der Deploy-Key ist kein Bypass-Akteur. | Lite (öffentlich) |
| Agent-Workflow merged einen PR als `github-actions[bot]` | Das Branch-Ruleset blockt jede Änderung an `main` außer durch Admin-Bypass, auch per PR-Merge. Zusätzlich ist „Allow GitHub Actions to create and approve pull requests“ aus. | Lite |
| Workflow auf dem Agent-Branch ändern und pushen, um Secrets abzugreifen | Keine Secrets außerhalb von Environments; Environments und OIDC-Vertrauen (`sub` auf `main`) nur für `main`, mit dir als Required Reviewer; kein `pull_request_target`; self-hosted Runner nur über ein `main`-Environment. **Restrisiko:** In persönlichen Repos kann ein Workflow per `permissions:` Schreibrechte des `GITHUB_TOKEN` anfordern (begrenzen kann das nur eine Organisation), und er läuft schon beim Push von `agent/*`, also vor deinem Merge: Issues, Kommentare, Release-Entwürfe, Pakete. `main` und Tags bleiben durch das Ruleset geschützt. Bei privaten Repos kann ein solcher Workflow zudem Repo-Inhalt nach außen schicken. | Lite |
| Secret pushen | Frühwarnung: gitleaks in `just push` (umgehbar). Serverseitig: GitHub Push Protection (für öffentliche Repos kostenlos, nur bekannte Muster). Ein geleaktes Secret wird rotiert, nicht gelöscht. | Lite |
| Agent-Signatur oder Trailer weglassen | Ein Commit ohne Signatur deines Freigabe-Schlüssels gilt als „nicht von dir“ und braucht deine Freigabe vor `main`. Die Agent-Signatur dient der Auswertung, nicht dem Vertrauen. | Lite |
| Spec-Text nach der Abnahme ändern | Hash im Lock → rot | Lite |
| Test skippen, Notiz-Datei mit ID, gefälschtes `junit.xml` | Es zählt nur ein frisch erzeugter Bericht mit „passed“. | Lite |
| Docker (läuft laut Doku als `excludedCommands` ohne Sandbox) für Umwege nutzen, z.B. `docker run -v ~:/h` | Gezielte Täuschung, außerhalb des Modells. Nur enge Muster freigeben (`docker compose *`); der Kern hängt nicht an der Sandbox. | Pack |
| Szenario ohne ID einschmuggeln | FAIL | Lite |
| Change-Art herunterstufen | `art` steht im signierten Datensatz. In Voll lösen Pfadregeln des Packs „kritisch“ automatisch aus. | Lite / Voll |
| Neues Verhalten als `fix:` tarnen | Restrisiko. `harness merge` markiert mini-Commits, die neue Testfunktionen ohne Szenario-ID hinzufügen. | Lite |
| Linter-Grenze per `# noqa`, `eslint-disable`, `#[allow]` umgehen | Unterdrückung ohne `-- Begründung` ist ein Lint-Fehler, neue Unterdrückungen stehen in der Merge-Liste. | Voll |
| Testrunner-Konfiguration manipulieren (`conftest.py`, pytest-`addopts`, `vitest.config.*`) | Gezielte Täuschung, außerhalb des Bedrohungsmodells. Packs können diese Dateien als Schutzpfad ergänzen. | Pack |
| Leerer Test mit ID im Namen | **Restrisiko.** Bei „kritisch“ fängt es Mutation auf dem Diff in CI, sonst dein Blick beim Sperren. | Voll |
| Commit-Vermerk selbst setzen | Vermerke sind nur Dokumentation. Maßgeblich sind signierte Datensätze und Hashes. | Lite |

**Test der Tests (`gate-probe`):** im Selbsttest des Framework-Repos und einmal beim Walking Skeleton. Absichtlich eingebaute Verstöße müssen rot werden:
- Architekturverstoß
- Test ohne ID bzw. gelöschter Testfall
- geskippter Test
- geänderter Spec-Text
- Push mit dem Agent-Schlüssel auf `main`, auf einen anderen Branch wie `x/y` und auf einen Tag (alle drei müssen abgelehnt werden), unsignierter Abnahme-Datensatz
- Testsperre abgeschwächt

**Grenze:** Trace beweist Verlinkung und Ausführung, nicht die Qualität eines Tests.

---

## 4. Grundgerüst für Nicht-Architekten und Durchsetzung

### 4.1 Wie das Harness entsteht (Voll)

1. **Archetyp statt leeres Blatt.** Du wählst aus einem Katalog „langweiliger Defaults“:

   | Archetyp | Schichten (innen ← außen) | Prüfregel-Beispiel | Akzeptanz-Treiber |
   |---|---|---|---|
   | CLI/Library | domain ← app ← cli | domain importiert keine I/O-Module | Subprozess |
   | Web-App/Dienst | Ports & Adapters; SQLite, bis etwas anderes nötig ist; ein Deployable | keine DB- oder HTTP-Imports in domain | HTTP, optional Playwright |
   | Embedded-Gerät | domain (auf dem PC testbar) ← app ← hal ← board | domain ohne SDK-Header; Pinmap nur in `board/` | `sim` (Wokwi/Renode) und `hw` (Serial), dieselben Testfälle |
   | Homelab/Infra | Zonen WAN/DMZ/LAN/Mgmt, alles als Code, Reverse Proxy als einziger Eingang, Backup und Restore gehören zum Dienst | conftest-Policies, keine Secrets im Klartext (sops) | Container (Molecule), Live-Smoke |
   | Hardware (PCB) | Power / MCU / Sensorik / Aktorik / Kommunikation / Debug | ERC/DRC = 0, BOM vollständig | `checks/`, Evidence, Bring-up-Plan |

   Begriffe:
   - **Ports & Adapters:** Die Logik kennt weder Datenbank noch Netz, diese hängen außen als austauschbare Adapter an.
   - **HAL:** die Schicht, die den Chip versteckt.
2. **Interview mit Vorschlägen.** Der Skill `architektur` stellt höchstens 5 Fragen in Alltagssprache, jede mit Empfehlung. Danach kommen höchstens **2 Optionen**, jeweils mit Skizze und „was später schwer zu ändern ist“. Du begründest nur Abweichungen vom Default.
3. **ADR** (Architecture Decision Record): eine kurze Datei je wichtiger Entscheidung. Die erste Zeile ist ein **Y-Statement** („Im Kontext von …, angesichts …, entschieden für …, gegen …, um … zu erreichen, akzeptiert …“). Jede prüfbare Folge bekommt eine Zeile „Geprüft durch: <Gate>“.
4. **Regeln als Code** (Fitness Functions = automatische Architektur-Tests), direkt im nativen Werkzeug des Stacks:

   | Stack | Werkzeug |
   |---|---|
   | Python | import-linter |
   | TypeScript | dependency-cruiser |
   | JVM/Kotlin | ArchUnit, Konsist |
   | Rust | cargo-deny |
   | C | Include-Regeln |
   | Infra | conftest |
   | KiCad | DRC |

   Der Skill zeigt einmal, dass ein Verstoß rot wird.
5. **Walking Skeleton:** Jedes Modul existiert, ein Szenario läuft Ende-zu-Ende in der echten Umgebung, alle Gates beißen nachweislich.

**Architekturänderung später:** Der Agent schreibt ein ADR mit Status „proposed“ und hört auf. Du entscheidest. Der Commit mit den neuen Regeln trägt `Arch-Change:` und erscheint in der Merge-Liste.

### 4.2 Was verbindlich ist und was nur Frühwarnung

| Schicht | Mechanismus | Verbindlich? |
|---|---|---|
| AGENTS.md, Skills | Anleitung | nein (Guide) |
| PreToolUse-Guard (Hook vor jedem Schreibzugriff) | blockt Schreiben auf geschützte Pfade; bewusst keine Bash-Blacklist | nein, über Bash umgehbar |
| Stop-Hook | prüft den Gate-Stempel, der Tree-Hash des aktuellen Stands ist; fehlt er bei geändertem Code, einmal zurück | nein, Komfort |
| **Agent bringt nichts nach `main`/Tags** | GitHub-Ruleset (öffentlich kostenlos; privat GitHub Pro oder Forgejo) | **ja**, serverseitig |
| **Merge nach `main`** | Nur dein Konto (Admin-Bypass) ändert `main`, der Agent hat dazu keinen Zugang. `harness merge` mit Freigabe-Schlüssel (Berührung) ist der vorgesehene Weg. **Bypass gilt je Konto, nicht je Schlüssel:** Jeder andere Schreibzugang deines Kontos (weitere SSH-Keys, Browser-Session, Tokens) könnte `main` ebenfalls ändern. | **ja** |
| **`harness merge`** (deine Shell, installierte Version) | Signaturen zuerst, dann Tests frisch, `spec_trace --main`, geschützte Pfade | **ja** |
| **CI** mit derselben `harness`-Version, auch auf Agent-Branches | Signaturen, Tests, Trace, geschützte Pfade | **zweite Instanz** und frühes Feedback. CI stützt sich auf die Unverändertheit von `ci.yml` und Pin; beide kann der Agent ändern, aber nicht unbemerkt. Ein früher Agent-Push kann keine Abnahme vortäuschen. |
| **Deine Abnahme und Testsperre** | SSH-signierte Datensätze im Repo, Schlüsselliste außerhalb | **ja** |
| Sandbox-Lesesperren (Zugangsdaten, private Daten) | Nutzer-Einstellungen; optional managed settings | Komfort bzw. mit managed settings hart |

**Einrichtung je Rechner (`harness setup`, ca. 20 Minuten, Pflicht):**
1. **Freigabe-Schlüssel mit Berührungs- bzw. Bestätigungspflicht:** FIDO2 (`ed25519-sk`, z.B. YubiKey, ~30–55 €; auf mehreren Rechnern nutzbar) oder kostenlos `ssh-add -c` (Bestätigungsdialog je Nutzung; **nur mit passphrase-geschützter Schlüsseldatei**, sonst könnte der Agent die Datei direkt nutzen; braucht `ssh-askpass`). Merges nach `main` nur mit diesem Schlüssel; derselbe Schlüssel signiert Abnahmen und Sperren.
2. **Schlüsselliste** `allowed_signers` in `~/.config/harness/` (über die dotfiles auf jeden Rechner) und als CI-Variable `HARNESS_ALLOWED_SIGNERS`, die `just setup` pro Repo automatisch setzt (über `gh variable set` aus deiner Shell). Nicht im Repo, sonst könnte der Agent einen eigenen Schlüssel eintragen. Die Liste unterscheidet die Rollen: dein Schlüssel mit Namespace `git` und `harness-approval`, der Agent-Schlüssel nur mit `git`. Abnahmen gelten also nur mit deinem Schlüssel.
3. **Zugangs-Hygiene:** keine schreibberechtigten HTTPS-Tokens und keine weiteren Konto-SSH-Keys auf der Maschine (der Agent pusht nur mit seinem Deploy-Key); `gh` nur mit Lese-Token; keine Forge-Schreibrechte in MCP-Servern; das Browser-Profil des Agents ist nicht bei der Forge angemeldet. `harness sync` erzeugt Deny-Regeln für schreibende Forge-Werkzeuge, `doctor` meldet MCP-Server mit Forge-Token.
4. **Je Repo, per `harness setup --repo` über `gh api` (öffentliche Repos):**
   - Rulesets „Restrict creations/updates/deletions“ und „Block force pushes“ auf **allen Branches außer `agent/**`** und auf **allen Tags**, Enforcement „active“, Bypass nur für die Rolle Repository-Admin (dich), nicht für den Deploy-Key. `doctor` prüft das per `gh api`.
   - Agent-Schlüssel `~/.config/harness/keys/agent-<repo>` (ohne Passphrase, für die Sandbox lesbar) als Deploy-Key mit Schreibrecht und als Signaturschlüssel der Agent-Commits.
   - `GITHUB_TOKEN` standardmäßig nur lesend, „Actions dürfen PRs erstellen/genehmigen“ aus, Secrets nur in Environments mit Deployment-Branch-Regel `main` und dir als Required Reviewer, OIDC-Vertrauen nur für `main`, self-hosted Runner (Homelab) nur über ein `main`-Environment, Push Protection an, `HARNESS_ALLOWED_SIGNERS` als Variable. `doctor` prüft alles per `gh api`.
   - `harness sync` gibt in der Sandbox nur den Agent-Schlüssel des aktuellen Repos frei. `just push` verweigert, wenn `doctor` kein aktives Ruleset findet (Repo z.B. später privat geworden).
   - Private Repos ohne GitHub Pro (z.B. `[redacted]`): **Fallback** ohne Agent-Deploy-Key, der Agent pusht nicht, du nutzt `harness push`. Alternativ GitHub Pro (~4 $/Monat [Q9], prüfen) oder Forgejo im Homelab.
5. **Lesesperren** auf `~/.ssh`, `~/.config/gh`, `~/.git-credentials` und `~/private-data` in deinen **Nutzer-Einstellungen** (`~/.claude/settings.json`, dotfiles), als Sandbox-Pfade *und* als `deny`-Regeln für Read/Edit/Write.

**Optionale Härtung: root-eigene managed settings** (`sudo harness setup-machine`, mit `--dry-run` für den Diff und `--remove` zum Entfernen). Sie erzwingen Sandbox und Sperren mit höchstem Vorrang, auch gegen `settings.local.json`. **Nebenwirkungen offen:**
- Sie gelten für **jede** Claude-Code-Sitzung des Rechners, auch in Repos ohne Framework, in den dotfiles und bei Homelab-Arbeit.
- `~/.ssh` ist überall gesperrt. Check-Schlüssel des Homelab-Packs gehören deshalb nach `~/.config/harness/keys/`.
- Die Netz-Allowlist der Sandbox startet leer und braucht eine Startliste (GitHub, PyPI, npm, Pack-Quellen).
- Docker läuft als `excludedCommands` ohne Sandbox.
- Ob USB- und Serial-Zugriff (Flashen, HIL) in der Sandbox klappt, ist ungeklärt.
- Wechselt ein Release die Vorgaben, meldet `doctor` „Maschinen-Einrichtung veraltet“.

Empfehlung: erst einsetzen, wenn ein Projekt private Daten berührt oder du der Sandbox-Konfiguration misstraust.

**Restrisiken, offen benannt:**
- **Ohne Berührung bzw. Bestätigung am Freigabe-Schlüssel oder ohne Ruleset** gilt das Kernversprechen nicht.
- **Agent-Branches öffentlicher Repos sind öffentlich**, auch Halbfertiges.
- **Andere Wege zum Git-Server** (MCP, Browser, Tokens) schützt nur die Zugangs-Hygiene aus Punkt 3.
- **Ohne managed settings** kann der Agent über `settings.local.json` Sandbox und Lesesperren abschalten. Das wäre ein gezielter Schritt, außerhalb des Bedrohungsmodells, und `doctor` warnt. Für private Daten ist das der Grund, managed settings zu erwägen.
- **Du selbst:** Eine unerwartete Berührungs- oder Bestätigungsanfrage, etwa mitten im Testlauf, lehnst du ab.
- **CI** ist nur so gut wie das unveränderte `ci.yml`. Deshalb ist `harness merge` die verbindliche Instanz.

**Eingebaute geschützte Pfade** (Repo kann nur ergänzen):
- `AGENTS.md`, `CLAUDE.md`, `justfile`, `mise.toml`, `.copier-answers.yml`
- `.framework/**`, `.claude/**` (inkl. Warnung bei `settings.local.json`), `.agents/**`, `packs/**`
- `.github/**`, `.forgejo/**`
- `openspec/specs/**`: nur über `just archive` mit hash-gleichem Text, maschinell geprüft
- `openspec/trace.lock`, `openspec/approvals/**`: nur mit gültiger Signatur
- gesperrte Testdateien **ab dem Sperr-Commit**
- `tests/approvals/**`, `evidence/**`, `arch/**`
- `docs/adr/**`, sobald accepted

**Merksatz:**
- Was nur in AGENTS.md steht, ist ein Wunsch.
- Was das Ruleset verbietet und `harness` beim Merge und in CI prüft, ist eine Regel.
- Was du zweimal korrigieren musstest, wird eine Prüfung oder fliegt aus AGENTS.md („Korrektur → Gate“).

### 4.3 Zuordnung der Agent-Sessions

- **Trailer in jedem Agent-Commit**, gesetzt von einem `prepare-commit-msg`-Hook aus `harness` (nicht vom Agent): `Co-Authored-By:` (Modell), `Agent-Session: <session-id>` (darüber findest du Transkript und `claude --resume` wieder), `Agent-Tool:`, `Change:` und ab v6 `Model:`. Ein Change kann mehrere Session-IDs haben (jedes `/clear`); zugeordnet wird über `Change:`. **Offen:** Wie die Claude-Code-Session-ID zuverlässig in der Shell ankommt (Env-Variable oder Hook-Input, den ein SessionStart-Hook z.B. nach `.git/harness/session` schreibt), ist nicht verifiziert.
- **Trailer dienen nur der Nachverfolgung.** Nachweisbar wird „von einem Agent erstellt“ über die Signatur mit dem Agent-Schlüssel (§4.2, Punkt 4). Regel: Commits ohne deine Signatur brauchen deine Freigabe vor `main`.
- **Auswertung später** (Ausbau): Revert-Quote je Session oder Modell aus `git log`.
- **Eine Autor-Identität:** Du nutzt heute zwei Autor-Adressen. Empfehlung: eine Adresse überall (ggf. `.mailmap`), `doctor` warnt bei Abweichung.

---

## 5. Standardset

### 5.1 Verzeichnisbaum Voll (zusätzlich zu Lite aus §2.1)

```
docs/idea.md · backlog.md · architecture.md     Ideen, Slices, 1-Seiten-Architektur
docs/adr/NNNN-*.md                               MADR-minimal + Y-Statement + "Geprüft durch"
docs/verification/                               Protokolle aus verify-local (HW/Homelab)
docs/ci-gates.md                                 Gate-Budget: Zweck + "last catch" je Gate
docs/runbooks/ · docs/labbook/                   Pack Infra bzw. Hardware
arch/                                            Architekturregeln im nativen Werkzeugformat
contracts/                                       JSON Schema, OpenAPI, AsyncAPI, pinmap.yaml
tests/acceptance/{cases,dsl,drivers}/            DSL/Treiber erst ab ≥ 2 Treibern bzw. ~5 Akzeptanztests
tests/approvals/S-….approved.*                   freigegebene Golden-Dateien
tests/fixtures/                                  synthetische Daten; echte private Daten NIE
checks/                                          analysis-Skripte
evidence/S-….md                                  inspection/demo-Nachweise (nur durch dich)
.agents/agents/                                  Subagent-Definitionen, jede mit explizitem `model:`
.framework/policy.toml                           projektspezifische Ergänzungen (Schutzpfade, MCP-Allowlist)
packs/local/                                     eigene Pack-Rezepte
```

**Datei-Klassen** (jede Datei hat genau eine Klasse und genau einen Schreiber):

| Klasse | Schreiber | Dateien |
|---|---|---|
| *managed* | `copier update` | AGENTS.md (Kern- und Pack-Blöcke), CLAUDE.md, justfile, mise.toml, `packs/<pack>/`, Skills, Subagents, `ci.yml` |
| *generated* | nur `harness sync` (Copier liefert sie nicht, `_exclude`) | `.claude/settings.json`, Schutzpfad-Block in AGENTS.md, `.claude/skills`-Symlink |
| *seeded* | du bzw. Agent nach dem Erzeugen (Abnahmen nur signiert) | Projektabschnitt in AGENTS.md, `docs/`, `openspec/` (inkl. `approvals/`), `arch/`, `tests/`, `packs/local/`, `.framework/policy.toml` |

Update-Reihenfolge immer: `copier update` → `harness sync` → `harness doctor`.

**Claude-Code-Besonderheiten:**
- Skills lädt Claude Code nur aus `.claude/skills/`, deshalb der Symlink.
- AGENTS.md liest es nur, wenn keine CLAUDE.md existiert, deshalb die CLAUDE.md mit `@AGENTS.md` [Q10].
- Projektregeln und Pack-Wissen stehen **in AGENTS.md** selbst: Copier rendert die Pack-Fragmente als markierte Blöcke hinein, dazu kommt ein Projektabschnitt. So sehen auch Codex und OpenCode alles. Zeilenbudget: Kern ≤ 50, je Pack ≤ 10, Projekt ≤ 20 (`doctor` prüft je Block). Mehr Stack-Wissen gehört in Pack-Skills.

### 5.2 Skills, Subagents, Hooks, Befehle

| Typ | Name | Stufe | Zweck |
|---|---|---|---|
| Skill | `spec` | Lite | Example Mapping → Delta-Spec mit IDs, Beispielen, genau einer VERIFY-Methode; in Lite inkl. Kurz-Intake der Idee |
| Skill | `change` | Lite | Wrapper um OpenSpec propose/archive, Worktree, Hinweis auf `just accept` |
| Skill | `idee` | Voll | Fragen Q1…Qn → `idea.md` + Slice-Backlog |
| Skill | `architektur` | Voll | Archetyp, ≤ 5 Fragen, ≤ 2 Optionen, ADRs, `arch/`-Regeln; Modus „Änderung“ |
| Skill | `skeleton` | Voll | Walking Skeleton mit CI, einem verifizierten Szenario, `gate-probe` |
| Skill | `atdd` | Voll | rote Akzeptanztests über DSL/Treiber, ID im Testnamen, Übergabe an `lock-tests`, Fehlerpfad |
| Skill | `prove` | Voll | Belege nur über `just prove <ID> -- <befehl>`; bei Schritten, die du machen musst (sudo, DNS, Gerät): genau einen Schritt nennen, danach selbst erneut prüfen |
| Skill | `adr` | Voll | ADR anlegen, Status „proposed“ |
| Subagent | `Explore` (Scout, `model: haiku`) | Lite (v6) | read-only Suche (`Read, Grep, Glob`), `maxTurns: 25`, `autoCompactWindow: 100000`, Antwort ≤ 30 Zeilen; ersetzt den eingebauten Explore (läuft im Abo auf Opus) |
| Subagent | `spec-critic` (`model: opus` bzw. Fremdmodell) | Voll | sucht Untestbares und fehlende Grenzfälle, bevorzugt mit anderem Modell |
| Subagent | `test-writer` (`model: opus`) | kritisch | nur Tests aus abgenommenen Szenarien |
| Subagent | `reviewer` (Fremdmodell; Claude-Teil `model: opus`) | kritisch, Diff > 400 Z., nach Eskalation | Diff gegen Spec, ADRs, AGENTS.md; ≤ 5 Funde |
| Regel | Agent-Dateien (v6) | Lite | jede trägt explizit `model:` und `autoCompactWindow: 200000`; Ausführer ist eine Session, kein Subagent (`implementer` entfällt) |
| Hook | PreToolUse-Guard, Stop-Stempel, SessionStart | Lite | aus `harness hook …`; Frühwarnung, Gate-Stempel, offene Changes und Tasks und `git log`; SessionStart ab v6 auch Übergabe-Block, aktiver Change, „Übergabe veraltet“ (auch bei `clear`/`compact`) |
| Hook | UserPromptSubmit `context-budget` (v6) | Lite | liest das Transkript-Ende, `systemMessage` ab 150k und je +50k, setzt nach Compaction zurück; Warnung vor kaltem Resume > 100k |
| Hook | PostToolUse-Formatter | Pack | ruff, prettier, clang-format, `tofu fmt` |
| Befehl | `just setup / check / accept / lock-tests / archive / push`, `harness merge`, `harness push` (Fallback), `harness run-check` | Lite | siehe §2.1 und §3.3 |
| Hook | `prepare-commit-msg` | Lite | aus `harness`; setzt die Session-Trailer (§4.3) |
| Befehl | `just prove <ID> -- <cmd>` | Voll | wie `run-check`, legt zusätzlich ein lesbares Protokoll ab (Befehl, Exit-Code, Zeit, Ausgabe) |
| Befehl | `just verify-local` | Voll | Smoke-Test in der Zielumgebung, Protokoll nach `docs/verification/` |
| Befehl | `just evidence ID=…`, `just adr-index`, `just ai [public\|eu\|local]` | Voll / Modul | Evidence-Vorlage, generierter Entscheidungs-Index, Datenschutz-Profil |
| Befehl | `harness doctor` | Lite | Freigabe-Schlüssel verlangt Berührung (bei `ssh-add -c`: Schlüsseldatei hat Passphrase, `ssh-askpass` vorhanden), CI-Variable gesetzt, `allowed_signers` vorhanden, Ruleset aktiv bzw. Fallback-Modus, Agent-Schlüssel nur mit Namespace `git`, `autoCompactWindow` ≤ 200k, `model:` in jeder Agent-Datei, Explore-Override, keine Nicht-Coding-MCPs im Projekt (v6), eine Autor-Adresse, keine schreibenden Forge-Zugänge, `settings.local.json` sauber, Zeilenbudgets, generated-Dateien aktuell, Version passt, Pack-Rezepte vorhanden |

`just check` enthält in beiden Stufen gitleaks (Secret-Scan), und `openspec validate --strict` läuft, falls die CLI aktiv ist. `SKIPPED` ist kein Pass.

### 5.3 Erweiterungspunkt: Stack-Packs

Ein Pack ist ein Ordner `packs/<name>/` im Framework-Template:

| Pflicht | Inhalt |
|---|---|
| `pack.just` | `_pack-fmt`, `_pack-lint`, `_pack-test` (**schreibt JUnit-XML**; v6: **knappe Ausgabe**, grün 1 Zeile, rot ≤ 40 Zeilen, volles Log nach `build/check.log`), `_pack-fmt-file`; optional `_pack-arch`, `_pack-mutants`, `_pack-smoke` |
| `pack.toml` | Testpfade, Muster für die ID im Testnamen, Pfad des JUnit-Berichts, optional Schutzpfade für die Runner-Konfiguration |
| `examples`-Loader | liest `build/examples/S-….json` bzw. generiert einen C-Header |
| Lint-Regel | Unterdrückungen nur mit Begründung |
| `AGENTS.fragment.md` | ≤ 10 Zeilen Stack-Wissen, wird in AGENTS.md gerendert; darf verschärfen, nie lockern |
| optional | Pack-Skills, Architektur- und DSL-Vorlagen, Linter-Grenzen, Pfadregeln für „kritisch“ |

Mehrere Packs pro Repo sind möglich, z.B. `kicad` + `embedded` + `python`.

**Hardware-Pack:**
- `kicad-cli` ERC/DRC bzw. KiBot in CI
- Firmware-Logik als Host-Tests (`pio test -e native`, Zephyr `native_sim`)
- HIL-Smoke über einen Serial-Treiber
- `pinmap.yaml` als Contract
- Flash- und RAM-Budget als Ratchet: Der Wert darf nicht schlechter werden.
- Bring-up- und DFM-Checklisten
- **Mutation gibt es für Embedded-C kaum.** Stattdessen Property-Tests auf Host-Builds.

**Homelab-Pack:**
- Molecule mit Idempotenz-Prüfung (zweiter Lauf `changed=0`)
- `ansible --check --diff` bzw. `tofu plan -detailed-exitcode` als Drift-Erkennung (Live-System weicht vom Code ab)
- conftest-Policies, `tofu plan` als Approval-Snapshot, Restore-Smoke, sops/age
- **Zugangsdaten nach Zweck getrennt:**
  - Git-Push nur bei dir.
  - Agent und Runner bekommen einen eigenen, eingeschränkten **Check-Schlüssel**, nur für `--check` bzw. `plan` mit einem eingeschränkten Nutzer.
  - `apply`-Zugang (sops/age-Schlüssel, State-Backend) gibt es nur in deiner Shell.
- Ein **nächtlicher Drift-Job** braucht einen Runner im Homelab (z.B. Forgejo-Runner), weil GitHub-CI das Homelab nicht erreicht. Das ist eine bewusste Zusatzwartung und optional. Der Runner führt **nie Workflows von `agent/*`** aus, nur geplante Jobs auf `main` über ein `main`-Environment.

---

## 6. Werkzeug-Schicht, Budget und Datenschutz-Spur

### 6.1 Werkzeuge

| Rolle | Empfehlung | Alternative / Anmerkung |
|---|---|---|
| Hauptsitzung | **Claude Code + Opus**: reichste Hook-, Permission-, Sandbox- und Subagent-Mechanik | Codex CLI: liest AGENTS.md nativ, hat Skills und Hooks |
| Implementierung | eigene Ausführer-Session, Modell nach Routing-Regel unten (Default Opus `medium`) | Codex |
| Fremdreview | GPT- bzw. Gemini-Familie per Pay-per-Use über OpenRouter (`llm`-CLI) oder das Codex-Plugin für Claude Code [Q11] | Opus mit frischem Kontext (gleiche blinde Flecken) |
| Private Daten | OpenCode mit Mistral/Scaleway; Claude Code über Bedrock EU | Mistral Vibe CLI: **ohne Framework-Leitplanken, nur für Datenaufgaben** |
| Parallelität | max. 2–3 Worktrees, höchstens 2 Opus-Sessions gleichzeitig; keine Orchestratoren | Engpass ist deine Abnahme und das 5-h-Limit |

**Modell-Routing (v6, Herleitung in `efficiency/jury/FINAL.md` §0/§4):** Sonnet 5.5 kostet je Token überall die Hälfte von Opus 5.5. Es spart darum nur, wenn es weniger als 2,0× so viele Token braucht (mit Gate und Eskalation ~1,75×, mit Opus-Review ~1,5×). Deine Läufe zeigen ~1,9×, also Gleichstand.

| Aufgabe | Modell | Review |
|---|---|---|
| Spec, Plan, Architektur, **Gate-Tests**, Debugging mit unbekannter Ursache | Opus `medium`/`high` | – |
| normal (Default) | Opus `medium` | nach §2.4 Schritt 7 |
| normal, **Experiment ab Woche 5**: Spec abgenommen, Tests von Opus geschrieben und gesperrt, Dateien benannt | Sonnet `medium`; nach 2× Rot Opus in neuer Session | keins, das Gate prüft |
| mini | Opus `low` (Effort-Wechsel ist cache-neutral) | – |
| kritisch | Opus `high` + `test-writer` (Opus) | Pflicht: Fremdmodell + Mutation |
| Suche/Logs (Subagent) · sonstige Subagents | Haiku · Sonnet (Env-Default) | – |

**Experiment:** n = 8 je Arm, geeignete Changes **abwechselnd** Opus und Sonnet zuweisen. Im Sonnet-Pfad zählen die Opus-Kosten für Planer und Tests mit. Sonnet bleibt nur, wenn der Median je Change ≤ 85 % von Opus liegt, höchstens 2 von 8 eskalieren und es keine zusätzlichen Reverts gibt. Das ist eine Tendenz, keine Statistik; bei Gleichstand bleibt Opus.
**Verworfen:** Routine-Review durch Opus, `opusplan`, Haiku als Code-Schreiber, Agent-Teams fürs Coding.

**Nicht empfohlen:**
- **Kiro:** IDE- und Credit-Bindung.
- **Cursor:** IDE-zentriert.
- **Amp:** seit 09/2026 nur mit eigenen Keys bzw. Pass-through-Kosten, kein Mehrwert gegenüber Claude Code + Codex [Q12].
- **Gemini CLI:** seit 18.06.2026 nicht mehr mit Abo- bzw. Google-Login, nur noch mit bezahlten API-Keys. Der Nachfolger **Antigravity CLI** ist Closed Source und Google-gebunden, deshalb beobachten [Q13].
- **BMAD, Spec Kit:** siehe §3.1.

Unterstützt werden mit Adaptern nur Claude Code, Codex und OpenCode.

### 6.2 Kostentabelle (pro Monat, **alles brutto**, inkl. 19 % USt)

**Annahmen:**
- Max 5x kostet 90 € netto = **107,10 € brutto**, Pro 18 € netto = **21,42 € brutto** [Q14].
- Du hast [redacted] genannt. Zahlst du netto (z.B. mit USt-ID), sind alle Beträge etwa 16 % kleiner.
- USD-Preise sind mit 1 $ ≈ 0,95 € plus 19 % gerechnet.

| Variante | Bestandteile | €/Monat brutto | Bewertung |
|---|---|---|---|
| **A** Status quo | Max 5x | **≈ 107** | kein Fremdreview, EU-Spur nur lokal |
| **Empfehlung** | Max + Fremdreview per Pay-per-Use (je Review ~60k Input- + 4k Output-Token bei ~2 $/10 $ je 1 Mio. ≈ 0,16 $ + 5,5 % Gebühr; **30 Reviews ≈ 6 €, 100 ≈ 19 €**) + EU-API Mistral/Scaleway (1–3 Mio. Token ≈ 1–5 €) | **≈ 113–130** | Review ist nur bei „kritisch“ Pflicht. 30/Monat ist realistisch, wenn du auch einige normale Changes reviewen lässt. |
| + Bedrock EU fallweise | Claude über AWS Bedrock, EU-Profile (Sonnet ≈ 2,20 $/11 $, Opus ≈ 4,40 $/22 $ je 1 Mio. Token, ≈ +10 % gegenüber global) | **+ 6–18 je schwerer Sitzung** | einzelne Sitzungen, keine Dauerspur. AWS-Budget-Alarm ist Pflicht. |
| **B** Spar | Pro (21,42) + ChatGPT Plus (~23, Codex inklusive, nicht verifiziert) | **≈ 45** | Pro hat etwa 1/5 der Max-Kapazität. Laut deiner Sitzungsauswertung (Team Y) stoßen schon mit Max ~19 % der Sitzungen an Limits. |
| **C** Pay-per-Use statt Abo | Pro + Opus-API beim heutigen Volumen (v6 nachgemessen inkl. Subagents: [redacted]) | **[redacted]** | scheidet aus |
| **D** Option | Max + OpenRouter **Business** statt Standard (EU-Routing, ein Key, 8 % statt 5,5 % Gebühr) | ≈ 113–131 | bequem für Modellvielfalt in der EU, siehe §6.3 |
| optional | GitHub Pro (Ruleset **nur für private Repos** nötig) / Forgejo · Le Chat Pro (~15 $; Training-Opt-out setzen!) | + ≈ 4–5 / 0 · + ≈ 17 | |

**Wechselregel:**
- **Erste Maßnahme (v6):** Kontext-Deckel + Hook + Subagent-Default + Haiku-Explore (§12, Abend 0), dann 4–8 Wochen messen. Maßstab: API-Äquivalent **je Commit bzw. Change** über eine feste Projektmenge, dazu Wochen- und Sessionspitze aus `/usage` und der Anteil der Sessions mit Limit-Meldung (Details `efficiency/jury/FINAL.md` §9).
  - Wochenspitze dauerhaft < 10 % **und** Sessionspitze < 20 % → **einen kündbaren Testmonat B** (v5: „< 20 %“ war bei 1/5 der Session-Kapazität zu lax).
  - Haben noch über 10 % der Sessions Limit-Meldungen, **überwiegend 5-h-Limits** → Testmonat **Ultra** (200 $; laut claude.com/pricing 10× Pro je Woche, also nur ~2× Max 5x; ohne 5-h-Limit nur für verifizierte Konten; ≈ +107 € brutto, vor Buchung prüfen).
  - Überwiegt das **Wochenlimit** → ChatGPT Plus *zusätzlich* als Überlauf und Reviewer (≈ +23 €).

**Mehrverbrauch durch das Framework:** grob +10–20 % je normalem Change (Schätzung). Dem stehen weniger Nacharbeitsschleifen und die Kontext-Disziplin aus §2.5 gegenüber: netto ≈ −20 % je Commit (Spanne −10 bis −30 %, v6). Fremdreview: ≈ 10–20 im Monat ≈ 2–4 €.

### 6.3 Datenschutz-Spur

**Faktenstand OpenRouter** (Primärquellen, 29.11.2026 [Q15]):

| Punkt | Stand |
|---|---|
| Zero Data Retention | **alle Pläne**, kontoweit oder per Request. Safety Retention ist bei Self-Serve-Konten voreingestellt und muss aktiv abgeschaltet werden. Gilt nicht für Tools wie Web-Search. |
| Kein Training, Provider-Filter, Presets | alle Pläne |
| EU-Routing `eu.openrouter.ai` (Entschlüsselung in der EU, nur EU/EWR/UK/CH-Endpunkte, ohne Ausweichen) | nur **Business/Enterprise**. Business ist seit 14.09.2026 self-serve, ohne Vertrag und Minimum. Laut Pricing-FAQ wird aus den Konto- oder Organisations-Einstellungen gebucht. Das AGB-Detail für Privatpersonen ist offen. Konto-, Abrechnungs- und Abuse-Daten können in den USA liegen. |
| Claude EU über OpenRouter Standard | **nicht möglich**, nur über Business |
| Claude-Abo EU-gehostet / Anthropic-API EU | **nicht möglich** |

**Routen:**

| Datenklasse | Beispiele | Route |
|---|---|---|
| `public` | Code, Specs, synthetische Fixtures | Claude Code |
| `private` | Home-Assistant-Logs, Mails, Finanz-CSV, Homelab-Inventar | **Mistral-API** (EU-Firma; Devstral 2 ≈ 0,40 $/2 $) oder **Scaleway** (Paris; Prompts laut Anbieter nicht gespeichert; erste 1 Mio. Token gratis) mit OpenCode bzw. `just ai eu`. Für Claude-Qualität: **Claude Code über Bedrock EU** [Q16] (Details unten). |
| `secret` | Gesundheit, Ausweise, Passwort-Exporte | **Default: gar nicht.** Lokal (Ollama) nur, wenn eine GPU mit ≥ 24 GB VRAM vorhanden ist (Annahme, unsicher). Ohne GPU höchstens ein kleines CPU-Modell für einfache Klassifikation. |

**Bedrock-EU-Profil:**
- `CLAUDE_CODE_USE_BEDROCK=1`, `AWS_REGION=eu-central-1`.
- Modelle **ausdrücklich pinnen** über `ANTHROPIC_DEFAULT_OPUS_MODEL` und `ANTHROPIC_DEFAULT_SONNET_MODEL` mit `eu.`-Inference-Profile-IDs. `ANTHROPIC_BEDROCK_REGION_PREFIX=eu` ist nur eine Präferenz. Der Alias `sonnet` zeigt auf Bedrock auf eine ältere Sonnet-Version.
- Eigenes `CLAUDE_CONFIG_DIR` ohne die Lesesperre auf `~/private-data`. **Nur wenn du die optionalen managed settings nutzt**, die das für alle Sitzungen sperren, läuft diese Sitzung in einem Devcontainer (Ausbau #14): nur `/data` eingehängt, kein Repo-Schreibzugriff, **keine Weiterleitung von SSH-Agent oder Git-Credentials**, AWS nur als Bedrock-API-Key mit Budget-Alarm.
- WebSearch fehlt dort.
- Der AWS-Budget-Alarm gehört zur Einrichtung.

**Durchsetzung:**
1. Private Daten liegen **außerhalb jedes Repos**, z.B. in `~/private-data/`. Programme lesen sie über `$PRIVATE_DATA_DIR`, und **nur das EU-Profil setzt diese Variable**.
2. Die **Lesesperre** auf `~/private-data` steht in den Nutzer-Einstellungen des Hauptprofils (§4.2). Hart, also auch gegen `settings.local.json`, wird sie mit den optionalen managed settings. OpenCode bzw. Vibe mit Mistral oder Scaleway lesen die Daten direkt.
3. Private Läufe finden in einer **eigenen Sitzung** statt. Es gibt eine **MCP-Allowlist je Datenklasse** (MCP = Schnittstelle, über die ein Agent externe Werkzeuge wie Home Assistant anspricht): Der Home-Assistant-MCP läuft nie in der Coding-Sitzung.
4. Code für private Daten entsteht gegen **synthetische Fixtures**. Specs mit echten Daten tragen `privacy: eu`.
5. Einmalig: Trainings-Einstellungen im Claude-Konto und bei Mistral prüfen. Bei Free/Pro ist das Opt-out nötig.

**Restrisiko:** Was du selbst in den Hauptagent kopierst, schützt keine Technik. EU-Open-Weight-Modelle sind beim agentischen Coding schwächer. Die Spur ist vor allem für Datenaufgaben gedacht.

**Offene Unsicherheiten:**
- OpenRouter-Business-AGB für Privatpersonen
- Claude Code über `eu.openrouter.ai` (ungetestet)
- Retention bei der Mistral-API
- aktuelle Scaleway-Modellpreise
- Preis von ChatGPT Plus brutto
- Preis von GitHub Pro

---

## 7. Template-Mechanik und Pflege

**Single Source of Truth = ein Framework-Repo** (Arbeitstitel `harness`) mit zwei Auslieferungen und **einer** Versionsnummer:
1. **Copier-Template** (`template/`, `packs/`, Kern-Skills) für die Dateien im Projekt. Copier erzeugt Projekte und aktualisiert sie per 3-Wege-Merge.
2. **`harness`-CLI** (Python ≥ 3.11, nur Standardbibliothek; Konfiguration als TOML über `tomllib`).

Template und CLI werden **zusammen getaggt**. Die Projektversion ist `_commit` in `.copier-answers.yml`, und „Pin anheben“ heißt `copier update`.

**Verteilung ohne PyPI:**
- Die CLI wird **einmal global** per Git-URL installiert (`uv tool install git+https://github.com/<user>/harness@<tag>`, über die dotfiles), nicht über `mise.toml`. CI installiert die Version aus dem Projekt-Pin.
- Kein Paketname auf PyPI, also kein Risiko, dass ein fremdes Paket gleichen Namens geladen wird.
- Tag-Schutz im Framework-Repo aktivieren (nur du kannst Tags setzen oder verschieben).
- Am einfachsten ist das Framework-Repo **öffentlich**, es enthält keine Geheimnisse. Bei privatem Repo braucht CI ein Lese-Token als Secret (Pflichtschritt im Template-README).

**Versionsregeln:**
- `harness merge` nutzt die **installierte** Version und löst nie Pfade oder Quellen aus Repo-Dateien auf. Weicht der Repo-Pin innerhalb desselben Majors ab, gibt es einen Hinweis; bei anderem Major einen Fehler (dann `harness migrate` oder Version wechseln).
- SemVer: Major heißt, dass sich das Format von Lock, Abnahme-Datensatz oder Policy ändert. Dafür gibt es den Migrationsbefehl `harness migrate`. Ältere Projekte dürfen auf alten Minor-Versionen bleiben, `doctor` warnt nur.
- Höchstens ein Release-Zweig.
- **Dev-Modus:** `uv tool install -e <pfad>` zum Ausprobieren in einem Projekt vor dem Tag.

**Wo ändere ich was?**

| Ich will … | ändere … | verteile per … |
|---|---|---|
| neue Gate-Regel oder geschützten Pfad für alle Projekte | `harness`-CLI | Tag → `copier update` in den Projekten |
| neuen Pfad schützen nur in diesem Projekt | `.framework/policy.toml` | Commit (erscheint in der Merge-Liste) |
| neuen Stack unterstützen | `packs/<neu>/` im Framework-Repo | Tag → `copier update --data-file answers.yml` |
| Kern-Skill oder AGENTS.md-Kern verbessern | `template/` | Tag → `copier update` |
| Projektregel | Projektabschnitt in AGENTS.md | Commit |
| persönliche Vorliebe (Sprache, Fragestil) | `~/.claude/CLAUDE.md` (dotfiles) | dotfiles |
| Lesesperren, Freigabe-Schlüssel, `allowed_signers` | `harness setup` (Nutzer-Einstellungen, dotfiles) | einmal je Rechner |
| Ruleset, Agent-Deploy-Key, Workflow-Rechte | `harness setup --repo` (per `gh api`) | einmal je Repo |
| harte Sandbox bzw. Ausnahme für ein Nicht-Framework-Werkzeug | Konfiguration von `harness setup-machine` (managed settings), nie im Projekt | einmal je Rechner |

**Ablauf:**
- **Erzeugen:** `copier copy gh:<user>/harness <projekt>`, dann `just setup`. **Ab Projekt 1** (§13), mit minimalem Template.
- **Update:** `copier update` → `just setup` (enthält `harness sync`) → `harness doctor` → `just check`. Das macht nur du, Commit mit Vermerk `Framework-Update:`.
- **Pack nachträglich hinzufügen:** `copier update --data-file answers.yml`. Mehrfachauswahl lässt sich nicht per `--data` ändern.

**Konfliktarm:**
- Nur `*.jinja` wird gerendert, das justfile bleibt roh, damit `{{ }}` nicht kollidiert.
- `_skip_if_exists` gilt für seeded-Dateien.
- `_preserve_symlinks: true`.
- Der Projektabschnitt in AGENTS.md ist markiert.

**OpenSpec:**
- kein Schema-Fork, CLI optional
- falls genutzt: v2.x installiert Workflow-Skills bzw. Commands je Agent, ab 2.1 standardmäßig global. Wir installieren projektlokal (`--scope project`) und pinnen die Version in `mise.toml`.

**Selbsttest-CI im Framework-Repo:**
- je Pack ein Beispielprojekt erzeugen, `just check` und `gate-probe` ausführen
- Zeilenbudget der CLI (< 1.500 Zeilen) prüfen. Jede neue CLI-Funktion bekommt einen Eintrag im Gate-Budget mit „last catch“.
- `copier update` gegen ein verändertes Projekt
- Beispiel-Spec mit `openspec validate --strict` und einen Archiv-Durchlauf je gepinnter OpenSpec-Version. Das prüft, dass unser Format (IDs, Tabellen, VERIFY) OpenSpec nicht bricht.

**Rückfluss:** Was sich im Projekt bewährt, geht per PR ins Framework-Repo. Ein wöchentlicher CI-Job meldet „Framework veraltet“ und merged nie automatisch.

---

## 8. Pattern-Katalog (konsolidiert)

Spalte „Eigenbau“ verweist auf die Nummern in §9. Quellen in Anhang B.

| Pattern | Was es ist (1 Satz) | Entscheidung | Begründung | Umsetzung (fertige Werkzeuge) | Eigenbau | Quelle |
|---|---|---|---|---|---|---|
| Spec-Driven Development | Erst Verhalten aufschreiben, dann implementiert der Agent. | **anpassen** | Nur „spec-anchored“: dauerhafte Spec plus Deltas. Spec-as-Source (Code aus Spec regenerieren) verworfen, weil Markdown allein driftet. | OpenSpec-Format | #5 | [Q1][Q2][Q17] |
| Executable Specs / Spec by Example / ATDD | Konkrete Beispiele *sind* die Spec, Akzeptanztests entstehen vor dem Code. | **übernehmen (Kern)** | Die Antwort auf „SDD vs. ausführbar“: SDD liefert die Struktur, das Gate die Ausführung. Unit-TDD im Agent bleibt freiwillig. | Testframework + JUnit | #1, #5, #9 | [Q8][Q18] |
| Example Mapping | Je Regel Beispiele, Gegenbeispiele und offene Fragen sammeln. | **übernehmen** | Brücke von der vagen Idee zur Spec, passt zum Fragestil Q1…Qn | – | #5 | [Q19] |
| EARS | Satzschablonen „WHEN … SHALL …“. | **übernehmen (leicht)** | eindeutige Auslöser, Basis für Properties | – | #5 | [Q5] |
| Gherkin/BDD | Given/When/Then, mit Cucumber ausführbar. | **anpassen** | Sprache ja, Glue-Laufzeit nein | – | – | – |
| T/A/I/D-Verifikation | Prüfmethode je Anforderung: Test, Analyse, Inspektion, Demo. | **übernehmen** | trägt Hardware und Homelab mit demselben Gate | KiBot, Wokwi, conftest | #1, #7 | [Q20] |
| Property-based Testing | Invarianten über viele Zufallseingaben. | **übernehmen** | schwer zu faken | Hypothesis, fast-check, proptest | – | – |
| Approval- / Characterization-Tests | Ausgabe gegen freigegebene Datei; Ist-Verhalten vor Änderungen einfrieren. | **übernehmen** | große Ausgaben, Brownfield; Freigabe nur durch dich | ApprovalTests, syrupy, insta | – | – |
| Contract-Tests | Schnittstellenvertrag, beidseitig geprüft. | **anpassen** | Schema-first; Pact ist für Solo zu schwer | JSON-Schema-Validatoren | – | – |
| Mutation Testing | Code absichtlich verfälschen; bleibt der Test grün, prüft er nichts. | **anpassen** | einzige echte Prüfung gegen Alibi-Tests, aber teuer → nur „kritisch“, auf dem Diff, in CI; Embedded-C meist ohne | cargo-mutants (`--in-diff`), mutmut, Stryker, PIT | #13 | [Q21] |
| ADR (MADR-minimal) | Kurze Datei je wichtiger Entscheidung. | **übernehmen (Voll)** | Das „Warum“ bleibt, Agents kippen Entscheidungen nicht still. Nur teuer umkehrbare Entscheidungen. | Markdown | #9 | [Q22][Q23] |
| Y-Statement | Entscheidung in einem Satz. | **übernehmen** | erste ADR-Zeile, kontextsparsam | – | – | [Q24] |
| Decision Log | Übersicht aller Entscheidungen. | **anpassen** | aus ADR-Köpfen generiert | – | #9 | – |
| Design Doc / RFC | Längeres Vorab-Dokument. | **verwerfen** | `proposal.md`/`design.md` im Change genügt | OpenSpec | – | – |
| Weitere Records | Spike-Fazit, Evidence, Runbook, Laborbuch/Bring-up, Postmortem, Changelog | **anpassen** | Spike-Fazit und Evidence im Kern, Runbook/Laborbuch in Packs, Postmortem/Changelog optional. Verworfen: Risk Register, Meeting-Notes, frei wachsende Lessons-Datei („Korrektur → Gate“ statt dessen) | Markdown | – | – |
| Tracer Bullet | Früher dünner Ende-zu-Ende-Pfad aus produktivem Code (wird nicht weggeworfen). | **übernehmen** | Slice-Reihenfolge: das Riskanteste zuerst | – | #8 | [Q25] |
| Walking Skeleton | Kleinste lauffähige Implementierung durch alle Schichten inkl. Build, Deploy, Tests. | **übernehmen** | Pflicht in Voll, in Lite als erster Change empfohlen. Erweitert um „alle Gates beißen nachweislich“. | CI, Deploy-Werkzeug | #10, #12 | [Q26] |
| Spike | Zeitbegrenztes Wegwerf-Experiment. | **übernehmen** | Basteln ohne Prozess | – | – | – |
| Farley 4-Schichten-Akzeptanztests | Testfall → Domänen-DSL → Protocol Driver (echte Schnittstelle) → System. | **anpassen** | Tests überleben Umbauten, ideal für sim/hw. Volle Trennung erst ab ≥ 2 Treibern oder ~5 Akzeptanztests. | pytest, Playwright, pyserial | #15 | [Q27] |
| Architektur-Gerüst vor Implementierung | Grenzen stehen, bevor Agents Code in Massen erzeugen. | **übernehmen (Voll)** | „just enough“: nur teuer umkehrbare Entscheidungen, ≤ 6 Module, 1 Seite | – | #8 | [Q28] |
| Fitness Functions | Automatische Tests für Architektur-Eigenschaften. | **übernehmen (Voll)** | ein Harness ohne ausführbare Regeln ist nur Doku | import-linter, dependency-cruiser, ArchUnit, conftest | – | [Q28] |
| Code Health „10“ | CodeScene-Metrik 1–10; der Hersteller sagt, Agents bräuchten 9,5–10. | **anpassen** | Studie (FORGE 2026, 5.000 Python-Dateien, Refactoring): 5 mittelgroße Modelle mit 8,6–15 Prozentpunkten weniger Fehlern in gesundem Code; **beim getesteten Spitzen-Setup (Claude, agentisch) kleiner, nicht signifikanter Unterschied**. Die „10“ ist Herstellerziel. **Für Opus-Nutzer** rechtfertigen sich Linter-Grenzen vor allem über menschliche Wartbarkeit und billigere Subagents (Sonnet/Haiku). | Linter-Grenzen je Pack (ruff C901/PLR, ESLint complexity, clippy, lizard, jscpd) + „geänderte Dateien nicht schlechter“ | #11 | [Q29][Q30] |
| Kurze AGENTS.md | Wenige, prüfbare Anweisungen; Wissen in Skills. | **übernehmen** | Lange, generierte Dateien kosten mehr ohne Erfolgsgewinn; Agents *befolgen* Kontextanweisungen aber → kurz und prüfbar (Workshop-Paper ICLR 2026 MemAgents) | Kern ≤ 50 + Packs je ≤ 10 + Projekt ≤ 20 Zeilen, `doctor` | #3 | [Q31] |
| Hooks als Frühwarnung, CI als Wahrheit | Hooks geben sofort Feedback, verbindlich ist die Prüfung danach. | **übernehmen** | Hooks gelten nur im Werkzeug und sind umgehbar | Claude-Code-Hooks | #3, #4 | [Q10] |
| Gepinnte Gate-Logik außerhalb des Repos | Prüfcode läuft aus einer versionierten CLI, nicht aus vom Agent änderbaren Dateien. | **übernehmen (neu, Jury)** | sonst kann der Agent die Prüfung selbst abschalten | uv (Git-Installation) | #1–#4 | – |
| Testsperre | Rote Akzeptanztests werden committet; Änderungen brauchen Begründung. | **übernehmen** | Agent „repariert“ sonst den Test | git | #2 | – |
| Unterdrückung nur mit Begründung | `noqa`/`disable` ohne Grund ist ein Lint-Fehler. | **übernehmen (Voll)** | billigster Weg an Linter-Grenzen vorbei | Linter-Konfiguration | #11 | – |
| Second-Model-Review | Ein anderes Modell prüft den Diff. | **übernehmen** | andere blinde Flecken; Pflicht nur bei „kritisch“ | `llm`, Codex-Plugin | #10 | [Q11] |
| Maschinelle Belege | „Fertig“ nur mit grünem Gate und automatisch protokollierten Läufen. | **übernehmen** | gegen „hast du wirklich getestet?“ | – | #4, #7 | – |
| Plan-then-execute | Erst planen, dann ausführen. | **anpassen** | Der Plan ist der OpenSpec-Change, nicht der Plan-Mode | OpenSpec | – | – |
| Small Batches + WIP-Limit | Kleine Changes, höchstens 3 offene. | **übernehmen** | unreviewbare Diffs und liegengebliebene Changes vermeiden | git | #4 | – |
| Gate-Budget „last catch“ | Je Gate notieren, wann es zuletzt etwas fing. | **übernehmen (Voll)** | Ein Gate ohne Fang in 6 Monaten fliegt raus | Markdown | – | – |
| Sitzungsübergabe | Fortschritt steht im Repo. | **übernehmen** | `tasks.md` + `git log` + SessionStart; v6: Übergabe-Block ≤ 10 Zeilen, wird überschrieben | – | #4, #21, #22 | – |
| Ratchet / Baseline | Bestehende Verstöße einfrieren, nur neue verbieten. | **übernehmen** | Migration, Code Health | Baselines der Werkzeuge | – | – |
| Infra-Drift-Erkennung | Live-System gegen Code prüfen. | **übernehmen (Pack, optional)** | braucht einen Runner im Homelab | `tofu plan -detailed-exitcode` | #16 | – |
| Modul-AGENTS.md | kurzer Vertrag je Modulordner | **verwerfen (vorerst)** | Mehr Dateien; die Regeln stehen in `arch/` und werden geprüft. Bei Bedarf ≤ 20 Zeilen. | – | – | – |
| Kontext-Deckel (v6) | Auto-Compaction bei 200k statt ~967k | **übernehmen (sofort)** | 73 % der Cache-Reads entstehen über 200k; netto −8 bis −14 % | `autoCompactWindow` | – | eff. FINAL |
| Kontext-Hinweis-Hook (v6) | `systemMessage` ab 150k | **übernehmen (sofort)** | ohne Signal bleibt der Schnitt ein Appell | UserPromptSubmit | #20 | eff. FINAL |
| Wegwerf-Session je Change (v6) | frische Session je Change, Schnitt nur bei Restarbeit | **übernehmen** | ein Neustart lohnt ab ~15–28 Runden | Worktree-Session | #22 | eff. FINAL |
| Subagent-Default billig + explizite Modelle (v6) | Env-Default Sonnet, eigene Agents mit `model:` | **übernehmen (sofort)** | Opus-Subagents stiegen von 6 % auf 32 % der Kosten; ohne `model:` stille Herabstufung | Env + Agent-Dateien | #23 | eff. FINAL |
| Haiku-Explore (v6) | eingebauten Explore (Opus) durch Haiku ersetzen, read-only | **übernehmen (sofort)** | Haiku unter 100k fast gratis | `agents/Explore.md` | #23 | eff. FINAL |
| Opus schreibt die Gate-Tests (v6) | Planer bzw. `test-writer` auf Opus | **übernehmen** | sonst prüft sich ein billiger Ausführer selbst | §2.4 Schritt 4 | – | eff. FINAL |
| Implementierung als Subagent (v6) | Subagent schreibt den Code | **verwerfen** | kein `/clear`, schlecht steuerbar | eigene Session | – | eff. FINAL |
| Billig implementieren + stark reviewen (v6) | Opus prüft jeden Sonnet-Diff | **verwerfen als Routine** | Break-even ~1,5×, Review-Recall 27–57 % | – | – | eff. FINAL |
| Gegatete Eskalation (v6) | Sonnet zuerst, nach 2× Rot Opus | **Experiment** (n = 8, abwechselnd) | Gleichstand gemessen, Gewinn ungemessen | §6.1 | #26 | eff. FINAL |
| Effort vor Modell (v6) | Modell nur am Start, Effort frei | **übernehmen** | Effort-Wechsel hält den Cache (5.5) | `/effort` | – | eff. FINAL |
| Geld statt Abende (v6) | bei 5-h-Limits Testmonat Ultra | **Option** | 87 % der Limit-Meldungen sind 5-h-Limits | §6.2 | – | eff. FINAL |
| `opusplan`, Agent-Teams (v6) | Opus/Sonnet je Modus; koordinierte Instanzen | **verwerfen** | Cache-Neuaufbau bei jedem Wechsel; ~7× Token | – | – | eff. FINAL |
| Orchestratoren, BMAD-Personas | viele Agents bzw. Rollen-Simulation | **verwerfen** | Solo ist die Abnahme der Engpass | – | – | [Q6] |

---

## 9. Eigenbau-Liste (konsolidiert)

**Aufwand:** S < 1 Abend · M 1–3 Abende · L > 3 Abende.

**Nicht selbst gebaut**, weil fertig vorhanden: OpenSpec, Test-, PBT-, Approval- und Schema-Bibliotheken, Fitness-Werkzeuge, KiBot, Wokwi, conftest, Copier, `llm`-CLI, Ollama.

### MVP = Lite (Reihenfolge, ≈ 10–17 Abende)

| # | Baustein | Art | Aufwand |
|---|---|---|---|
| 1 | **`harness`-CLI: `spec_trace`**: Parser (Z-Prototyp), Lock `{text_hash, change_id}` + Change-Daten, Change-Modus (Y), Modi branch/main/strict, **JUnit-Abgleich über die ID im Testnamen** (inkl. Anzahl parametrisierter Fälle, frischer Bericht), `run-check`, Evidence-Prüfung, `examples`-Export als JSON, Angriffs-Fixtures als Tests | CLI/Gate | **L** |
| 2 | **`harness`: `accept`, `lock-tests` (SSH-Signatur), Pfadprüfung, `push`**: eingebaute Schutzliste, hash-gleiches Archiv, Testsperre ab Sperr-Commit, Signaturprüfung vor dem Testlauf, Kurzliste, `ci.yml`-Prüfung, mini-Heuristik; CI identisch | CLI/Gate | **M** |
| 3b | **Server-Schutz und Agent-Identität**: `harness setup --repo` (Ruleset, Deploy-Key, Workflow-Rechte, Push Protection per `gh api`) **S**; `harness merge` **S**; Agent-Signatur + `prepare-commit-msg`-Trailer **S** | CLI | **M** |
| 3 | **`harness setup`, `sync`, `doctor`**: Freigabe-Schlüssel-Anleitung, `allowed_signers`, Nutzer-Lesesperren, Forge-Deny-Regeln; generated-Dateien; Prüfungen aus §4.2 | CLI | **M** |
| 4 | **`harness hook`**: PreToolUse-Guard, Stop-Stempel, SessionStart (offene Changes, Tasks, `git log`, WIP-Limit) | CLI/Hooks | **S** |
| 5 | Skills `spec` (Example Mapping + Kurz-Intake) und `change`; `just accept/archive` (inkl. Tasks-Prüfung) | Skills/Template | **S** |
| 6 | Copier-Template minimal (Lite-Dateien aus §2.1, CI-Workflow mit Git-Installation von `harness`, mise, Datei-Klassen) + **ein** Pack mit JUnit, ID-Muster und `examples`-Loader | Template | **M** |

### Voll (bei echtem Bedarf, ≈ 10–15 Abende, verteilt)

| # | Baustein | Aufwand |
|---|---|---|
| 7 | `just prove`, `verify-local`-Protokoll, `just evidence` | S |
| 8 | Skills `idee` und `architektur` + Archetypen-Katalog (zuerst die 2, die du brauchst) | M |
| 9 | Skills `atdd`, `adr` + `adr-index` | S |
| 10 | Skill `skeleton` je Archetyp; Subagents `spec-critic`, `test-writer`, `reviewer` (mit explizitem `model:`) + Review-Skript (`implementer` entfällt seit v6) | L |
| 11 | Linter-Grenzen, Begründungspflicht für Unterdrückungen und Pfadregeln für „kritisch“ je Pack | S je Pack |
| 12 | `gate-probe` + Selbsttest-CI im Framework-Repo (copy, update, OpenSpec-Kompatibilität) | M |

### Effizienz (v6; Lite-Teil ≈ 1,5–2 Abende, Details `efficiency/jury/FINAL.md` §7)

| # | Baustein | Stufe | Aufwand |
|---|---|---|---|
| 19 | `harness usage`: Verbrauch aus den Transkripten mit Preistabelle an einer Stelle (inkl. Haiku ×5 über 100k), Meta-Projekte separat, **$ je Commit/Change** (Trailer `Change:`/`Model:`), Anteil der Sessions mit Limit-Meldung, Wochenbericht per SessionStart | Lite, zuerst | S–M |
| 20 | Hook `context-budget` in `harness hook` | Lite | S |
| 21 | SessionStart: Übergabe-Block, aktiver Change, „veraltet“ (erweitert #4) | Lite | S |
| 22 | Auftragskarten + Übergabe-Block in den Skills `spec`/`change`, Feldprüfung in `just accept`, Skill `handoff` | Lite | S |
| 23 | Agent-Vorlagen (`explore.md`, explizite `model:`) + Settings-Teil in `setup`/`sync`, Prüfungen in `doctor` | Lite | S |
| 24 | knappe Gate-Ausgabe im ersten Pack | Lite | S |
| 25 | Branch-Guard („Planer ohne Code-Recht“) + Stop-Check | Ausbau | S |
| 26 | Rot-Zähler in `just check` mit Eskalationshinweis (für das Sonnet-Experiment) | Ausbau | S |

### Ausbau (nur wenn ein Projekt es braucht)

| # | Baustein | Aufwand |
|---|---|---|
| 13 | Mutation auf dem Diff je Pack (CI, nur „kritisch“) + Liste begründeter Ausnahmen | S–M je Pack |
| 14 | Datenschutz-Spur: `just ai`-Profile (Mistral/Scaleway, Bedrock EU mit gepinnten Modellen), `$PRIVATE_DATA_DIR`, MCP-Allowlist; optional fertige `devcontainer.json` (bei managed settings) | M |
| 15 | Farley-DSL- und Treiber-Vorlagen je Pack | M je Pack |
| 16 | Packs Hardware und Homelab (inkl. getrennter Check-Schlüssel, optionaler Homelab-Runner) | M–L je Pack |
| 17 | Skill-Evals (3 Szenarien je Kern-Skill) | M |
| 18 | Optionale Härtung `harness setup-machine` (managed settings mit `--dry-run`/`--remove`) | S |

---

## 10. Migration bestehender Repos (geringe Priorität)

1. In einem Branch die Lite-Dateien übernehmen und `_pack-test` an die vorhandenen Tests mit JUnit-Ausgabe anbinden.
2. Vorhandene OpenSpec-Specs behalten und **IDs per Skript nachrüsten**. Der Change-Modus erzwingt nur Neues, Altbestand wird nur gemeldet.
3. Vor Agent-Änderungen am Bestand Characterization Tests schreiben.
4. Architekturregeln als Ratchet einführen.
5. Doppelte Skill- und Command-Kopien entfernen, AGENTS.md auf ≤ 80 Zeilen kürzen, Stack-Skills in Packs verschieben.

---

## 11. Risiken und bewusste Nicht-Ziele

| Risiko | Gegenmittel |
|---|---|
| Zeremonie frisst Hobbyspaß | Lite als Default, mini-Changes, Spikes, Bausteine erst beim zweiten Bedarf |
| **Abnahme-Müdigkeit** (alles blind akzeptieren) | Abnahme je Change mit Text-Diff, `--wording`; Signaturprüfung statt Blick auf lange Listen; beim Merge eine Kurzzeile |
| Framework-Bau verdrängt Projekte | MVP an einem echten Projekt, Retro nach 4–8 Wochen |
| Trace beweist keine Testqualität | `examples()`, Testsperre, Mutation bei „kritisch“, dein Blick auf die Tests |
| Falsche Sicherheit durch Hooks oder fehlende Einrichtung | Hooks sind Komfort. `doctor` meldet bei jedem Lauf, wenn der Freigabe-Schlüssel keine Berührung verlangt oder schreibende Forge-Zugänge existieren. |
| Gefälschte Vermerke bei blindem Bestätigen | außerhalb des Bedrohungsmodells; optional FIDO2 |
| `harness`-CLI wird selbst ein Pflegeprojekt | nur Standardbibliothek, Budget < 1.500 Zeilen (im Selbsttest geprüft), jede Funktion im Gate-Budget, ein Release-Zweig |
| OpenSpec-Formatwechsel | kein Fork, Kompatibilitätstest im Selbsttest, Version gepinnt |
| Werkzeug- und Preis-Churn | neutraler Kern, halbjährlich neu bewerten, Preise vor jeder Abo-Änderung prüfen |
| Evidence-Müdigkeit bei Hardware | Simulation und Analyse zuerst, `reconfirmed:` bei reinen Wortlaut-Änderungen |

**Abschaltkandidaten für die Retro:** Je Skill und Hook wird gezählt, wie oft er aufgerufen wurde bzw. angeschlagen hat (`harness hook` protokolliert lokal). Nicht genutzt oder nur genervt → streichen. Kandidaten: `spec-critic` bei kleinen Changes, Hook `context-budget` (falls nur nervig: Schwelle hoch), Branch-Guard, Stop-Hook beim Erkunden, Example Mapping für Mini-Features. Bei kleinen normalen Changes können `accept` und `lock-tests` zu **einem** Schritt verschmelzen (erst rote Tests, dann gemeinsame Abnahme von Szenario und Test, eine Berührung).

**Nicht-Ziele:**
- kein eigener Orchestrator, keine Schwärme
- keine BMAD-Personas, keine Cucumber-Laufzeit, keine formalen Methoden
- kein vollständiges arc42, keine C4-Ebenen 3–4
- keine Coverage-Quoten, kein Code-Health-10-Zwang, keine neutrale Architektur-Metasprache
- kein Merge ohne Mensch, kein `apply` durch Agents
- keine Abhängigkeit vom Plan-Mode
- Adapter nur für Claude Code, Codex und OpenCode

---

## 12. Erste Schritte

0. **Abend 0, ≈ 1 Stunde, ohne Harness: Sofort-Maßnahmen aus `efficiency/jury/FINAL.md` §6**, in dieser Reihenfolge:
   (a) **Baseline sichern**: Oktober und November getrennt, $ je Commit (`git log --all --no-merges`) über eine feste Projektmenge, Meta-Läufe separat.
   (b) `~/.claude/settings.json`: `"autoCompactWindow": 200000`, `"env": {"CLAUDE_CODE_SUBAGENT_MODEL": "sonnet"}`; `idleCompaction` nicht anfassen.
   (c) Hook `context-budget` (UserPromptSubmit, Hinweis ab 150k).
   (d) `~/.claude/agents/Explore.md` (Haiku, read-only) und explizites `model:` in allen eigenen Agent-Dateien.
   (e) Start-Kontext mit `/context` unter 35k bringen.
   (f) Gewohnheiten: Übergabe + neue Session bei Hook-Hinweis und Restarbeit, höchstens 2 Opus-Sessions parallel.
1. **Ab dem ersten Abend parallel: ein echtes Projekt in Lite starten.** Bis `harness merge` fertig ist: Ruleset von Hand setzen (öffentliche Repos), Agent pusht nur `agent/*`, du mergst nach manuellem `spec_trace --main`. Jede CLI-Funktion wird an diesem Projekt fertig.
2. **Framework-Repo anlegen**: `harness`-CLI mit `spec_trace` aus dem Z-Prototyp, JUnit-Abgleich über die ID im Testnamen, Angriffs-Fixtures (#1). (4–6 Abende)
3. **`accept`, `lock-tests` mit Signatur, `push`, `setup`, `sync`, Hooks** (#2–#4). Danach `git push --dry-run` aus der Agent-Umgebung testen: Er muss scheitern. (3–5 Abende)
4. **Minimal-Template und ein Pack**, Skills `spec` und `change` (#5, #6). Effizienz-Bausteine #19–#24. Wöchentlich $ je Commit, Wochen- und Sessionspitze notieren. (2–3 Abende + 1,5–2 Abende)
5. **Retro nach 4–8 Wochen:**
   - Abschaltkandidaten streichen.
   - Budget entscheiden (Wechselregel §6.2).
   - Ab Woche 5 das Sonnet-Experiment (§6.1), falls gewünscht.
   - Erst dann Voll-Bausteine für das Projekt, das sie braucht.
   - Die Datenschutz-Spur (#14) einrichten, sobald private Daten ins Spiel kommen.

---

## 13. Konfliktentscheidungen der Jury

| Konflikt | Positionen | Entscheidung |
|---|---|---|
| Drift-Schutz | X: Hash im Test-Marker; Y: keiner; Z: zentrales `trace.lock` | **Z (einstimmig)**, ergänzt um Abnahme je Change mit Diff (Review R1) |
| Archivierungs-Zeitpunkt | Z: vor den Tests; Y/OpenSpec: nach der Umsetzung | **Nach grünem Gate (Y), Abnahme auf dem Delta im Change-Ordner (Z).** Damit gilt: `specs/` = verifiziertes Verhalten, `tasks.md` bleibt aktiv, keine Draft-Ausnahme auf main. |
| Wo läuft die Gate-Logik? | X/Y/Z: Skripte im Repo | **Gepinnte `harness`-CLI außerhalb des Repos** (Review R1). Sonst kann der Agent die Prüfung selbst ändern. |
| Nachweis eines Tests | X/Y/Z: statische Suche | **ID im Testnamen + frischer JUnit-Bericht** (Review R1, Critical R2) |
| Push-Sperre und Abnahme-Schutz | v2: Projekt-`settings.json`; v3: managed settings (Pflicht) + Protokoll außerhalb des Repos; Critical R3: signierte Datensätze im Repo | **v4: Push-Schlüssel mit Berührung/Bestätigung (Pflicht) + SSH-signierte Abnahmen und Sperren im Repo; managed settings optional.** Begründung in §15. |
| Testsperre | v2: ab Push; Qualität und Critical R2: ab Sperr-Commit | **Ab Sperr-Commit mit `Test-Lock:`, von dir signiert; jede spätere Änderung FAIL bis zur neuen Sperre** |
| Architekturregeln | X: `rules.yaml` + Übersetzer; Y/Z: nativ | **nativ (einstimmig)** |
| Rollentrennung Test/Code | Qualität: zusätzlich Commit-Regel „Tests und src nie zusammen“; Pragmatik und Wartbarkeit: nur Testsperre | **Testsperre**; bei „kritisch“ separater `test-writer`. Qualität hat ihre Minderheitsposition zurückgezogen, weil die Sperre ab dem Sperr-Commit mit Signatur umgesetzt ist. |
| Mutation | Qualität: in CI am PR; Pragmatik: nur in strenger Stufe; Wartbarkeit: wöchentlich | **Auf dem Diff in CI, nur bei „kritisch“** |
| `gate-probe` | Qualität: übernehmen; andere: kein Projekt-Tool | **im Framework-Selbsttest und einmal beim Walking Skeleton** |
| Push-Grenze (v5, Nachtrag User) | v4: Agent pusht nie; User: Agent soll Branches pushen, damit CI früh läuft | **Grenze ist „nach `main` bringen“.** Agent pusht `agent/*` mit eigenem Deploy-Key, Ruleset verbietet `main`, Tags, Force-Push und Löschen, Merge nur per `harness merge` mit Berührung. Private Repos ohne Server-Schutz: Fallback v4. |
| FIDO2 | Qualität: Option bzw. Push-Key; Wartbarkeit: weglassen | **Push-Schlüssel mit Berührung (FIDO2) oder Bestätigung (`ssh-add -c`, gratis) ist Pflicht**; er signiert zugleich die Abnahmen |
| Copier ab wann | Pragmatik-Verdict: ab Projekt 2–3; Qualität und Wartbarkeit: ab Projekt 1 | **Ab Projekt 1, minimal (2:1).** Die Pragmatik-Stimme (Vorsitz) **ändert ihre Position in Runde 1 ausdrücklich**: Weil die Gate-Logik jetzt in der versionierten CLI liegt, ist das Template klein, und Kopieren würde genau die Drift erzeugen, die das Framework verhindern soll. *(In v1 stand fälschlich „hat sich angeschlossen“, ohne Begründung.)* |
| Stop-Hook | Y: Stempel; X/Z: Testlauf | **Stempel (2:1)** |
| Stufen | X: L0–L3; Z: Lite/Standard; Y: mini/standard/full | **Projektstufe Lite/Voll × Change-Art mini/normal/kritisch.** „Standard“ heißt jetzt nur noch „Default“. |
| `park`/`wt`/`reap` | Pragmatik: Kern; andere: dotfiles | **dotfiles.** Im Kern nur WIP-Anzeige im SessionStart. |
| Projektregeln, Pack-Wissen | Y: `AGENTS.local.md`/Fragmente; X/Z: in AGENTS.md | **Alles in AGENTS.md**: gerenderte Pack-Blöcke + Projektabschnitt (Codex und OpenCode lesen keine `@`-Importe) |
| OpenSpec-Schema-Fork | Y: Fork; Wartbarkeit: kein Fork | **kein Fork** |
| Datenschutz-Route | Z: OpenRouter Business; X/Y: EU-Anbieter direkt, Bedrock EU | **X + Y (einstimmig)**; Business bleibt Option |
| Budget-Wechsel | X/Z: bei Auslastung unter 30–40 % zu B; Y: Max behalten | **Max behalten. Testmonat B erst bei wöchentlicher Spitze unter ~20 %** (Review R1: B hat nur ~1/5 der Kapazität) |
| Wer implementiert? (v6) | v5: Sonnet-Subagent `implementer`; Effizienz-Jury: Kontext statt Modell | **Opus-Ausführer-Session als Default, Sonnet nur im Experiment mit Opus-Tests; Subagents per Default Sonnet, Suche Haiku** (Konsens, `efficiency/jury/FINAL.md`) |
| `just` vs. `make`, AGENTS.md-Länge | | **`just`; Kern ≤ 50 + je Pack ≤ 10 + Projekt ≤ 20 Zeilen** |

---

## 14. Abweichende Meinungen

**Keine.** Alle drei Juror:innen haben in Runde 2 mit Auflagen zugestimmt, und die Auflagen sind eingearbeitet (§15). Die einzige Minderheitsposition (Qualität: Commit-Trennung von Tests und Code) wurde zurückgezogen. Der Positionswechsel des Vorsitzes zu „Copier ab Projekt 1“ ist in §13 begründet.

**Transparenzhinweis:** Den Schutz von Push und Abnahmen hat der Vorsitz in Runde 3 von „managed settings + lokales Protokoll“ (v3, von Qualität in R2 bestätigt) auf „Push-Schlüssel mit Berührung + signierte Datensätze im Repo“ (Vorschlag Critical R3) umgestellt. Diese Fassung haben Qualität, Wartbarkeit und Critical Reviewer in einer abschließenden Bestätigungsrunde ausdrücklich mitgetragen (`review-qualitaet-r3.md`, `review-wartbarkeit-r3.md`, `review-critical-r4.md`); ihre Präzisierungen stehen in §15 unter „Redaktionelle Präzisierungen“. Begründung in §15.

---

## 15. Änderungsprotokoll

### Version 1 → 2 (Critical Review Runde 1, 33 Einwände)

| # | Schwere | Status | Umgang (1 Satz) |
|---|---|---|---|
| 1 | blockierend | übernommen | Die Gate-Logik läuft aus der gepinnten `harness`-CLI mit eingebauter, nicht verkleinerbarer Schutzliste. Der Angriff „Gate-Code ändern“ steht jetzt in §3.5. |
| 2 | blockierend | übernommen | Lite hat jetzt verbindliche Schichten (Push-Sperre, `harness push` aus deiner Shell, CI mit gepinnter Version). Repo-Hooks sind nicht mehr verbindlich, die Terminal-Prüfung ist als Reibung markiert, das Bedrohungsmodell steht in §3.5. |
| 3 | blockierend | übernommen | Eindeutige Reihenfolge in §2.4: Abnahme auf dem Delta, Archiv erst nach grünem Gate mit Tasks-Prüfung. Die Draft-Ausnahme auf main ist gestrichen. |
| 4 | blockierend | übernommen | Neuer Abschnitt §2.1 „Lite konkret“ mit Dateien, Befehlen, Ablauf und ehrlicher Liste, was Lite nicht schützt. Voll ist nur als Differenz beschrieben, die Stufen-Angaben in §2, §5 und §9 sind abgeglichen. |
| 5 | wichtig | übernommen | `art` steht im Spec-Kopf und im Abnahme-Hash, dazu Pfadregeln für „kritisch“ in Voll. Das mini-Restrisiko ist benannt. |
| 6 | wichtig | übernommen | Der Beleg-Logger heißt jetzt `just prove`, ebenso der Skill. |
| 7 | wichtig | übernommen | „verified“ verlangt einen JUnit-Bericht des Laufs mit „passed“. Die statischen Skip-Muster entfallen. |
| 8 | wichtig | übernommen | `harness examples` exportiert JSON, der Loader ist Pflichtteil jedes Packs. |
| 9 | wichtig | übernommen | Unterdrückung nur mit Begründung (Pack-Vertrag, Voll), neue Unterdrückungen erscheinen in der Push-Liste. |
| 10 | wichtig | übernommen | Konkrete Sandbox- und Deny-Einstellungen in §4.2, `doctor` und `gate-probe` testen `git push --dry-run`. |
| 11 | wichtig | übernommen | Zugangsdaten nach Zweck getrennt (Check-Schlüssel vs. `apply` nur beim Menschen), der Drift-Job braucht einen optionalen Homelab-Runner. |
| 12 | wichtig | übernommen | `AGENTS.local.md` ist gestrichen, Projektregeln stehen im markierten Abschnitt von AGENTS.md. |
| 13 | wichtig | übernommen | Die Lesesperre liegt in den Nutzer-Einstellungen des Hauptprofils, Bedrock-Modelle sind gepinnt, der Budget-Alarm ist Pflichtschritt. |
| 14 | wichtig | übernommen | Abnahme je Change mit Diff und `--wording`, Push-Liste nur bei geschützten Änderungen, Übergabe zusätzlich über `git log`, Abschaltkandidaten mit Zähler. |
| 15 | wichtig | übernommen | Lite ist jetzt auf 8–14 Abende geschätzt. Der Positionswechsel der Pragmatik zu Copier ist in §13 begründet statt behauptet. |
| 16 | Hinweis | übernommen | Mutation ist auf S–M je Pack geschätzt, Embedded-C meist ohne Mutation. |
| 17 | wichtig | übernommen | Alle Preise sind brutto, die Annahme „[redacted]“ ist offen benannt. |
| 18 | wichtig | übernommen | Die Wechselregel hängt jetzt an der wöchentlichen Spitze unter ~20 %, mit kündbarem Testmonat B. |
| 19 | Hinweis | übernommen | Die OpenRouter-Business-Formulierung ist laut Pricing-FAQ abgeschwächt, das AGB-Detail bleibt offen. |
| 20 | Hinweis | angepasst | Spitzen-Setup als „Claude (agentisch)“ ohne exakte Zahl, weil unsere beiden Lesarten des Papers bei der Zahl auseinandergehen. Die Konsequenz für Opus-Nutzer ist ergänzt. |
| 21 | Hinweis | übernommen | Als Workshop-Paper benannt, die Nuance „Agents befolgen Anweisungen“ ist ergänzt. |
| 22 | Hinweis | übernommen | Gemini CLI präzisiert, Antigravity CLI eingeordnet. |
| 23 | Hinweis | übernommen | Review-Kosten offen gerechnet (30 Reviews ≈ 6 €, 100 ≈ 19 €) und zur Change-Art-Regel passend gemacht. |
| 24 | wichtig | übernommen | Kompakte Werkzeugtabelle mit Stand und Quellen in §3.1. |
| 25 | Hinweis | übernommen | Amp ist in §6.1 eingeordnet. |
| 26 | wichtig | übernommen | Spalten „Eigenbau“ und „Quelle“ im Pattern-Katalog, dazu Quellenanhang B. |
| 27 | Hinweis | übernommen | Fehlerpfad, gitleaks, Small Batches, WIP-Limit, Release-Phase und Plan-then-execute aufgenommen, Modul-AGENTS.md begründet verworfen. |
| 28 | Hinweis | übernommen | Mistral Vibe ist als „ohne Leitplanken, nur Datenaufgaben“ gekennzeichnet. |
| 29 | Hinweis | übernommen | Default für `secret` ist „gar nicht“, die GPU ist als unsichere Annahme markiert. |
| 30 | Hinweis | übernommen | Ein Kompatibilitätstest mit `openspec validate --strict` und Archiv-Durchlauf steht im Selbsttest. |
| 31 | wichtig | übernommen | Die Projektstufen heißen jetzt Lite/Voll, „Standard“ nur noch im Sinn von Default. |
| 32 | Hinweis | übernommen | Glossar als Anhang A. |
| 33 | Hinweis | abgelehnt | Die Abschnittsfolge 0–15 ist vom Auftrag vorgegeben. Stattdessen verweist die Kurzfassung direkt auf „Lite konkret“ (§2.1) und „Erste Schritte“ (§12). |

### Version 2 → 3 (Konsens-Runde 1: Qualität Q1–Q9, Wartbarkeit W1–W10, Critical R2 C1–C12)

| # | Schwere | Status | Umgang (1 Satz) |
|---|---|---|---|
| Q1 | blockierend | übernommen | Managed settings per `sudo harness setup-machine` (Pflicht fürs Kernversprechen), FIDO2- bzw. `ssh-add -c`-Push-Key empfohlen, Warnung bei `settings.local.json`. Die Restrisiken stehen offen in §4.2. Einen ConfigChange-Hook haben wir nicht übernommen, weil die managed settings ihn überflüssig machen. |
| Q2 / C5 | blockierend | übernommen | Testsperre ab Sperr-Commit (`just lock-tests`, Vermerk `Test-Lock:`), Datei-Hashes in Lock und Protokoll. `archive` verweigert ohne Sperr-Commit. |
| Q3 | wichtig | übernommen | Protokoll außerhalb von Repo und Sandbox-Schreibrechten. Lock- und Sperr-Änderungen ohne Protokolleintrag sind FAIL mit ausdrücklichem Override. |
| Q4 / C1 | wichtig | übernommen | „CI unveränderbar“ ersetzt durch „zweite Instanz, nicht unbemerkt änderbar“. `harness push` nutzt die installierte Version, prüft `ci.yml` und warnt bei Pin-Abweichung. |
| Q5 / C7 | wichtig | übernommen | `push` und CI erzeugen den JUnit-Bericht frisch. `just check` akzeptiert nur Berichte mit aktuellem Tree-Hash. |
| Q6 / C6 | wichtig | übernommen | ID im Testnamen statt Kommentar-Marker. Bei parametrisierten Tests müssen alle Fälle grün sein und ihre Anzahl muss den Tabellenzeilen entsprechen. |
| Q7 | wichtig | übernommen | Lock speichert `{text_hash, change_id}` je Szenario und `art` je Change. REMOVED fällt nur bei abgenommenem Delta weg. |
| Q8 | Hinweis | übernommen | `harness push` markiert mini-Commits mit neuen Tests ohne Szenario-ID. |
| Q9 | Hinweis | erledigt | Minderheitsposition zurückgezogen (§13), daher kein Eintrag in §14. |
| C1 (Git statt PyPI) | wichtig | angepasst | Installation per Git-URL und Tag, kein PyPI. Statt Commit-Hash empfehlen wir Tag-Schutz im eigenen Repo, weil der Hash den Update-Weg über `copier update` verkompliziert. |
| C2 | wichtig | übernommen | Lock-Änderungen erscheinen immer als Kurzzeile, maschineller Abgleich über das Protokoll. §2.4 ist an §3.5 angeglichen. |
| C3 | – | – | Bestätigung, kein Handlungsbedarf. |
| C4 | Hinweis | übernommen | `packs/<pack>/`, `docs/idea.md` und `just setup` in §2.1 ergänzt. |
| C8 | wichtig | übernommen | Szenarien nur auf echter Hardware laufen als `demo`; `verify-local` schreibt einen JUnit-Bericht mit Tree-Hash als Evidence. |
| C9 | Hinweis | übernommen | `harness run-check <ID> -- <cmd>` als JUnit-Wrapper für `analysis`; `prove` baut darauf auf. |
| C10 | Hinweis | übernommen | Für die Auslastung nur `/usage`, `ccusage` nur für Token. |
| C11 / W6 | wichtig | übernommen | Hooks rufen die installierte CLI auf, kein `uvx` je Aufruf. Bei privatem Framework-Repo ist ein CI-Lese-Token Pflicht, sonst das Repo öffentlich machen. |
| C12 | Hinweis | übernommen | Packs können die Runner-Konfiguration als Schutzpfad ergänzen; als gezielte Täuschung bleibt das außerhalb des Bedrohungsmodells. |
| W1 | wichtig | übernommen | Eine Versionsnummer: Template- und CLI-Tag sind identisch, Pin anheben = `copier update`. `doctor` prüft, dass installierte Version und Projektversion übereinstimmen. |
| W2 | wichtig | übernommen | Konfiguration in TOML (`policy.toml`, `pack.toml`), Frontmatter nur flach. |
| W3 | wichtig | übernommen | Pack-Fragmente werden in AGENTS.md gerendert, Zeilenbudget 50/10/20. |
| W4 | wichtig | übernommen | Neue Datei-Klasse *generated* mit genau einem Schreiber, Tabelle in §5.1. |
| W5 | wichtig | übernommen | Tabelle „Wo ändere ich was?“ in §7. |
| W7 | Hinweis | übernommen | Dev-Modus, SemVer mit `harness migrate`, ein Release-Zweig. |
| W8 | Hinweis | übernommen | Ein echtes Projekt läuft ab Schritt 1 parallel (§12). |
| W9 | Hinweis | übernommen | Formulierung zu OpenSpec-Skills und -Commands abgeschwächt. |
| W10 | Hinweis | übernommen | CLI-Budget < 1.500 Zeilen im Selbsttest geprüft, jede Funktion im Gate-Budget. |

**Ebenfalls geändert:** Bedrock-EU-Sitzungen auf privaten Daten liefen in v3 im Devcontainer, weil die Lesesperre in den managed settings für alle Claude-Sitzungen auf dem Host galt. Der Aufwand für Lite stieg auf 9–15 Abende. *(In v4 korrigiert: Der Devcontainer ist optional und gehört zum Datenschutz-Ausbau #14.)*

### Version 3 → 4 (Konsens-Runde 2: Qualität R2, Wartbarkeit R2, Critical R3; final)

**Entscheidung zum Vorschlag von Critical R3 (signierte Datensätze statt managed settings + lokales Protokoll): übernommen.** Begründung:
1. **Mindestens gleich wirksam:** Fälschen braucht die Berührung bzw. Bestätigung am Schlüssel. Das gilt auch, wenn der Agent die Sandbox abschaltet, und für jedes Werkzeug (Codex, OpenCode). Die Lücke „Write-Tool schreibt ins Protokoll“ (Q-R2-4, C-R3-2) entfällt, weil es nichts mehr zu schützen gibt.
2. **Wirksamer:** CI und ein zweiter Rechner prüfen jetzt dieselben Signaturen. In v3 sah CI das Protokoll nicht, und auf dem zweiten Rechner hätte jede Abnahme einen Override gebraucht.
3. **Einfacher und ohne globale Nebenwirkung:** kein `sudo`, kein Eingriff in fremde Repos, dotfiles, Homelab-Arbeit, `gh` oder Browser-Automation. Der Schlüssel war ohnehin empfohlen und wird jetzt Pflicht (gratis per `ssh-add -c`).
4. **Was schwächer wird:** Ohne managed settings ist die Lesesperre auf private Daten gegen einen Agent, der `settings.local.json` gezielt ändert, nicht hart. Das liegt außerhalb des Bedrohungsmodells, steht als Restrisiko in §4.2, und für Projekte mit privaten Daten empfehlen wir die optionalen managed settings.

| # | Schwere | Status | Umgang (1 Satz) |
|---|---|---|---|
| Q-R2-1 / C-R3-1 | wichtig / Hinweis | übernommen | Jede Änderung an gesperrten Tests ist FAIL bis zur neuen signierten Sperre. `Test-Change-Reason:` dokumentiert nur noch. |
| Q-R2-2 | wichtig | übernommen | Signaturen werden vor dem Testlauf geprüft, Tests laufen mit temporärem `HOME` und ohne `SSH_AUTH_SOCK`. Das Restrisiko „unerwartete Bestätigungsanfrage“ ist benannt. |
| Q-R2-3 / W-R2-2 / C-R3-3 | Hinweis / wichtig / wichtig | übernommen (anders gelöst) | Signierte Datensätze liegen im Repo, also funktionieren Mehrgeräte-Betrieb, Worktrees und CI ohne lokales Protokoll und ohne Override. |
| Q-R2-4 / C-R3-2 | Hinweis / wichtig | übernommen | Das Protokoll braucht keine Schreibsperre mehr. Lesesperren stehen jetzt als Sandbox-Pfade *und* als Read/Edit/Write-Deny. Docker als `excludedCommands` ist als Restrisiko benannt, mit der Empfehlung enger Muster. |
| W-R2-1 / C-R3-4 | wichtig | übernommen | managed settings sind optional, mit `--dry-run`/`--remove`. Die globalen Nebenwirkungen (alle Sitzungen, `~/.ssh`, Netz-Allowlist, Docker, USB) stehen offen in §4.2, Check-Schlüssel liegen in `~/.config/harness/keys/`, `doctor` warnt bei veralteter Einrichtung. |
| C-R3-5 | wichtig | übernommen | MCP, Browser und HTTPS-Tokens: Zugangs-Hygiene als Pflichtpunkt der Einrichtung, generierte Deny-Regeln für schreibende Forge-Werkzeuge, `doctor`-Warnung. Das Restrisiko steht auch in §0. |
| C-R3-6 | wichtig | übernommen | `harness` wird global per Git-URL installiert, nicht über `mise.toml`. Abweichung im selben Major ergibt einen Hinweis, bei anderem Major einen Fehler. |
| W-R2-3 / C-R3-7 | Hinweis | übernommen | Devcontainer nur noch bei aktiven managed settings, im Ausbau #14, ohne SSH- und Credential-Weiterleitung. Der Lite-Aufwand (9–15 Abende) begründet sich durch Signatur, Sperre und Einrichtung. |
| C-R3-8 | Hinweis | übernommen | Das Verschmelzen von `accept` und `lock-tests` bei kleinen Changes steht unter den Abschaltkandidaten. |

---

### Redaktionelle Präzisierungen nach dem Konsens (ohne neue Runde)

| # | Umgang |
|---|---|
| R4-1 | `ssh-add -c` gilt nur mit passphrase-geschützter Schlüsseldatei, `doctor` prüft das; §0 und §4.2 sind präzisiert. |
| R4-2 | Signierte Datensätze tragen eine laufende Nummer und den Hash des Vorgängers, damit sich ältere Sperren nicht zurückspielen lassen (§3.4, §3.5). |
| R4-3 | `just setup` setzt `HARNESS_ALLOWED_SIGNERS` pro Repo automatisch (§4.2). |
| R4-4 | `doctor` prüft, ob `ssh-askpass` vorhanden ist (§5.2). |

---

### Version 4 → 5 (Nachtrag User, 30.11.2026)

| Punkt | Umgang (1 Satz) |
|---|---|
| A Zuordnung der Agent-Sessions | Neuer §4.3: `prepare-commit-msg`-Hook aus `harness` setzt `Co-Authored-By`, `Agent-Session`, `Agent-Tool` und `Change`. Wie die Session-ID zuverlässig ankommt, ist als offen markiert. |
| A Zweiter Signaturschlüssel | Agent-Schlüssel (ohne Bestätigung, je Repo) signiert jeden Agent-Commit; in `allowed_signers` nur mit Namespace `git`, Abnahmen nur mit deinem Freigabe-Schlüssel. Commits ohne deine Signatur brauchen Freigabe vor `main`. |
| A Autor-Identität | Eine Autor-Adresse empfohlen, `doctor` warnt bei zwei. |
| B Push-Grenze | „Nach `main` bringen“ statt „pushen“: Agent pusht `agent/*` (CI läuft früh), Ruleset verbietet `main`, Tags, Force-Push und Löschen, Merge per `harness merge` mit Berührung (§0, §2.1, §2.4, §4.2, §13). |
| B Secrets und Workflows | gitleaks in `just push` (Frühwarnung), Push Protection serverseitig, keine Secrets auf Agent-Branches (Environment mit Required Reviewer, `GITHUB_TOKEN` nur lesend, kein `pull_request_target`), Workflow-Änderungen in der Merge-Liste (§3.5). |
| B Private Repos | Fakten per `gh` (30.11.2026): GuardedSleep und dotfiles öffentlich, `[redacted]` privat. Für private Repos ohne GitHub Pro/Forgejo gilt der Fallback v4 (`harness push`, Agent pusht nicht); GitHub Pro steht in §6.2 nur noch für private Repos. |
| B Eigenbau | Neue Position 3b (Ruleset-Setup, `harness merge`, Agent-Signatur, je S), Lite jetzt 10–17 Abende. |
| B Unverändert | Signaturprüfung der Abnahmen in CI; ein früher Agent-Push kann keine Abnahme vortäuschen. |

### Gegencheck Qualität (R4) zu Version 5

| # | Schwere | Status | Umgang (1 Satz) |
|---|---|---|---|
| 1 | blockierend | übernommen | Rulesets „Restrict creations/updates/deletions“ + „Block force pushes“ auf allen Branches außer `agent/**` und allen Tags, aktiv, Bypass nur Admin. `gate-probe` testet Push auf `main`, `x/y` und Tag mit dem Agent-Schlüssel (§3.5, §4.2). |
| 2 | wichtig | übernommen | Environments und OIDC nur für `main`, Actions dürfen keine PRs erstellen oder genehmigen, `doctor` prüft per `gh api`. Restrisiko „Workflow fordert Schreibrechte an und läuft vor dem Merge“ ist benannt. |
| 3 | wichtig | übernommen | „Bypass gilt je Konto, nicht je Schlüssel“ steht in §4.2; keine weiteren Konto-SSH-Keys auf der Maschine. |
| 4 | wichtig | übernommen | Self-hosted Runner nur über ein `main`-Environment, nie für `agent/*` (§4.2, §5.3). |
| 5 | Hinweis | übernommen | `harness sync` gibt nur den Agent-Schlüssel des aktuellen Repos frei. |
| 6 | Hinweis | übernommen | `just push` verweigert ohne aktives Ruleset. |


### Version 5 → 6 (Effizienz-Nachtrag, 30.11.2026)

Grundlage ist das Effizienz-Verfahren mit drei Teams, drei Verdicts, Critical Review R1/R2 und Konsens: `efficiency/jury/FINAL.md` (Version 3, final). Kernbefund: Kontext statt Modell. Sonnet kostet je Token die Hälfte, braucht in deinen Läufen aber ~1,9× so viele Token (Gleichstand); die Modellwahl bewegt höchstens 5–10 %, Kontext-Deckel und Subagent-Default etwa −20 % je Commit.

| Punkt | Umgang (1 Satz) |
|---|---|
| §0 | „Opus plant, Sonnet implementiert“ → Opus `medium` als Default, Sonnet-Ausführer nur im Experiment; Budget-Zeile mit neuer erster Maßnahme und strengerer Pro-Schwelle. |
| §2.1/§2.4 | Gate-Tests schreibt immer Opus (Planer oder Opus-Ausführer, bei „kritisch“ `test-writer`), nie ein Sonnet-Ausführer; Ausführer ist eine Session, kein Subagent; Review auch bei Diff > 400 Zeilen oder nach Eskalation. |
| §2.5 (neu) | Session-Architektur und Kontext-Disziplin: Planer/Ausführer, Übergabe-Block, Neustart-Regel, Durchsetzung in Desktop ohne `--agent`. |
| §4.3 | Trailer `Model:`, mehrere Session-IDs je Change. |
| §5.2 | `Explore` (Haiku) in Lite, `implementer` entfällt, explizites `model:` für alle Agents, Hook `context-budget`, erweiterte SessionStart- und `doctor`-Prüfungen. |
| §5.3 | knappe Ausgabe von `_pack-test` ist Pflicht. |
| §6.1/§6.2 | Modell-Routing-Tabelle mit Experimentregel; Variante C neu gemessen ([redacted]); Wechselregel: erst Kontext-Maßnahmen, Pro-Test nur bei Woche < 10 % und Session < 20 %, Stufe 2 Ultra (5-h-Limits) bzw. ChatGPT Plus (Wochenlimit). |
| §8/§9 | 12 neue Pattern-Einträge; Eigenbau #19–#26 (Lite +1,5–2 Abende), #10 ohne `implementer`. |
| §11–§13 | neue Abschaltkandidaten; §12 Schritt 0 „Abend 0“ mit Baseline zuerst; Konfliktzeile „Wer implementiert?“. |

---

## Anhang A: Glossar

| Begriff | Bedeutung |
|---|---|
| 3-Wege-Merge | Zusammenführen von Template-Änderungen mit deinen lokalen Änderungen anhand der gemeinsamen Ausgangsversion |
| ADR | Architecture Decision Record: kurze Datei, die eine Entscheidung und ihr „Warum“ festhält |
| Commit-Vermerk (Trailer) | Zeile am Ende einer Commit-Nachricht wie `Test-Change-Reason: …`, maschinell auswertbar |
| Delta-Spec | Spec-Änderung eines Changes (ADDED/MODIFIED/REMOVED) gegen die dauerhafte Spec |
| Fitness Function | automatischer Test für eine Architektur-Eigenschaft |
| Gate | automatische Prüfung, die bei Verstoß rot wird |
| Gate-Stempel | Datei mit dem Fingerabdruck (Tree-Hash) des Stands, für den `just check` zuletzt grün war |
| JUnit-XML | Standardformat für Testergebnisse, das fast alle Testrunner schreiben |
| managed / generated / seeded | Dateien, die `copier update` pflegt / die nur `harness sync` erzeugt / die nach dem Erzeugen dem Projekt gehören |
| ID im Testnamen | Szenario-ID als Teil des Testnamens (`test_S_THERM_01a_…`), damit JUnit-Berichte Test und Szenario verknüpfen |
| managed settings | root-eigene Claude-Code-Einstellungen mit höchstem Vorrang, gelten für alle Sitzungen des Rechners; hier optional |
| Abnahme-Datensatz | TOML-Datei je Change in `openspec/approvals/`, mit deinem Freigabe-Schlüssel per `ssh-keygen -Y sign` signiert |
| Agent-Schlüssel | SSH-Schlüssel ohne Passphrase je Repo: Deploy-Key für `agent/*` und Signatur der Agent-Commits; kann keine Abnahmen signieren |
| Freigabe-Schlüssel | dein SSH-Schlüssel mit Berührung (FIDO2) bzw. Bestätigung (`ssh-add -c`) für Abnahmen, Sperren und Merges nach `main` |
| Ruleset | serverseitige GitHub-Regel für Branches und Tags (z.B. „kein direkter Push auf `main`“); für öffentliche Repos kostenlos |
| Sperr-Commit | Commit mit Vermerk `Test-Lock:`, ab dem die roten Akzeptanztests eines Changes gesperrt sind |
| MCP | Model Context Protocol: Schnittstelle, über die ein Agent externe Werkzeuge anspricht |
| Pack | Stack-spezifische Erweiterung (Lint, Test, Loader, Regeln) |
| Ratchet | Regel „darf nicht schlechter werden“; Altlasten bleiben erlaubt, neue Verstöße nicht |
| Sandbox vs. Hook | Sandbox = Betriebssystem-Sperre für Agent-Befehle (hart); Hook = Skript, das das Werkzeug vor/nach Aktionen aufruft (umgehbar) |
| Spike | zeitbegrenztes Wegwerf-Experiment |
| Walking Skeleton | kleinste lauffähige Version durch alle Schichten inkl. Build, Deploy und Tests |
| Worktree | zweites Arbeitsverzeichnis desselben Git-Repos für einen Change |

## Anhang B: Quellen (Abruf 29.11.2026, soweit nicht anders vermerkt)

- [Q1] OpenSpec-Releases: https://github.com/Fission-AI/OpenSpec/releases
- [Q2] Thoughtworks Radar OpenSpec: https://www.thoughtworks.com/radar/tools/openspec
- [Q3] GitHub Spec Kit: https://github.com/github/spec-kit/releases
- [Q4] Radar Spec Kit: https://www.thoughtworks.com/radar/languages-and-frameworks/github-spec-kit
- [Q5] Kiro Correctness / Pricing: https://kiro.dev/docs/specs/correctness/ · https://kiro.dev/pricing/
- [Q6] BMAD v7.0.0: https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.0.0
- [Q7] Tessl-Review (Sekundärquelle): https://codemyspec.com/blog/tessl-review
- [Q8] Adzic, Specification by Example: https://www.infoq.com/articles/specification-by-example-book
- [Q9] GitHub-Pläne: https://github.com/pricing (Preis nicht geprüft)
- [Q10] Claude Code Doku (Hooks, Sandboxing, Memory, Skills): https://code.claude.com/docs/en/hooks · https://code.claude.com/docs/en/sandboxing · https://code.claude.com/docs/en/memory · https://code.claude.com/docs/en/skills
- [Q11] Codex-Plugin für Claude Code (Sekundärquelle): https://www.mindstudio.ai/blog/openai-codex-plugin-claude-code-cross-provider-review
- [Q12] Amp: https://ampcode.com/free (Sekundär: https://rywalker.com/research/amp-sourcegraph)
- [Q13] Gemini CLI → Antigravity CLI: https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/ · https://developers.google.com/gemini-code-assist/docs/deprecations/code-assist-individuals
- [Q14] Claude-Preise DE: https://claude.com/de-de/pricing · https://www.ssdnodes.com/learn/lang/de/claude-pro-and-max-in-germany-what-you-pay
- [Q15] OpenRouter: https://openrouter.ai/pricing · https://openrouter.ai/docs/guides/features/in-region-routing · https://openrouter.ai/docs/guides/features/zdr · https://openrouter.ai/business/eu
- [Q16] Claude Code auf Bedrock: https://code.claude.com/docs/en/amazon-bedrock · Mistral: https://mistral.ai/pricing · Scaleway: https://www.scaleway.com/en/pricing/model-as-a-service/
- [Q17] Böckeler, SDD-Tools: https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html
- [Q18] Böckeler, TDD im Agent-Loop: https://martinfowler.com/articles/exploring-gen-ai/tdd-in-the-agent-loop.html
- [Q19] Example Mapping (Matt Wynne): https://cucumber.io/blog/bdd/example-mapping-introduction/
- [Q20] NASA Systems Engineering Handbook (Verifikationsmethoden): https://www.nasa.gov/reference/systems-engineering-handbook/
- [Q21] Radar Mutation Testing: https://www.thoughtworks.com/radar/techniques/mutation-testing
- [Q22] Nygard, ADR: https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions
- [Q23] MADR: https://adr.github.io/madr
- [Q24] Y-Statements: https://medium.com/olzzio/y-statements-10eb07b5a177
- [Q25] Tracer Bullets: https://www.artima.com/articles/tracer-bullets-and-prototypes
- [Q26] Walking Skeleton: https://wiki.c2.com/?WalkingSkeleton
- [Q27] Farley, Acceptance Testing for CD: https://www.infoq.com/presentations/acceptance-testing-continuous-delivery
- [Q28] Building Evolutionary Architectures (Fitness Functions): https://www.oreilly.com/library/view/building-evolutionary-architectures/9781492097532/ch02.html
- [Q29] Borg et al., FORGE 2026: https://arxiv.org/html/2601.02200v1
- [Q30] CodeScene-Whitepaper (Herstellerquelle): https://codescene.com/hubfs/whitepapers/AI-Ready-Code-How-Code-Health-Determines-AI-Performance.pdf
- [Q31] Gloaguen et al. (ICLR 2026 Workshop MemAgents): https://arxiv.org/abs/2602.11988
