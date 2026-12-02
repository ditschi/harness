> **Note (English):** This is the original German design document, copied unchanged except for redactions.
> Personal data (own usage/cost figures, private repository names) is replaced with `[redacted]`.
> For an English summary see [OVERVIEW.md](OVERVIEW.md); deviations decided later are listed there.
> Section references like `efficiency/jury/FINAL.md` point to [EFFICIENCY.md](EFFICIENCY.md).

# Jury-Ergebnis: Effiziente Agent-Arbeitsweise (Token- und Limit-Sparen)

Stand 2026-11-30 · **Version 3 – final, Konsens** (nach Critical Review R1/R2 und Bestätigung durch Qualität und Wartbarkeit) · Bezug: Harness `jury/FINAL.md` v5
Jury: Pragmatik (Vorsitz), Qualität & Daten, Wartbarkeit & Einstieg. Vorschläge P, Q, R (anonym). Preise, Einstellungen, Hook-Ausgabe und Desktop-Verhalten hat die Jury am 30.11.2026 an der Anthropic-Preisseite, claude.com/pricing und der Claude-Code-Doku geprüft. Messskripte liefen nur lesend gegen die eigenen Transkripte (nur Aggregate).

---

## 0. Kurzfassung

**Kernfrage: „Billig implementieren + stark reviewen“ oder „gleich das gute Modell“?**
Sonnet 5.5 kostet je Token **auf allen Zeilen genau die Hälfte** von Opus 5.5, auch beim Cache-Lesen. Es spart also nur, solange es höchstens so viel mehr Token braucht:

| Variante | Sonnet lohnt bis Token-Faktor k |
|---|---|
| Sonnet statt Opus, sonst nichts | **< 2,0×** |
| Sonnet + gesperrte Tests (von Opus geschrieben) + Eskalation zu Opus nach 2× Rot | **< ~1,75×** |
| Sonnet + Opus-Review jedes Diffs | **< ~1,5×** |

**Was Sonnet tatsächlich braucht:** Deine Läufe: ~1,9×, also **Gleichstand** ([redacted]). Schwere Aufgaben: 2,5–2,7×, also teurer *und* schlechter. Eng spezifizierte Aufgaben mit gesperrten Tests: ≤ 1,3× ist plausibel, aber **ungemessen**.

Die Umsetzung macht nur 30–50 % deines Verbrauchs aus. Die Modellwahl dort bringt darum **0 bis höchstens ~5–10 % gesamt**. Der Kontext dagegen (Median 225k je Anfrage; ohne Einstellung verdichtet Claude Code erst bei ~967k) und die Opus-Subagents (Oktober 6 %, November 32 % der Kosten) sind die großen Hebel.

**Antwort:** Billig implementieren und stark reviewen lohnt als Prinzip **nicht**. Ein Opus-Review frisst den Preisvorteil, und ein Review findet ohnehin nur 27–57 % der Fehler. Sonnet kann sich nur lohnen, wenn **Opus die gesperrten Tests geschrieben hat**: Dann ersetzt das Gate das Review. Ob es sich dann lohnt, ist offen und wird als Experiment geprüft.

**Regel:** **Default ist Opus `medium`** für Planung und Umsetzung. **Subagents laufen auf Sonnet.** Die Suche macht **Haiku**. Harness-Agents (Tests, Kritik) laufen ausdrücklich auf Opus. **Sonnet als Ausführer** ist ab Woche 5 ein Experiment mit 8 Changes, nur unter diesen Bedingungen: Spec abgenommen, Tests von Opus geschrieben und von dir gesperrt, Dateien benannt. Nach 2× Rot übernimmt Opus. **Review** gibt es nur bei „kritisch“, großem Diff oder nach einer Eskalation, und immer durch ein *anderes* Modell.

**Heute, ≈ 1 Stunde (§6), in dieser Reihenfolge:**
1. **Baseline sichern** (Oktober und November, $ je Commit), *bevor* du etwas änderst.
2. `autoCompactWindow: 200000` und `CLAUDE_CODE_SUBAGENT_MODEL=sonnet` in `~/.claude/settings.json`.
3. Hook-Hinweis ab 150k einrichten.
4. Eigener `Explore` auf Haiku (read-only) und explizites `model:` in jeder eigenen Agent-Datei.
5. Start-Kontext trimmen.

**Erwartung:** etwa **−20 % Limit-Verbrauch je Commit** bei gleicher Arbeit (Spanne −10 bis −30 %), netto nach Mehrkosten durch Compaction. Ziel: Sessions mit Limit-Treffer von ~19 % auf < 10 %. **Max 5x bleibt.** Wenn 5-h-Limits danach noch dominieren, folgt ein Testmonat **Ultra**.

---

## 1. Punkte und warum Best-of

| Vorschlag | Pragmatik | Qualität | Wartbarkeit | **Mittel** |
|---|---|---|---|---|
| P „Kontext ist der Preis“ | 7,20 | 6,70 | 7,0 | **6,97** |
| Q „Planer ohne Code-Recht, Kontext-Deckel“ | 7,35 | 7,35 | 7,4 | **7,37** |
| R „Modell-Ökonomie“ | 6,95 | 6,75 | 6,4 | **6,70** |

Q liegt überall vorn, aber knapp. Keiner ist allein vollständig, daher Best-of: **P:** bestes Messwerkzeug, schlankster Einstieg. Aber falscher Sonnet-Preis, und daran hängt die Kernantwort. **Q:** richtige Preise, klarste Rechnung, Deckel als Sofort-Hebel, Desktop-taugliche Durchsetzung, und vor allem: Opus schreibt die Tests. Dafür mehr Zeremonie. **R:** Subagent-Default als größter Ein-Zeilen-Hebel, Schritt 0, Streichregel. Dafür zwei falsche Regeln, und das Skript fehlt.

## 2. Die richtigen Zahlen

**Messmethode:** Werkzeug: P's `harness_usage.py` mit korrigierten Preisen über `~/.claude/projects/**/*.jsonl`. Zählung: Je Request zählt der vollständigste Streaming-Eintrag. Cache-Writes werden nach `ephemeral_1h`/`ephemeral_5m` getrennt. **Bewertung:** API-Listenpreise in **$** dienen als Gewichtung. Was das Abo-Limit wirklich zählt, ist nicht veröffentlicht; Schritt 0 in §9 prüft das. **€-Werte:** $ × 0,95 × 1,19 (brutto, wie v5).

| je 1 Mio. Token | Input | Output | Cache-Read | Write 5 min / 1 h |
|---|---|---|---|---|
| Opus 5.5 | 4 $ | 20 $ | 0,20 $ | 5 / 8 $ |
| Sonnet 5.5 | 2 $ | 10 $ | **0,10 $** (P: 0,20, falsch) | 2,50 / 4 $ |
| Haiku 5.5 (Alias `haiku`), Prompt ≤ 100k, darüber ×5 | 0,10 $ | 0,50 $ | 0,01 $ | 0,125 / 0,20 $ |

| Kennzahl | Oktober | November (29 Tage) | 28.09.–29.11. |
|---|---|---|---|
| API-Äquivalent | [redacted] | [redacted] | [redacted] |
| Haupt-Sessions | 98 | 150 | 268 |
| **je Haupt-Session inkl. Subagents** | [redacted] | [redacted] | – |
| Subagent-Anteil / davon Opus-Subagents | 29 % / 6 % | 46 % / **32 %** (353 Opus-Läufe statt 53) | 41 % / 26 % |
| Kontext je Request (Haupt), Median | 187k | 242k | 225k |
| Cache-Reads aus Requests > 200k | 73 % | 72 % | 73 % |
| Projekt `sbx-harness` (Meta-Läufe) | 1,2 % | 1,2 % | – |

**Weitere Werte (Gesamtzeitraum):** Kostenanteile: Cache-Read 41 %, Cache-Write 48 %, Output 11 %. Große Neuschreibungen ≥ 50k: ≈ 18 % (Haupt) + 15 % (Subagents) der Kosten. Start-Kontext einer frischen Session: 56k. 113 von 268 Haupt-Sessions überschreiten 200k. Limit-Meldungen laut Briefing-Auswertung: 133 × 5-h-Limit und 19 × Wochenlimit, verteilt auf ~19 % der Sessions.

**Widersprüche aufgelöst:**
- **4,2 und 10,2 Mrd. Cache-Reads je Monat sind beide richtig.** 4,2 Mrd. sind nur Haupt-Sessions im Zwei-Monats-Mittel. 10,2 Mrd. sind der November mit Subagents.
- **Subagent-Anteil 30/39/44 %:** drei verschiedene Größen. Für alle Subagents gilt **41–45 %**.
- **Token-Faktor k:** Das eigene Indiz ~1,9× ist konfundiert (Sonnet lief mit `high`, Opus mit `medium`). Terminal-Bench 4.0 ergibt 2,7×. Q's „1,17“ ist falsch abgeleitet.
- **Die Baseline (Blocker 3):** Der November ist untypisch, aber **nicht durch Harness-Meta-Läufe** (die machen nur 1,2 % aus). Der Sprung kommt aus **Opus-Subagents in normalen Projekten**: 6 % → 32 % der Kosten. Eine Wochensumme gegen November wäre ein geschenktes Ziel, eine gegen Oktober ein unfaires. Deshalb gilt:
  - **Hauptmaßstab ist das API-Äquivalent je Commit**, sobald der Trailer `Change:` steht **je erledigtem Change** (so früh wie möglich umstellen, denn mehr und kleinere Commits senken $ je Commit künstlich). Je Session taugt nicht, weil die Neustart-Regel Sessions künstlich verkürzt.
  - **Feste Projektmenge:** Zähler ($) und Nenner (Commits) laufen über dieselben Projekte, nämlich die mit lokalem Git-Repo (GuardedSleep, Looping Louie, narratty, teddycloud, repo-env usw.; vor der Baseline einmal als Liste festhalten). **Commit** heißt: Nicht-Merge-Commit auf irgendeinem Branch (`git log --all --no-merges`), ab Trailer nur Agent-Commits mit `Change:`.
  - Projekte **ohne** lokales Repo (`ssh-*`, dotfiles, E-Mail-Setup; ≈ 25–30 % der Kosten) stehen separat in $/Woche.
  - **Meta-Läufe** (`sbx-harness`, `…scratch-workspaces…`, zusammen ≈ 1,4–2 % im November) stehen als eigene Zeile. Die Team- und Jury-Läufe vom 30.11. gehören nicht in die Baseline.
  - Ausgewiesen werden **beide** Referenzmonate.

## 3. Session-Architektur

**Grundsatz:** Die Session ist Wegwerfware, das Repo ist das Gedächtnis. Ein Neustart kostet aber ≈ 0,3–0,85 $ (Prefix und Orientierung) und lohnt erst ab ~15–28 weiteren Runden. Deshalb: **eine Session je Change**, nicht je Einzelaufgabe. Geschnitten wird nur, wenn der Hook warnt **und** noch spürbar Arbeit folgt.

| Rolle | Wo (Desktop) | Modell | Schreibt | Lebensdauer |
|---|---|---|---|---|
| **Planer** | Session auf dem Haupt-Checkout | Opus `medium` (`high` bei Architektur) | Delta-Spec, `tasks.md`; **rote Akzeptanztests immer dann, wenn der Ausführer Sonnet ist** | ein Change; wird nach `accept`/`lock-tests` geschlossen |
| **Sucher** (Subagent) | vom Planer/Ausführer | Haiku (eigener `Explore`, read-only) | nichts | ein Auftrag, ≤ 30 Zeilen mit `datei:zeile` |
| **Ausführer** | **neue Desktop-Session mit Worktree-Schalter**, Branch `agent/<id>` | Opus `medium`; Sonnet nur im Experiment (§4) | Code; als Opus auch die roten Tests (wie v5), als Sonnet **nie** Gate-Tests | ein Change, mit Neustarts, danach verworfen |
| `test-writer` (Subagent, kritisch) | vom Planer | **Opus, explizit** | Tests aus abgenommenen Szenarien | ein Auftrag |
| **Reviewer** | Pay-per-Use (v5 §6.1) | anderes Modell | nichts | nur nach §4 |

**Wann zwei Sessions, wann eine:** **Zwei Sessions** (Planer, dann Ausführer im Worktree) gelten bei Changes mit ≥ 3 Auftragskarten, bei mehr als ~50k Kontext nach der Spec oder wenn Sonnet ausführen soll. **Eine Session** reicht bei kleinen normalen Changes: Spec, Abnahme und Code laufen dann in derselben Session. Bei mini gilt das immer (Regressionstest, Fix, `just check`).

**Die Implementierung ist eine eigene Session, nie ein Subagent.** Die Gründe: Ein Subagent hat kein `/clear`. Deine Subagents wuchsen bis 966k. Ein Subagent ist schlecht zu beobachten und zu unterbrechen. Der Planer kann geschlossen werden.

Der kürzere Subagent-Cache (5 min) ist *kein* Grund mehr: Seit `subagentPromptCacheTtl: "1h"` lässt er sich verlängern (Option in §5).

**Übergabe:** ein Block in `tasks.md`, ≤ 10 Zeilen, wird überschrieben statt angehängt. Pfade und Testnamen statt Code, die Historie steht in `git log`. Jede Auftragskarte nennt Ziel, Dateien, Prüfbefehl und Szenario-IDs.
```markdown
<!-- harness:handoff -->
Stand: K1 fertig, K2 halb; S-THERM-01b rot (Grenzfall = Soll). Verworfen: `>=` statt `>` (bricht 01a).
Nächster Schritt: Hysterese aus examples-JSON lesen. Prüfen: just t tests/acceptance/test_therm.py -k S_THERM_01
<!-- /harness:handoff -->
```

**Neustart-Regel:**

| Situation | Aktion |
|---|---|
| Hook meldet ≥ 150k **und** es folgen noch ≥ ~15 Runden (Teilaufgabe fertig, Change nicht) | Übergabe → neue Session bzw. `/clear` → „weiter laut tasks.md“ |
| Hook meldet, aber nur noch 2–3 Schritte | fertig machen, kein Schnitt |
| Pause > 1 h und Kontext > 100k | **nicht fortsetzen**, neue Session mit Übergabe |
| Zweimal dieselbe Korrektur, immer noch falsch | Übergabe → `/clear` → besserer Prompt bzw. Eskalation |
| Irrweg in den letzten Runden | `/rewind` (trifft den vorhandenen Cache) |
| Debugging, Stand schwer aufschreibbar | `/compact <Fokus>`, solange der Cache warm ist |
| Weggehen bei > 200k | nichts tun; `idleCompaction` (Default an) verdichtet vor dem Ablauf des Caches |
| Netz | Bei 200k verdichtet Claude Code automatisch. Mehr als 2 Compactions je Session heißen: Change zu groß geschnitten |

**Durchsetzung in Desktop (geprüft):**
- **Gilt in Desktop:**
  - `~/.claude/settings.json` mit `autoCompactWindow`, `env`, `idleCompaction`, `hooks` und `modelSettings`.
  - Agent-Dateien: Modell, Werkzeuge und `maxTurns` erzwingt Claude Code.
  - Hooks mit Ausgabe per `systemMessage` (laut Doku „on any platform“).
  - Der Worktree-Schalter sowie `/clear`, `/compact`, `/context`, `/usage` und `/rewind`.
- **Nicht darauf bauen:**
  - Statuszeile und `/config`: in Desktop nicht dokumentiert.
  - `/autocompact`: in Desktop nicht belegt, deshalb direkt in `settings.json` eintragen.
  - `claude --agent`: gibt es in Desktop nicht.
  - Settings-Key `agent`: würde *jede* Session umstellen.
- **Planer ohne Code-Recht** ist zunächst Gewohnheit: Planung auf dem Haupt-Checkout, Code nur im Worktree.
  - **Technische Sperre (Ausbau A1, aus Q):** Ein PreToolUse-Guard erlaubt auf dem Haupt-Checkout `Edit/Write` nur unter `openspec/changes/**`, `docs/**` und `tests/acceptance/**`. Ein Stop-Check meldet Änderungen außerhalb davon.
  - Das ist eine Fokus-Hilfe, hart bleibt `harness merge`.
  - Plan-Mode und Deny-Regeln taugen dafür nicht: Plan-Mode sperrt auch `openspec/`, Deny-Regeln kennen keine Ausnahmen und vererben sich an Subagents.

## 4. Modell-Routing

**Modellwahl:** Gewählt wird beim Sessionstart. Ein `/model` mitten in der Session baut den ganzen Cache neu. **Effort** darfst du dagegen jederzeit ändern: Auf den 5.5-Modellen bleibt der Cache erhalten.

| Aufgabe / Change-Art | Bedingung | Modell | Review |
|---|---|---|---|
| Spec, Plan, Architektur, ADR, **rote Akzeptanztests** | immer | **Opus** `medium`/`high` | du nimmst ab und sperrst |
| Debugging (Ursache unbekannt), Concurrency, Embedded-Timing, Migration | immer | **Opus** | – |
| **kritisch** | immer | **Opus** `high` + `test-writer` (Opus) | **Pflicht:** anderes Modell + Mutation (v5) |
| **normal** | Default | **Opus** `medium` | nur nach Review-Politik |
| normal, **Experiment ab Woche 5** | Spec abgenommen **und** Akzeptanztests von Opus geschrieben und von dir gesperrt **und** Dateien benannt | **Sonnet** `medium` (`exec-model: sonnet`) | keins, das Gate prüft |
| **mini** | Regressionstest bzw. bestehende Tests decken den Bereich ab | **Opus `low`** (Effort-Wechsel ist cache-neutral) | keins |
| Suche, Logs, Erkundung (Subagent) | – | **Haiku** | – |
| sonstige Subagents ohne eigenes Modell | – | **Sonnet** (Env-Default) | – |

**Eskalation:** Wenn Sonnet zweimal am selben gesperrten Test scheitert oder 3 Hypothesen verwirft:
1. Übergabe schreiben.
2. Neue Session bzw. `/clear` + `/model opus`. Nach `/clear` kostet der Wechsel nichts extra.
3. Opus übernimmt.
4. Scheitert auch Opus zweimal, geht der Change an dich (v5 §2.4, Schritt 6).

**Review-Politik:**
- **Kein Routine-Review durch Opus.** Es senkt den Break-even auf ~1,5×, hat dieselben blinden Flecken und findet 27–57 % der Fehler. P zitiert dazu eine Studie [arXiv 2603.26458]: Planung bringt +11 Punkte, ein reiner Review-Loop nur +2. Das starke Modell gehört **vor** den Code.
- **Review durch ein anderes Modell** (Pay-per-Use), mit dem Auftrag „gegen Spec, skip style, ≤ 5 Funde“, in genau drei Fällen:
  - bei „kritisch“,
  - bei einem Diff > 400 Zeilen,
  - bei einem Change, der **erst nach Eskalation** grün wurde.

**Experiment Sonnet-Ausführer (ab Woche 5, n = 8 Changes):**
- **Warum erst ab Woche 5:** Kontext- und Subagent-Hebel sollen vorher laufen, sonst misst man zwei Hebel zugleich.
- **Zuweisung:** Geeignete Changes (Bedingungen erfüllt) werden **abwechselnd** Opus und Sonnet zugewiesen, bis je 8 erreicht sind. So bekommt Sonnet nicht nur die leichten Fälle.
- **Vergleich:** Median des API-Äquivalents je Change. **Im Sonnet-Pfad zählen die Opus-Kosten für Planer und Gate-Tests mit**, sonst sieht Sonnet besser aus, als es ist. Bei n = 8 liegt die 85-%-Schwelle im Rauschen. Das ist eine Tendenz, und bei Gleichstand bleibt Opus der Default.
- **Behalten**, wenn alle drei Bedingungen gelten:
  - Sonnet kostet je Change ≤ 85 % von Opus,
  - Eskalationen ≤ 2 von 8,
  - keine zusätzlichen Reverts bzw. `fix:` am selben Code innerhalb von 14 Tagen.
- **Sonst** gilt dauerhaft Opus, und `exec-model:` fällt weg.

**Nicht empfohlen:** `opusplan` (Modellwechsel bei jedem Moduswechsel), Haiku als Code-Schreiber, Open-Weight- oder Pay-per-Use-Ausführer, Agent-Teams fürs Coding (~7× Token). Das Advisor-Tool nur beobachten.

## 5. Kontext-Disziplin

| # | Regel | Einstellung / Mechanismus | Netto-Wirkung (geschätzt, gesamt) |
|---|---|---|---|
| K1 | **Harter Deckel** | `"autoCompactWindow": 200000` (settings.json). Ein `modelSettings.<modell>.autoCompactWindow` in derselben Datei hat Vorrang, deshalb prüfen | Reads −30 bis −45 % ≈ −12 bis −18 % gesamt. **Abzüglich** Mehrkosten je Compaction (Summary, neu geschriebener Prefix + Summary zum 1-h-Preis, Neu-Exploration, weil nur 5 Dateien zurückkommen) ≈ 0,6–1 $ je Compaction, also +3 bis +5 % → **netto −8 bis −14 %** |
| K2 | **Hinweis ab 150k** (sofort) | Hook `context-budget` (§6, Schritt 3): `systemMessage` beim Überschreiten von 150k, dann alle +50k; Warnung vor kaltem Resume > 100k | macht K1 und die Neustart-Regel sichtbar statt zum Appell |
| K3 | **Subagents per Default Sonnet** | `"env": {"CLAUDE_CODE_SUBAGENT_MODEL": "sonnet"}` ohne `_FORCE`. **Grenzen laut Doku:** Ein `model`-Parameter beim Aufruf und `model:` in der Agent-Datei haben Vorrang. Der eingebaute **Explore** und **Plan** bleiben unberührt | Opus-Subagents ≈ 26–32 % × ½ / k → **−1 bis −13 %** (k = 1,9 bis 1,0). Die Woche-1-Prüfung misst k |
| K4 | **Explizites `model:` in jeder eigenen Agent-Datei** | `test-writer`, `spec-critic`: `opus`; `reviewer`: Claude-Teil `opus`, Review läuft im Fremdmodell; `Explore`: `haiku`. `doctor` meldet ein fehlendes `model:` | verhindert die stille Herabstufung durch K3 (Blocker 2) |
| K5 | **Eigener Explore auf Haiku, read-only** | `~/.claude/agents/Explore.md` (§6), Werkzeuge nur `Read, Grep, Glob` | Suche fast gratis. Risiko: Opus sucht nach schwacher Haiku-Suche selbst nach (Woche-1-Prüfung) |
| K6 | **Start-Kontext trimmen** (56k → < 35k) | `/context`; MCP-Server (Home Assistant, Browser) und Plugins in Coding-Projekten aus; CLAUDE.md/AGENTS.md und Memory kurz | ≈ −2 % plus billigere Neustarts |
| K7 | **Knappe Gate-Ausgabe** | `just check`/`just t`: grün 1 Zeile, rot ≤ 40 Zeilen, volles Log nach `build/check.log` | −2 bis −5 % |
| K8 | **Parallelität** | höchstens 2 Opus-Sessions gleichzeitig; Planer nach `accept` schließen. Faktisch heißt das: ein Change in Planung und einer in Ausführung, oder zwei in Ausführung | trifft das 5-h-Limit (133 von 152 Meldungen) |
| K9 | **Modell nur am Start, Effort frei; `idleCompaction` an** | Default lassen, **nicht** `false` (R verworfen) | kein Cache-Neuaufbau, kein Kaltstart |
| K10 | **Option, nicht Default:** `subagentPromptCacheTtl: "1h"` | erst ab Woche 3 testen, wenn E1 zeigt, dass Subagent-Neuschreibungen (heute ≈ 15 %) durch Pausen > 5 min entstehen | 1-h-Writes kosten das 1,6-Fache; lohnt nur bei langen Wartezeiten |

**Gesamterwartung:** Die Teilwirkungen überlappen und werden darum nicht addiert. Netto ≈ **−20 %** je Commit, Spanne **−10 bis −30 %**. Den unteren Rand bestimmen k (K3) und die Compaction-Mehrkosten (K1), den oberen der Schwanz der langen Sessions. −50 % sind ohne weniger Arbeit nicht seriös.

## 6. Sofort-Maßnahmen ohne Harness (≈ 1 Stunde, in dieser Reihenfolge)

1. **Baseline (15 min).**
   - P's Skript `efficiency/jury/proposals/P/messung/harness_usage.py` kopieren und in Zeile 11 korrigieren: `'sonnet': (2, 10, .10, 2.5, 4), 'haiku': (.10, .50, .01, .125, .20)`. Die Haiku-Stufe über 100k kennt das Skript noch nicht (E1); das ist vernachlässigbar, solange kaum Haiku läuft.
   - Für **Oktober und November getrennt** laufen lassen: `python3 harness_usage.py 2026-10-01 2026-10-31`. Die Zeile `sbx-harness` notierst du separat.
   - Feste Projektmenge festlegen (Repos mit lokalem Git, §2) und je Repo und Monat zählen: `git log --all --no-merges --since=2026-10-01 --until=2026-10-31 --oneline | wc -l`. $ der Projektmenge geteilt durch Commits ergibt **$ je Commit**. Projekte ohne Repo und Meta-Läufe notierst du separat.
2. **`~/.claude/settings.json` (5 min).**
   - Ergänzen um `"autoCompactWindow": 200000` und `"env": { "CLAUDE_CODE_SUBAGENT_MODEL": "sonnet" }`.
   - Steht unter `modelSettings` ein älterer `autoCompactWindow`-Wert, diesen löschen.
   - `idleCompaction` nicht anfassen.
3. **Hook `context-budget` (15 min).** Datei `~/.claude/hooks/context-budget.py`:
   ```python
   #!/usr/bin/env python3
   import json, sys, os
   try:
       d = json.load(sys.stdin); ctx = 0
       with open(d["transcript_path"], "rb") as f:          # nur das Dateiende lesen (~200 KB)
           f.seek(max(0, os.path.getsize(d["transcript_path"]) - 200_000))
           tail = f.read().decode("utf-8", "ignore").splitlines()
       for line in reversed(tail):
           try: e = json.loads(line)
           except ValueError: continue
           u = (e.get("message") or {}).get("usage")
           if e.get("type") == "assistant" and u:
               ctx = u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0); break
       state = os.path.expanduser(f"~/.cache/context-budget/{d['session_id']}")
       os.makedirs(os.path.dirname(state), exist_ok=True)
       last = int(open(state).read()) if os.path.exists(state) else 0
       step = ctx // 50000
       if step < last:                                      # nach Compaction/`/clear`: zurücksetzen
           last = step; open(state, "w").write(str(step))
       if ctx >= 150000 and step > last:
           open(state, "w").write(str(step))
           print(json.dumps({"systemMessage": f"Kontext {ctx//1000}k: Folgt noch spürbar Arbeit, Übergabe in tasks.md schreiben und neue Session starten."}))
   except Exception:
       sys.exit(0)                                          # ein Hinweis-Hook darf nie stören
   ```
   Eintrag in `settings.json`: `"hooks": {"UserPromptSubmit": [{"hooks": [{"type": "command", "command": "python3 ~/.claude/hooks/context-budget.py"}]}]}`. Der Zustandsordner `~/.cache/context-budget/` wächst um eine winzige Datei je Session; gelegentlich leeren genügt.
4. **Agent-Dateien (10 min).**
   - `~/.claude/agents/Explore.md` anlegen:
     ```yaml
     ---
     name: Explore
     description: Schnelle read-only Suche in der Codebasis; Antwort ≤ 30 Zeilen mit datei:zeile
     model: haiku
     tools: Read, Grep, Glob
     maxTurns: 25
     autoCompactWindow: 100000
     omitClaudeMd: true
     ---
     Suche nur. Antworte knapp: Fundstelle (datei:zeile) und eine Zeile Einordnung je Fund.
     ```
   - In **allen vorhandenen** eigenen Agent-Dateien (`~/.claude/agents/`, `.claude/agents/` der Projekte) ein explizites `model:` setzen: Kritiker, Tester und Reviewer auf `opus`, sonst passend.
   - Dort außerdem `autoCompactWindow: 200000` eintragen. Ob Subagents das globale Fenster erben, ist **nicht ausdrücklich belegt**, deshalb steht der Wert lieber explizit da.
5. **Start-Kontext (10 min).** In einer frischen Session `/context` öffnen und nicht benötigte MCP-Server und Plugins für Coding-Projekte abschalten. Ziel: < 35k.
6. **Gewohnheiten:**
   - Bei Hook-Hinweis und spürbarer Restarbeit: Übergabe, neue Session.
   - Nach > 1 h Pause keine Session über 100k fortsetzen.
   - Höchstens 2 Opus-Sessions gleichzeitig.
   - Bei Limit-Meldung einen Strich in `~/limit-log.txt` setzen (Datum, 5 h oder Woche), bis E1 das automatisch zählt.
7. **Nach 1 Woche (10 min):** P's Skript erneut laufen lassen und prüfen:
   - Anteil Opus-Subagent-Läufe (Ziel < 15 %).
   - Requests und $ je Sonnet-Subagent-Lauf gegenüber November. Das ist das k aus K3.
   - Haiku-Läufe vorhanden?
   - Wie oft sucht Opus nach einem Explore selbst nach?

## 7. Änderungen am Harness v5 (`jury/FINAL.md`)

| § | Änderung |
|---|---|
| §0 „Claude Code + Opus?“ | → „**Opus `medium` plant, schreibt die Akzeptanztests und setzt um. Gespart wird über kleine Kontexte und billige Subagents (Sonnet, Suche Haiku).** Sonnet als Ausführer nur im Experiment und nur mit Opus-Tests. Review nur bei kritisch, großem Diff oder nach Eskalation, durch ein anderes Modell.“ |
| §2.1 Ablauf | Schritt 3 (rote Tests): **Gate-Tests schreibt immer Opus**, also der Planer oder, solange der Ausführer Opus ist, auch der Ausführer (wie v5). Ist der Ausführer Sonnet, schreibt sie der Planer; Abnahme und Sperre dann in einem Termin. Schritt 5: Ausführer-Session (bei ≥ 3 Karten bzw. Sonnet im Worktree). Hinweis: „Eine Session je Change, Schnitt bei Hook-Hinweis + Restarbeit“ |
| §2.3 Rollen | neu: Planer und Ausführer als Sessions, Sucher als Subagent (§3) |
| §2.4 Schritt 1 / SessionStart | `tasks.md` mit Auftragskarten, Übergabe-Block, optional `exec-model:`. SessionStart zeigt zusätzlich Übergabe-Block, aktiven Change (Branch `agent/<id>`) und „Übergabe veraltet“, auch bei `clear`/`compact` |
| §2.4 Schritt 4 | „Der Agent schreibt rote Tests“ präzisiert: eine Opus-Session (Planer oder Opus-Ausführer) bzw. bei „kritisch“ `test-writer` (Opus); **nie ein Sonnet-Ausführer** |
| §2.4 Schritt 5–7 | Ausführer nach §4. Fehlerpfad: Sonnet 2× rot → Opus in neuer Session; Opus 2× rot → an dich. Review nach §4 |
| §4.3 Trailer | Ein Change kann mehrere Session-IDs haben, die Zuordnung läuft über `Change:`. Trailer `Model:` für die Auswertung |
| §5.1 / §5.2 | Subagent `implementer` entfällt (wird Ausführer-Session). **Alle** Harness-Agent-Dateien tragen explizit `model:` (`test-writer`/`spec-critic`: opus) und `autoCompactWindow: 200000`. Neu in Lite: `explore.md` (Haiku, read-only), Hook `context-budget`. `doctor` prüft `autoCompactWindow` ≤ 200k, `model:` in jeder Agent-Datei, Explore-Override und keine Nicht-Coding-MCPs im Projekt |
| §5.3 Packs | Pflicht: knappe Ausgabe von `_pack-test` |
| §6.1 | „Implementierung: Sonnet als Subagent“ → „Opus-Session; Sonnet nur nach Experiment“. Subagents per Default Sonnet. Höchstens 2 Opus-Sessions parallel |
| §6.2 | Variante C → API-Äquivalent **[redacted]**. Fremdreview ≈ 10–20/Monat ≈ 2–4 €. Ergänzung „Kontext-Disziplin netto −10 bis −30 %“. **Wechselregel, erste Maßnahme:** statt „Sonnet-Routing einschalten“ jetzt „**Deckel + Hook + Subagent-Default + Explore, 4 Wochen messen**“. **Pro-Testmonat** nur, wenn die Wochenspitze < 10 % **und** die Sessionspitze < 20 % (aus R; v5's „< 20 %“ ist bei 1/5 der Session-Kapazität zu lax). **Stufe 2:** Haben nach 4 Wochen noch > 10 % der Sessions Limit-Meldungen, überwiegend 5-h-Limits → Testmonat **Ultra** (200 $; laut claude.com/pricing „10× Pro“ je Woche, also nur ~2× die Wochenkapazität von Max 5x, und **ohne 5-h-Limit nur für verifizierte Konten**; ≈ +107 € brutto, vor Buchung prüfen). Ultra ist *nicht* das frühere Max 20x: Es hilft gegen 5-h-Limits, kaum gegen das Wochenlimit. Überwiegt das Wochenlimit → ChatGPT Plus als Überlauf |
| §8 / §11 | Pattern aus §8. Abschaltkandidaten: Hook (Schwelle hoch, falls nervig), Branch-Guard |
| §12 Schritt 4 | „Sonnet-Routing einschalten“ → „Sofort-Maßnahmen dieses Dokuments, an Abend 0 vor allem anderen“ |

**Eigenbau** (S < 1 Abend · M 1–3 · L > 3):

| # | Baustein | Stufe | Aufwand |
|---|---|---|---|
| E1 | **`harness usage`**: P-Skript mit Preistabelle an *einer* Stelle (inkl. Haiku ×5 über 100k), Sidechains zu Subagents, Meta-Projekte als eigene Zeile, **$ je Commit/Change** (Trailer `Change:`/`Model:`), **Limit-Meldungen** (Transkript-Einträge „hit your session/weekly limit“ → Anteil Haupt-Sessions mit ≥ 1 Meldung). Bericht einmal je Woche automatisch per SessionStart | Lite, zuerst | S–M |
| E2 | Hook `context-budget` aus §6 in `harness hook` übernehmen (+ kaltes Resume) | Lite | S |
| E3 | SessionStart: Übergabe-Block, aktiver Change, „veraltet“ (erweitert v5 #4) | Lite | S |
| E4 | Auftragskarten und Übergabe-Block in den Skills `spec`/`change`, Feldprüfung in `just accept`, Skill `handoff` | Lite | S |
| E5 | Agent-Vorlagen (`explore.md`, explizite `model:`) + Settings-Teil in `harness setup`/`sync`, Prüfungen in `doctor` | Lite | S |
| E6 | knappe Gate-Ausgabe im ersten Pack | Lite | S |
| A1 | Branch-Guard (Haupt-Checkout-Allowlist) + Stop-Check | Ausbau | S |
| A2 | Rot-Zähler in `just check` (`.git/harness/fails/<branch>`) mit Eskalationshinweis | Ausbau (mit Sonnet-Experiment) | S |

Lite wächst um **≈ 1,5–2 Abende**. Dafür entfällt aus v5 #10 der Subagent `implementer`. Für die Sofort-Maßnahmen (§6) musst du nichts bauen.

## 8. Neue Einträge für den Pattern-Katalog

| Pattern | Was | Entscheidung | Begründung | Umsetzung | Quelle |
|---|---|---|---|---|---|
| Kontext-Deckel | Auto-Compaction bei 200k statt ~967k | **übernehmen (sofort)** | 73 % der Reads über 200k; netto −8 bis −14 % | `autoCompactWindow` | Doku model-config; Messung |
| Kontext-Hinweis-Hook | `systemMessage` ab 150k | **übernehmen (sofort)** | Ohne Signal bleibt der Schnitt ein Appell | UserPromptSubmit | Doku hooks; P, R |
| Wegwerf-Session je Change | frische Session je Change, Schnitt nur bei Restarbeit | **übernehmen** | Neustart lohnt ab ~15–28 Runden | Worktree-Session, Übergabe | P, Q, R |
| Übergabe-Block | ≤ 10 Zeilen Stand in `tasks.md`, überschrieben | **übernehmen** | billiger und prüfbarer als Compaction | E3, E4 | P, Q |
| Subagent-Default billig + explizite Modelle | Env-Default Sonnet, eigene Agents mit `model:` | **übernehmen (sofort)** | Opus-Subagents 6 % → 32 %; ohne explizites `model:` stille Herabstufung | Env + Agent-Dateien + `doctor` | R; Critical R1 |
| Haiku-Explore read-only | eingebauten Explore (Opus) ersetzen, ohne Bash | **übernehmen (sofort)** | Haiku < 100k fast gratis | `agents/Explore.md` | P, Q |
| Opus schreibt die Gate-Tests | Planer/`test-writer` (Opus) schreibt rote Akzeptanztests | **übernehmen** | sonst prüft sich der billige Ausführer selbst | v5 §2.4 Schritt 4 | Q; Critical R1 |
| Implementierung als Subagent | Subagent schreibt den Code | **verwerfen** | kein `/clear`, schlecht steuerbar, Läufe bis 966k | eigene Session | alle |
| Billig implementieren + stark reviewen | Opus prüft jeden Sonnet-Diff | **verwerfen als Routine** | Break-even ~1,5×, Review-Recall 27–57 %, Review-Loop +2 gegenüber Planung +11 | – | P, Q, R |
| Gegatete Eskalation (Sonnet-Ausführer) | Sonnet zuerst, nach 2× Rot Opus | **Experiment** (n = 8, ab Woche 5) | eigener Lauf zeigt Gleichstand, Gewinn ungemessen | §4 | Q, R |
| Effort vor Modell | Modell nur am Start, Effort frei (mini: Opus `low`) | **übernehmen** | Effort-Wechsel hält den Cache (5.5) | `/effort` | Doku prompt-caching |
| Knappe Tool-Ausgabe / schlanker Start | Gates kurz, MCP/Plugins aus | **übernehmen** | jede Zeile wird jede Runde gelesen | Pack-Pflicht, `/context` | alle |
| Planer ohne Code-Recht | Haupt-Checkout plant, Code im Worktree | **anpassen**: Gewohnheit, Guard als Ausbau | Fokus, kleiner Kontext | A1 | Q |
| Geld statt Abende | bei 5-h-Limits Testmonat Ultra | **Option (Stufe 2)** | 87 % der Meldungen sind 5-h-Limits; Ultra (verifiziert) ohne 5-h-Limit, Woche nur ~2× Max 5x | v5 §6.2 | R |
| `opusplan` / Agent-Teams / Advisor | – | **verwerfen / verwerfen / beobachten** | Cache-Neuaufbau / ~7× Token / Effekt im Rauschen | – | alle |

## 9. Messung nach 4–8 Wochen

**Schritt 0** (einmalig, 2 × 30 min, aus R): Prüft, ob Cache-Reads das Abo-Limit belasten.
1. In einer warmen Session mit ~300k den **Session-Balken** in `/usage` notieren.
2. 60 Mini-Prompts senden („antworte nur OK“) und das Delta notieren.
3. Dasselbe in einer frischen Session (~50k) wiederholen.
4. Den ganzen Ablauf ein zweites Mal machen.

Deutung: Ein Unterschied **< 2 Prozentpunkte** gilt als „unentschieden“. Ist das Delta bei 300k deutlich größer, gilt „Limit ≈ API-Äquivalent“. Ist es gleich, wirken K1/K2 vor allem auf die Qualität, K3–K6 sparen weiter über Writes und Output.

**Wöchentlich** (automatisch per E1, bis dahin das Skript monatlich): Kennzahlen **ohne** `sbx-harness`, Meta-Läufe als eigene Zeile.

| Kennzahl | Ausgang Oktober / November | Ziel nach 4–8 Wochen | wenn verfehlt |
|---|---|---|---|
| **API-Äquivalent je Commit** (Hauptmaßstab; ab Trailer je Change) | aus §6, Schritt 1 | **−20 %** gegenüber November, nicht über Oktober | Hook-Schwelle 120k, Guard A1, K10 testen |
| Haupt-Sessions mit ≥ 1 Limit-Meldung (E1 bzw. Strichliste) | ~19 % | **< 10 %** | Parallelität prüfen → Testmonat Ultra bzw. ChatGPT Plus |
| Opus-Anteil an Subagent-Kosten | 21 % / 70 % | **< 25 %** | `model: opus` in Agent-Dateien prüfen; Aufrufe mit Opus-Parameter zählen |
| $ und Requests je Sonnet-Subagent-Lauf | Nov.: [redacted] | nicht höher | K3 für Analyse-Agents zurücknehmen (explizit Opus) |
| Kontext-Median / p90-Spitze Haupt-Session | 187k–242k / ~555k | **< 120k / ≤ 250k** | Deckel in `modelSettings` prüfen |
| Compactions je Session | – | ≤ 2 bei 90 % der Sessions | Changes kleiner schneiden |
| Start-Kontext | 56k | **< 35k** | `/context` erneut |
| Experiment Sonnet-Ausführer (ab Woche 5) | – | Median ≤ 0,85 × Opus je Change (inkl. Opus-Planer/Tests, abwechselnd zugewiesen), ≤ 2/8 Eskalationen, keine Mehr-Reverts | Sonnet-Ausführer streichen |

**Nach 8 Wochen** (eine halbe Stunde) wird entschieden: Hook-Schwelle anpassen, Guard bauen oder nicht, Sonnet-Experiment behalten oder streichen, Ultra testen oder nicht.

## 10. Konfliktentscheidungen, Risiken, offene Punkte

| Konflikt | Entscheidung | Begründung |
|---|---|---|
| Kontextgrenze 150k vs. 200k | **200k** automatischer Deckel, **150k** Hook-Hinweis. Kein Deckel unter 150k | 150k als Deckel bringt nur ~8 Punkte mehr Reads, aber häufiger Compaction mitten in der Arbeit und mehr Writes |
| Env-Variable vs. Modelle je Agent (Blocker 2) | **beides:** Env-Default Sonnet **und** explizites `model:` in jeder eigenen Agent-Datei, `doctor` prüft | Den großen Posten bilden Ad-hoc-Subagents ohne Datei (general-purpose); die erreicht nur die Env-Variable. Harness-Agents schützt das explizite `model:` (es hat Vorrang) |
| Wer schreibt die Gate-Tests (Blocker 1) | **immer Opus** (Planer bzw. `test-writer`), du sperrst | sonst prüft sich der billige Ausführer selbst |
| Baseline (Blocker 3) | **$ je Commit/Change**, Oktober **und** November ausgewiesen, ohne `sbx-harness` | November ist durch Opus-Subagents untypisch, nicht durch Meta-Läufe (1,2 %); je Session verzerrt durch Neustarts |
| Sonnet-Ausführer als Regel (v1) | **Experiment ab Woche 5**, Default Opus | eigener Lauf ergibt Gleichstand; Hebel getrennt messen |
| Haiku für mini-Changes | **nein**; mini macht Opus `low` | kleiner Gewinn, Terminal-Bench 39 % gegen 62 %, ×5 über 100k |
| Opus-Review je Sonnet-Change (R) | **nein** | frisst den Vorteil, gleiche blinde Flecken |
| `idleCompaction: false` (R) | **nein, Default an** | verdichtet vor dem Cache-Ablauf |
| Zwei Sessions je Change | **nur bei ≥ 3 Karten, > 50k nach Spec oder Sonnet** | sonst reine Zeremonie |
| A/B (P) vs. keiner (Q) | **n = 8 je Arm, abwechselnd zugewiesen, nur für das Sonnet-Experiment**, sonst Vorher/Nachher je Commit | Statistik ist das nicht, eine Tendenz genügt |
| Ersparnis | **≈ −20 %** je Commit, Spanne −10 bis −30 % | netto nach Compaction-Mehrkosten und k |
| Werkzeugneutralität | Kern im Repo: Übergabe-Block, Karten, knappe Gates. Settings, Hooks und Agent-Dateien in der Werkzeug-Schicht (`harness sync`) | Codex/OpenCode lesen dieselbe `tasks.md` |

**Risiken:** **Abo-Gewichtung unbekannt:** Schritt 0 klärt sie. **k bei Analyse-Subagents:** kann K3 auf ≈ 0 drücken. Gegenmittel: Woche-1-Prüfung, Analyse-Agents gezielt auf Opus. **Opus übergibt beim Aufruf `model: opus`** und umgeht K3: Wird gezählt, ggf. per Hinweis in AGENTS.md. **Deckel und Compaction-Writes:** netto eingerechnet; zu viele Compactions sind ein Schnitt-Signal. **Hook-Lärm:** Er meldet nur bei Schwellen, die Schwelle ist anpassbar. **Preise ändern sich alle 2–3 Monate:** Die Preistabelle liegt an einer Stelle.

**Offene Punkte (vor dem Bau prüfen):** Resume-Felder im SessionStart-Hook (laut P ab v2.1.251). Vererbung von `autoCompactWindow` an Subagents. Die Doku deutet sie an, belegt sie aber nicht ausdrücklich; bis dahin explizit setzen. Ultra-Konditionen in € und ob dein Konto als „verifiziert“ gilt (sonst bleibt das 5-h-Limit). Eigenes Sonnet-Wochenkontingent (`/usage`). Gegenstück zum Deckel in Codex/OpenCode (UNVERIFIZIERT).

## 11. Abweichende Meinungen und Änderungsprotokoll

**Abweichende Meinungen:** (vorerst keine)

**v1 (30.11.2026):** Synthese des Vorsitzes aus den drei Verdicts (Best-of P/Q/R, Korrekturen an Sonnet-Preis, Haiku-Version, `idleCompaction`, Routine-Review, Volumenbasis, Faktor 1,17).

**v1 → v2 (Critical Review R1, 20 Einwände):**

| # | Einwand (Schwere) | Umgang |
|---|---|---|
| 1 | Sonnet prüft eigene Tests (B) | **übernommen:** Gate-Tests schreibt immer Opus (Planer/`test-writer`); Bedingung im Routing (§3, §4, §7 §2.1/§2.4) |
| 2 | Env-Variable stuft Harness-Agents herab (B) | **übernommen:** Env bleibt (erreicht Ad-hoc-Subagents) **plus** Pflicht-`model:` je Agent-Datei, `doctor`-Prüfung (K4, §6.4, §7) |
| 3 | November-Baseline aufgebläht (B) | **übernommen mit Korrektur der Ursache:** nachgemessen, Meta-Projekt nur 1,2 %, Sprung kommt aus Opus-Subagents. Hauptmaßstab **$ je Commit/Change**, Oktober und November, ohne `sbx-harness` (§2, §6.1, §9) |
| 4 | Writes durch Compaction fehlen (W) | **übernommen:** Netto-Rechnung K1 (−8 bis −14 %), Gesamt nicht addiert, −10 bis −30 % (§5) |
| 5 | K3 mit k = 1 gerechnet (W) | **übernommen:** −1 bis −13 % je nach k; Messung in Woche 1 (§5, §6.7) |
| 6 | Aufruf-Parameter und Plan umgehen K3 (W) | **übernommen:** in K3 genannt, Opus-Subagent-Anteil wird gezählt (§5, §9) |
| 7 | 5-min-Grund überholt (W) | **übernommen:** Grund gestrichen, `subagentPromptCacheTtl` als Option K10 |
| 8 | Fenster-Vererbung unbelegt (W) | **übernommen:** als nicht ausdrücklich belegt markiert; `autoCompactWindow: 200000` in alle Agent-Dateien |
| 9 | Explore mit Bash (W) | **übernommen:** nur `Read, Grep, Glob`; Nachsuche-Risiko wird gemessen |
| 10 | Limit-Treffer nicht messbar (W) | **übernommen:** Definition „Haupt-Sessions mit ≥ 1 Meldung“, E1 wertet aus, bis dahin Strichliste |
| 11 | $/€ vermischt, R's Pro-Schwelle verloren (W) | **übernommen:** € brutto in §7 §6.2; Pro-Test nur bei Woche < 10 % und Session < 20 % |
| 12 | Overhead-Gewohnheiten fallen weg (W) | **übernommen:** Hook in Sofort-Maßnahmen (§6.3); zwei Sessions nur bei ≥ 3 Karten/> 50k/Sonnet; Schnitt nur mit Restarbeit; Bericht automatisch (E1) |
| 13 | Sonnet-Regel ohne erwarteten Gewinn (W) | **übernommen:** Default Opus, Sonnet-Ausführer als Experiment ab Woche 5, n = 8 |
| 14 | `/config`, `/autocompact` in Desktop unbelegt (H) | **übernommen:** Werte direkt in `settings.json` (§3, §6.2) |
| 15 | Haiku-Stufe > 100k im Skript fehlt (H) | **übernommen:** in E1; Sofort-Skript vorerst ohne Stufe (Haiku-Anteil vernachlässigbar) |
| 16 | Review vs. Eskalation unklar (H) | **übernommen:** Review, wenn ein Change erst nach Eskalation grün wurde |
| 17 | 2 Opus-Sessions = faktisch 1 Change (H) | **übernommen:** in K8 ausgesprochen, Planer nach `accept` schließen |
| 18 | Schritt 0 Auflösung (H) | **übernommen:** zweimal, < 2 Prozentpunkte = unentschieden |
| 19 | P's Beleg Planung +11 / Review +2 (H) | **übernommen** in §4 |
| 20 | „Max 20x“ heißt „Ultra“ (H) | **übernommen:** Ultra (200 $, 10× Pro, ohne 5-h-Limit für verifizierte Konten), Konditionen vor Buchung prüfen |

**v2 → v3 (Konsens, Auflagen aus Qualität R1, Wartbarkeit R1, Critical R2; redaktionell, keine neuen Entscheidungen):**
- Kurzfassung „Heute“ folgt §6, die Baseline steht zuerst (Wartbarkeit A1).
- Testfrage einheitlich: Gate-Tests schreibt immer Opus, also Planer oder Opus-Ausführer; bei Sonnet-Ausführer der Planer (Wartbarkeit A2; §3, §7).
- Hook liest nur die letzten ~200 KB, setzt nach Compaction bzw. `/clear` zurück und kapselt alles in `try`; Zustandsordner erwähnt (Wartbarkeit A3, Critical R2).
- Commit-Zählung mit `git log --all --no-merges`, feste Projektmenge (nur Repos mit lokalem Git), Projekte ohne Repo separat, Commit-Definition vor der Baseline, so früh wie möglich $ je Change (Critical R2, Qualität A2).
- Meta-Zeile umfasst auch `scratch-workspaces`; die Läufe vom 30.11. sind ausgeschlossen (Qualität A1).
- Sonnet-Experiment: abwechselnde Zuweisung, Median, Opus-Kosten für Planer und Tests im Sonnet-Pfad, 85 % als Tendenz im Rauschen (Qualität A3/A4).
- Ultra korrekt eingeordnet: 10× Pro je Woche (≈ 2× Max 5x), ohne 5-h-Limit nur für verifizierte Konten, nicht Max 20x (Critical R2).
- K3-Obergrenze bei k = 1 laut Qualität eher −13 bis −16 %: nicht blockierend, Spanne bleibt „bis ≈ −13 %“ konservativ.

