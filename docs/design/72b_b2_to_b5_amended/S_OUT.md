SURVEY S_OUT: how the held output works today (tree C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai, branch
   codex/trial-62)
Marks: READ = file:line opened; COUNTED = by a command shown; GUESSED = not confirmed. Quotes are cut at 112 chars ("~") and
have dashes/non-ASCII folded to "-"/"?" so the file is plain ASCII. Line numbers are the source's. Nothing was dropped as
unconfirmable; items I could not confirm are marked GUESSED.

SUMMARY: what "a line that stands for a row, placed before the passage, remembered as shown" must not break
 1. op.held and op.lines are NOT parallel. The held closure appends one tuple to op.held and one string to op.lines per HELD
    name except PANE (held only). marker and waited entries are appended to op.held directly and have no line.
       (world.py:1905-1910,
    1925, 2007, 2025). flush() cuts the held tail at the marker and re-adds it after the passage, so held order != lines order
       (4193-4217).
 2. op.lines is written only at world.py:1910 and read only at storage/campaign.py:947 (COUNTED, section 1); recovery never
    reads
    it when "calls" exists (world.py:1243-1244). The recovery source of truth is op.presentation() = op.held at commit.
 3. A new engine line must be a held call (name in WorldScene.HELD) or a marker kwarg, or it is neither held, nor released in
    order, nor saved in the presentation entry, nor recovered. A new door name also needs: ui/console.py @_out (puts it in
       _PLAIN
    and NAMES), the bridge's rendered tuple (ui/gui/bridge.py:98), page_words_848_test's classing, turnlog.SHOWN_KINDS if it
       is a line.
 4. Ledger rows are saved at commit only (campaign.py:937-946: json.dumps of the live dicts). A key set after the commit (this
    is how
    `told` is set by a passage, a stand-in, or recovery) is in memory only. recover_unshown re-reads rows from the SAVED
       record and
    ignores `told` entirely (world.py:1259). So a persistent "shown" mark cannot be a row key set later; it must be written
       into the
    presentation entry (calls/marker kwargs) or onto the row before commit, or recovery will say the row twice.
 5. told is undone on rollback by ledger.untell (ids found told at begin_turn); a new `shown` key would need the same undo or a
    failed passage op leaves it set, and the stand-in would then skip the row (stood_standin filters `not told`, world.py:2069).
 6. Goldens: tools/rerun.py:448 compares ledger.last() with the recorded outcomes and :453 the saved ops' rows; :458 the hash
    of the
    shown lines (recording.py:410). A new row key, or a new printed line, moves goldens (re-stamp, never hand edit).
 7. Stand-in lines come from failures.stood_lines/stood_any; stood.<kind> lists must exist for every ledger KIND (>= 6 lines,
    placeholders what/who/amount only: failures.py:293-302). A row-stand-in line placed before the passage needs a list or
       reuses these.
 8. The "line" marker is unique per operation (line_mark takes the first, world.py:1917) and release() holds back everything
    after the
    first marker into marker entry[3] (1941-1957), except FIRST (pane) calls; unshown_ops counts segments and
       mark_shown(owner) runs
    only when the last segment is shown (1988-1997). An entry shown before the marker is shown at release, not "after".
 9. Keys already used on ledger rows include told, say, facts, hidden-ish visible_to, passage_only, wait_line, op, of, ref,
    step,
    why, name, place, item, count, minutes, check, etc. (COUNTED, section 6): shown, cause, n, id, line, seen are NOT passed
       by any
    ledger.add caller, but id and uid are already treated as non-fact fields by tools/judge_sheet.py:43 and purse.RESERVED
       lists the
    row's own keys (purse.py:127).
10. The console `ledger` door is a ticker in the window (ui/gui/web/app.js:159) and a note under the sim stub (simlib.py:673); a
    "ledger" held call is kept as a ("ledger", excerpt) in the reader's page (interpreter_context.py:38-41). Reuse of that
       door for
    the new line changes where it is drawn; a new door needs every renderer in section 2.

=====================================================================================================================
SECTION 1. scenes/world.py (class WorldScene)
=====================================================================================================================

1.1 Constants HELD, PANE (and FIRST, REVEAL which release uses). READ.
  [scenes/world.py 1705-1710]
   1705|     HELD = ("narrate", "say", "npc_says", "dialogue", "note", "wait", "ledger", "combat_numbers", "legendary_rev~
   1706|             "combat_state", "combat_panel", "inventory_observation")     # (c190) Publish the actor's inventory ~
   1707|     PANE = ("combat_state", "combat_panel")     # (f497) held, but no lines of the page: load re-shows the pane ~
   1708|     #                                             kept off the record's presentation entry and the turn log's li~
   1709|     FIRST = ("combat_state",)   # (f790) the engine's outcome first: the window's pane shows a committed state b~
   1710|     REVEAL = ("opening",)       # (f790) ...except behind a fight's opening: its first sight is told before the ~
1.2 hold(op): installs, on the channel in use, a closure for each HELD name; returns (ch, real). Called by operation() at 1780
(`real = self.hold(op)`), once per operation. READ. Appends: for every HELD name a closure that does
  op.held.append((name,a,k)); op.repairs.update(take_tally()); if name in PANE: return (no line); else op.lines.append(text).
  Order: held first, then lines. The text is turnlog._shown_text(...) for names in turnlog.SHOWN_KINDS (turnlog.py:40-41), else
  " ".join(str(x) for x in a) (so legendary_reveal, combat_numbers... are joined args; GUESSED for combat_numbers since it is in
  SHOWN_KINDS as "numbers": it uses _shown_text).
  If self.collecting and self.pending (an earlier step's passage still to tell), hold() ends by owe_place(op).
  [scenes/world.py 1898-1914]
   1898|     def hold(self, op) -> tuple:
   1899|         """(f463) The story's outputs answered by ones that keep each call on the operation, for release at its ~
   1900|         channel in use, and no other: it is returned with what answered there before, to be put back by unhold w~
   1901|         ch, real = console.channel(), {}
   1902|         for name in self.HELD:
   1903|             real[name] = ch.get(name)
   1904|
   1905|             def held(*a, _name=name, **k):
   1906|                 op.held.append((_name, a, k))
   1907|                 op.repairs.update(console.take_tally())            # (f848) counted when it reaches the page, ne~
   1908|                 if _name in self.PANE:                             # (f497) the pane's data is no line of the pa~
   1909|                     return ch.windowed if _name == "combat_state" else None             # same branch held as li~
   1910|                 op.lines.append(turnlog._shown_text(_name, a, k) if _name in turnlog.SHOWN_KINDS else " ".join(s~
   1911|             ch.set(name, held)
   1912|         if self.collecting and self.pending:
   1913|             self.owe_place(op)                                     # (f722) an earlier step's passage is still t~
   1914|         return ch, real
1.3 line_mark(op), owe_place(op). READ. line_mark: index in op.held of the first marker whose kind is "line" (a[0][0]).
  owe_place: if op has none, appends ("marker", (["line", None, None, [], op.id, None],), {}) to op.held ONLY (no op.lines
     entry).
  Callers: owe_place from hold (1913) and narrate (4508); line_mark from owe_place, remember_receipt (396), flush (4190),
     narrate (4510).
  The marker entry is a 6 list: [kind, fn, standin, after(list of held calls waiting behind), owner op id, shown-receipt dict
     or None].
  [scenes/world.py 1917-1926]
   1917|     def line_mark(op) -> int | None:
   1918|         """(f722) Where, in what `op` holds, the line's one passage is to be told; None when it owes it no place~
   1919|         return next((i for i, (name, a, k) in enumerate(op.held) if name == "marker" and a[0][0] == "line"), Non~
   1920|
   1921|     def owe_place(self, op) -> None:
   1922|         """(f722) The one passage of a line of several actions has a place on the page, as a single action's pas~
   1923|         in what `op` holds, the first time an event is held back for it (narrate) or, for a later operation, bef~
   1924|         (hold). What the operation says after this place waits behind the passage (release, flush)."""
   1925|         if op is not None and self.line_mark(op) is None:
   1926|             op.held.append(("marker", (["line", None, None, [], op.id, None],), {}))
  remember_receipt writes into entry[5] of the line marker (so there is already a "remembered shown thing" slot on the marker):
  [scenes/world.py 392-399]
    392|     def remember_receipt(self, shown: dict) -> None:
    393|         self.store.save_story(self.recent_narration, shown)
    394|         from engine import operation
    395|         op = operation.current()
    396|         mark = self.line_mark(op) if op else None
    397|         if mark is not None:
    398|             # (c154) This note will be displayed after the earlier passage now waiting to be written.
    399|             op.held[mark][1][0][5] = shown
1.4 release(op, own): called after commit at 1853 (`waiting = self.release(op, own=not world)`) and in the _Void branch (1868).
  READ. Walks op.held in order; before the first marker, and for FIRST (combat_state) calls even behind one, it shows at once
     through
  show([call], op.id); after a marker, calls are appended to that marker's entry[3] (current) to wait; a "line" marker's entry
     is
  also pushed on self.waiting (1944). Then op.held = [] and op.repairs are booked. op.lines is NOT touched. Returns segments
     (number
  of markers); caller stores unshown_ops[op.id]=segments or mark_shown(op.id) at once (1854-1858).
  [scenes/world.py 1934-1962]
   1934|     def release(self, op, own: bool = False) -> int:
   1935|         """(f463) The operation committed: what it held reaches the page, in the order it was said, through the ~
   1936|         its first marker: what follows a marker waits behind that passage and is shown after it (run_passages), ~
   1937|         when the passage was written in the middle of the action. (f790) A new state of the window's pane is sho~
   1938|         marker, but not behind a fight's opening (REVEAL), and never its close: those keep their place, and so d~
   1939|         across the line, so the pane neither shows a fight before its first sight is told nor ends before the la~
   1940|         segments wait. (f821) `own`: one of the player's operations, whose first result shown stamps the input (~
   1941|         segments, current, kind = 0, None, ""
   1942|         behind = [c for e in self.waiting for c in e[3]] + [c for e in self.passages for c in e[3]]
   1943|         closed = any(n in self.FIRST for n, aa, kk in behind)          # (f790) a pane still to show waits, and ~
   1944|         for name, a, k in op.held:
   1945|             if name == "marker":
   1946|                 current, kind = a[0][3], a[0][0]
   1947|                 segments += 1
   1948|                 if a[0][0] == "line":
   1949|                     self.waiting.append(a[0])              # (f722) behind the line's one passage, shown once it~
   1950|             elif current is not None and name in self.FIRST and not closed and kind not in self.REVEAL and a and~
   1951|                 turnlog.result_shown(name, a, own)         # (f821) stamped as it is handed
   1952|                 self.show([(name, a, k)], op.id)
   1953|             elif current is not None:
   1954|                 closed = closed or name in self.FIRST
   1955|                 current.append((name, a, k))
   1956|             else:
   1957|                 turnlog.result_shown(name, a, own)         # (f821) stamped as it is handed
   1958|                 self.show([(name, a, k)], op.id)
   1959|         op.held = []
   1960|         hygiene.book(op.repairs)                            # (f848) what the gate mended in its lines, counted ~
   1961|         op.repairs.clear()
   1962|         return segments
1.5 show(calls, owner), show_after(entry), show_waiting(op). READ.
  show: for each call, "waited" -> show_after for each entry; else console.<name>(*a,**k) under console.passed(); if owner and
  self.input_count: builds the reader's page excerpts (interpreter_context.page) and store.remember_publication(...)
     (1980-1986).
  show_after: shows entry[3], and counts down unshown_ops[owner]; at 0 calls store.mark_shown(owner) (the presentation entry
     goes).
  show_waiting(op): clears self.waiting; inside an operation (op given) it appends ("waited", (entries,), {}) to op.held (no
     line)
  and stores entry[5] (the latest remembered receipt) with save_story; outside, it show_after's each entry. Callers: flush
     (4215),
  turn() 2779 and input() 1474.
  [scenes/world.py 1964-2011]
   1964|     def show(self, calls, owner=None) -> None:
   1965|         """(f722) Held calls reach the page through the real bindings, in the order they were said; what waited ~
   1966|         passage and was taken up by the operation that told it (flush) among them."""
   1967|         for name, a, k in calls:
   1968|             if name == "waited":
   1969|                 for entry in a[0]:
   1970|                     self.show_after(entry)
   1971|             else:
   1972|                 with console.passed():                     # (f848) gated as it was said and held: not gated twi~
   1973|                     getattr(console, name)(*a, **k)
   1974|                 if owner and self.input_count:
   1975|                     from engine import interpreter_context
   1976|                     price_note = support_note = declaration_note = ""
   1977|                     if name == "note":
   1978|                         op = next((entry for entry in reversed(self.line_ops) if entry.id == owner), None)
   1979|                         if op:
   1980|                             price_note = (op.purchase_authority or {}).get("price_note", "")
   1981|                             support_note = op.support_note if op.actor == self.acting else ""
   1982|                             declaration_note = op.declaration_note if op.actor == self.acting else ""
   1983|                     excerpts = interpreter_context.page([(name, a, k)], price_note=price_note, support_note=supp~
   1984|                                                         declaration_note=declaration_note)
   1985|                     if excerpts:
   1986|                         self.store.remember_publication(self.acting, self.input_count[0], owner, excerpts)
   1987|
   1988|     def show_after(self, entry) -> None:
   1989|         """(f464) The lines that waited behind a passage, now that it is told or stood in for; (f467) the operat~
   1990|         were is marked shown once the last of them has reached the page."""
   1991|         owner = entry[4]
   1992|         self.show(entry[3], owner)
   1993|         if owner in self.unshown_ops:
   1994|             self.unshown_ops[owner] -= 1
   1995|             if self.unshown_ops[owner] <= 0:
   1996|                 del self.unshown_ops[owner]
   1997|                 self.store.mark_shown(owner)
   1998|
   1999|     def show_waiting(self, op=None) -> None:
   2000|         """(f722) The line's passage is told, or stood in for: what waited behind it follows. Told inside an ope~
   2001|         that operation's to show when it commits and goes with it when it does not stand (the wait is put back b~
   2002|         entries, self.waiting = self.waiting, []
   2003|         if entries and op is not None:
   2004|             for entry in reversed(entries):
   2005|                 if entry[5]:
   2006|                     self.store.save_story(self.recent_narration, entry[5])
   2007|                     break
   2008|             op.held.append(("waited", (entries,), {}))
   2009|         else:
   2010|             for entry in entries:
   2011|                 self.show_after(entry)
1.6 mark_passage(kind, fn, standin, observation=""): inside an operation of a collecting line, builds
  entry=[kind, fn, standin, [], op.id(, (marker_index, observation))], appends ("marker",(entry,),{}) to op.held (no line) and
  entry to self.passages; with no op or not collecting, runs fn() at once. Callers (COUNTED by grep): world.py 330 (goddess),
     4518
  (narrate), camp_actions 387/399/569/577, combat_scene 396/398/1304/1306/1655/1656, hunt_actions 86. READ.
  [scenes/world.py 2013-2028]
   2013|     def mark_passage(self, kind: str, fn, standin=None, *, observation="") -> None:
   2014|         """(f464) Here goes a passage: a narration, a fight round's telling, the aftermath of a win, the goddess~
   2015|         operation of a line it is queued to run as an operation of its own once this one has committed (run_pass~
   2016|         what the player reads: what this operation says after this point waits to be shown after it. Its failure~
   2017|         lines in the narrator's words, from engine/failures.py) and undoes nothing: what it would have told stan~
   2018|         the rebuild's rule 3). With no operation open, or outside a line, it runs now."""
   2019|         from engine import operation as _op
   2020|         op = _op.current()
   2021|         if op is None or not self.collecting:
   2022|             fn()
   2023|             return
   2024|         entry = [kind, fn, standin, [], op.id]
   2025|         if observation:
   2026|             entry.append((sum(name == "marker" for name, _, _ in op.held), observation))
   2027|         op.held.append(("marker", (entry,), {}))
   2028|         self.passages.append(entry)
1.7 run_passages(): pops each entry from self.passages (while not (buffering and pending)), runs fn as its own operation via
  asked_operation (so ITS hold applies); if the operation did not commit: standin(rng) lines, show_standin(op, lines, ...), then
  _op.present(op.id,"stand_in"); then always show_after(entry). Callers: world.py 743, 752, 1606, 2752, 2759, 2780, 2787,
     2790, 2793,
  2803 (READ via grep). READ.
  [scenes/world.py 2030-2054]
   2030|     def run_passages(self) -> None:
   2031|         """(f464) The passages the last operation queued, in order, each an operation of its own: told, or told ~
   2032|         telling could not be written; then the lines that waited behind it; and the operation whose lines they w~
   2033|         the last of them has reached the page."""
   2034|         from engine import operation as _op
   2035|         while self.passages and not (self.buffering and self.pending):     # (f722) behind the line's one passag~
   2036|             entry = self.passages.pop(0)
   2037|             kind, fn, standin, after, owner = entry[:5]
   2038|             observation = entry[5] if len(entry) > 5 else None
   2039|             halted = self.halted
   2040|             def tell(op):
   2041|                 op.passage_source = owner
   2042|                 op.observation_marker = observation
   2043|                 return fn()
   2044|             op, _ = self.asked_operation(kind, self.last_text, tell)
   2045|             self.halted = halted                                   # outside it; a telling that did not stand ha~
   2046|             if op.state != "committed":
   2047|                 if op in self.line_failed:
   2048|                     self.line_failed.remove(op)
   2049|                 self.line_untold.append(op)                        # (f720) the rows it took to tell are untold ~
   2050|                 lines = standin(self.rng) if standin else []
   2051|                 lines = [lines] if isinstance(lines, str) else lines
   2052|                 self.show_standin(op, lines, observation=observation if observation and lines == [observation[1]~
   2053|                 _op.present(op.id, "stand_in")                     # (f467) told by a stand-in
   2054|             self.show_after(entry)
1.8 show_standin(op, lines, observation): NOT held. Prints through the live console (the failed op is already unheld) inside
  published_output("narrate") and, if anything was shown, store.remember_publication(actor, op.steps, op.id, shown, ...). It
     writes
  no presentation entry and no op.lines. Callers: run_passages (2052) and turn() (2775). READ.
  [scenes/world.py 2056-2064]
   2056|     def show_standin(self, op, lines, *, observation=None):
   2057|         from engine import interpreter_context
   2058|         with interpreter_context.published_output("narrate") as shown:
   2059|             for line in lines:
   2060|                 if line:
   2061|                     console.narrate(line)
   2062|         if shown:
   2063|             self.store.remember_publication(self.acting, op.steps, op.id, shown,
   2064|                                             observation=(op.passage_source, observation) if observation else Non~
1.9 stood_standin(rng): the stand-in for a lost passage when the line has no part-failure. Picks ledger.this_turn() rows with
  `facts` and not `told`, sets row["told"]=True on each IN MEMORY (comment f711), returns failures.stood_lines(rows) or one
  stood_any line. Used as `standin` by narrate (4514) and by line_standin. READ.
  [scenes/world.py 2066-2072]
   2066|     def stood_standin(self, rng) -> list[str]:
   2067|         """(f464) What the player reads when the line's passage could not be written: one plain line for each ro~
   2068|         told that has facts to fill it from (engine/failures.py stood_lines); with none, one line that the deed ~
   2069|         rows = [r for r in ledger.this_turn() if r.get("facts") and not r.get("told")]
   2070|         for r in rows:
   2071|             r["told"] = True                                       # (f711) read plainly now: no later passage t~
   2072|         return failures.stood_lines(rows, rng) if rows else [failures.stood_any(rng)]
1.10 line_standin(rng) (2545-2550) and part_line (2613-2621), line_stood (2623-2626). READ.
  line_standin: if a step of the line failed and no row has facts and not told -> [] (the part line is the one line); else
  stood_standin. part_line: one line from line_failed aims and line_stood() (what ops did), failures.part_stood. Called by
  closing_line when self.stood == "part" (1627) -> console.note(line) at 1476.
  [scenes/world.py 2545-2550]
   2545|     def line_standin(self, rng) -> list[str]:
   2546|         """(f715) The line's own passage lost: when a step of the line also failed, the part line says what stoo~
   2547|         is the one line; else as any passage."""
   2548|         if self.line_failed and not [r for r in ledger.this_turn() if r.get("facts") and not r.get("told")]:
   2549|             return []
   2550|         return self.stood_standin(rng)
  [scenes/world.py 2613-2626]
   2613|     def part_line(self) -> str:
   2614|         """(f715) The one line for a line that stood in part: what did not happen, by what its failed steps set ~
   2615|         begun = {o.aim for o in list(self.line_ops) + list(self.line_failed) if getattr(o, "aim", "")}
   2616|         aims = [o.aim for o in self.line_failed if getattr(o, "aim", "")]
   2617|         aims += [a for a in (self.aim_of(s) for s in self.line_plan) if a and a not in begun]   # never begun
   2618|         aims = list(dict.fromkeys(aims)) or [str(((failures.F.get("missed") or {}).get("default") or [""])[0])]
   2619|         missed = (", ".join(aims[:-1]) + " or " + aims[-1]) if len(aims) > 1 else aims[0]
   2620|         did = list(dict.fromkeys(self.line_stood()))
   2621|         return failures.part_stood(", then ".join(did), missed, self.rng)
   2622|
   2623|     def line_stood(self) -> list[str]:
   2624|         """(f644) What the line's operations that stood did, in order, each as the operation said of itself (eng~
   2625|         `did`): read from what was committed, never from a list of steps."""
   2626|         return [d for o in self.line_ops for d in o.did]
1.11 flush(player_text): tells everything buffered in self.pending as one passage. READ. Touches op.held thus:
   place=line_mark(op);
  after = op.held[place+1:]; del op.held[place:] (marker and everything after it LEAVE held); the passage is told by
  _narrate_now (whose console calls are held on the same op and so are appended at the END of held, and to op.lines); then
  show_waiting(op) appends a "waited" entry; then op.held.extend(after). op.lines is untouched by the cut, so lines hold
  after-lines BEFORE the passage text but held holds them AFTER it. Callers: passage() 3920, 487, 521, 5851, road_actions 298.
  [scenes/world.py 4184-4219]
   4184|     def flush(self, player_text: str = "") -> None:
   4185|         """Narrate everything held back so far, as one passage."""
   4186|         if not self.pending:
   4187|             return
   4188|         from engine import operation as _op
   4189|         op = _op.current()
   4190|         place = self.line_mark(op) if op is not None else None
   4191|         after = []
   4192|         last_receipt = None
   4193|         if place is not None:                                    # (f722) told at its place: what this operation~
   4194|             last_receipt = op.held[place][1][0][5]
   4195|             after = op.held[place + 1:]
   4196|             del op.held[place:]
   4197|         events, self.pending = self.pending, []
   4198|         from engine import observation_answers
   4199|         from itertools import groupby
   4200|         # (c152) A passage with its own evidence must reach the writer with that evidence.
   4201|         for protected, group in groupby(events, key=lambda e: object() if isinstance(e, (passage_facts.Passage, ~
   4202|                                       else isinstance(e, trade_narration.ActionOutcome)):
   4203|             group = list(group)
   4204|             if len(group) == 1:
   4205|                 event = group[0]
   4206|             elif protected:
   4207|                 event = trade_narration.ActionOutcome.together(group)
   4208|             else:
   4209|                 event = ("The player does several things in order. Narrate them as one flowing passage, in that ~
   4210|                          "giving each its due but no more: " + " THEN: ".join(f"({n}) {e}" for n, e in enumerate~
   4211|             if isinstance(event, observation_answers.Beat):
   4212|                 observation_answers.publish(self, event)
   4213|             else:
   4214|                 self._narrate_now(event, player_text)
   4215|         self.show_waiting(op)                                    # (f722) then what earlier operations said afte~
   4216|         if op is not None:
   4217|             op.held.extend(after)
   4218|         if last_receipt:
   4219|             self.store.save_story(self.recent_narration, last_receipt)
1.12 narrate(event, player_text). READ (4488-4523). Parts that touch markers/receipts: buffering branch (line 4505-4511)
   appends the
  event to self.pending and owe_place(op), and receipts to the marker kwargs (held[mark][2]["receipts"]); the non-buffering
  branch calls mark_passage("passage", tell, standin, observation=...) with standin = line_standin if self.own_steps else
  stood_standin, or [receipt] for an observation; then sets held[-1][2]["receipts"]=[receipt].
  [scenes/world.py 4503-4523]
   4503|             receipt = trade_narration.recovery_receipt(event)
   4504|         if self.buffering:
   4505|             self.pending.append(beat or event)
   4506|             if self.collecting:
   4507|                 op = _op.current()
   4508|                 self.owe_place(op)
   4509|                 if op is not None and receipt:
   4510|                     op.held[self.line_mark(op)][2].setdefault("receipts", []).append(receipt)
   4511|             return
   4512|         tell = (lambda: observation_answers.publish(self, beat)) if beat else (lambda: self._narrate_now(event, ~
   4513|         if self.collecting and _op.current() is not None:
   4514|             standin = self.line_standin if self.own_steps else self.stood_standin
   4515|             if observation:
   4516|                 def standin(rng):
   4517|                     return [receipt]
   4518|             self.mark_passage("passage", tell, standin,
   4519|                               observation=receipt if observation else "")
   4520|             if receipt:
   4521|                 _op.current().held[-1][2]["receipts"] = [receipt]
   4522|             return
   4523|         tell()
1.13 _narrate_now(event, player_text): the telling. Runs inside the passage operation. Touches: console.narrate(shown) (held, so
  op.held+op.lines of the passage op) and ledger.told() at 4637 (marks ALL untold rows that have `say`, except kinds in
     `but`), the
  rows read are `say and not told` (4624); show_conflict (4560-4605) prints stood_lines(facts.untold) with console.narrate
     (held)
  and mark_encounter_told (sets row["told"]); complete_observation/mark_encounter_told at 4683-4684. It never touches op.lines
  directly. READ.
  [scenes/world.py 4620-4641]
   4620|         outcome = isinstance(event, trade_narration.ActionOutcome)
   4621|         self.weight_hint = None
   4622|         strict = voice_rules.NOTHING in event
   4623|         if outcome:
   4624|             rows = [r for r in ledger.this_turn() if r.get("say") and not r.get("told")]
   4625|             facts = [row["say"] for row in rows]
   4626|             request = trade_narration.outcome_request(hygiene.undash(event), facts)
   4627|             try:
   4628|                 result = generate("narrate", trade_narration.OUTCOME_SYSTEM, request, trade_narration.writer_con~
   4629|                                   max_tokens=config.PROSE_MAX_TOKENS, temperature=0.9)
   4630|                 draft = self.unnamed(result.text)
   4631|                 accepted, gesture = trade_narration.read_candidates(event, draft, result.gesture, facts,
   4632|                                                                     self.recent_narration)
   4633|             except LLMError:
   4634|                 accepted, gesture = False, ""
   4635|             if accepted:
   4636|                 shown = draft
   4637|                 ledger.told()
   4638|             else:
   4639|                 receipt = self.unnamed(trade_narration.receipt_with_rows(event, rows, self.rng))
   4640|                 shown = " ".join(part for part in (gesture, receipt) if part)
   4641|         else:
  [scenes/world.py 4683-4689]
   4683|             shown = self.complete_observation(observed, shown)
   4684|             observed.mark_encounter_told()
   4685|         console.narrate(shown)
   4686|         self.note_shown(shown, described_place=not outcome)
   4687|         self.remember_narration(shown)
   4688|         self.adopt_from_passage(shown)                                                           # (f394) what i~
   4689|         self._wrote_turn = True                                                                  # (f351) the na~
  [scenes/world.py 4601-4606]
   4601|             console.note(f"{cap_first(what)} is locked.")
   4602|         elif kind != "lock" and not facts.untold:
   4603|             console.narrate(voice_rules.ATTEMPT_ONLY)
   4604|         for line in failures.stood_lines(facts.untold, self.rng):
   4605|             console.narrate(line)
   4606|         return True
1.14 recover_unshown() at load. READ in full (1175-1266). Called once from _open_character (1305) as the first thing.
  What it does: (a) contract_pilot witness pages if any; (b) pending = store.unshown() filtered to this actor (legacy entries
     with
  no actor belong to FIRST); (c) one shown_later line; (d) per entry, ids ordered by (steps, order in the record); each entry's
  calls are replayed through the console through `publish` (gated entries inside console.passed()), mended by
     names.mend_pronouns;
  marker entries with receipts and no told_by print trade_narration.recovered(receipt) at the marker's position; (e) `untold`
     is true
  if there are no calls or a marker without receipts that no stood telling covers (`told` set from "waited" calls of OTHER
     pending
  entries); then rows come from store.find_operation(op_id)["rows"] filtered `facts and not (wait_line and op in
     delivered_waits)`
  and failures.stood_lines(rows) lines are printed AFTER all of the entry's calls (not at the marker's place); (f)
     mark_shown(op_id,
  recovered_excerpts) and _op.present(op_id,"recovered"). It appends nothing to any op.held/op.lines (no op is open). No model
     call.
  [scenes/world.py 1175-1266]
   1175|     def recover_unshown(self) -> bool:
   1176|         """(f467) What stood before the game last closed and was never shown (the operations whose presentation ~
   1177|         save: committed, then the game died before their telling, Bundle C decision 8): shown once, now, oldest ~
   1178|         installed bindings (the recorder, the turn log and the gate see it as they see any line), after one line~
   1179|         before (engine/failures.py shown_later). Each entry's held calls are made again, mended under this load'~
   1180|         mend_pronouns); an entry with no held lines, or whose passage was never written (a marker), is followed ~
   1181|         its rows record, filled from their facts (failures.stood_lines). Then its entry goes (mark_shown): nothi~
   1182|         No model call is made. True when something was recovered."""
   1183|         from engine import names, operation as _op
   1184|         witnessed = False
   1185|         if self.store.contract_pilot:
   1186|             from scenes import contract_turn
   1187|             witnessed = contract_turn.deliver_witness_pages(self)
   1188|         pending = self.store.unshown()
   1189|         if pending:
   1190|             # (c154) Legacy entries without a recipient belong to the original character.
   1191|             legacy = self.store.load_player(FIRST).character.id if any(not e.get("actor") for e in pending.value~
   1192|             pending = {key: entry for key, entry in pending.items() if (entry.get("actor") or legacy) == self.ac~
   1193|         if not pending:
   1194|             return witnessed
   1195|         records = self.store.load_operations()["ops"]
   1196|         order = {o["id"]: i for i, o in enumerate(records)}
   1197|         delivered_waits = {r["wait_shown"] for o in records for r in o.get("rows", ()) if "wait_shown" in r}
   1198|         ids = sorted(pending, key=lambda i: (pending[i].get("steps", 0), order.get(i, -1)))
   1199|
   1200|         def shared(op_id):
   1201|             entry = pending[op_id]
   1202|             if not entry.get("actor"):
   1203|                 return False
   1204|             if "local_only" in entry:
   1205|                 return not entry["local_only"]
   1206|             record = records[order[op_id]] if op_id in order else {}
   1207|             return bool(record.get("actor") == self.acting and gameplay(record.get("text", "")))
   1208|
   1209|         def mended(x):
   1210|             return names.mend_pronouns(x) if isinstance(x, str) else x
   1211|
   1212|         told = {i for e in pending.values() for c in (e.get("calls") or []) if c[0] == "waited" for i in c[1]}  ~
   1213|         with actor.input_origin(actor.actor_of(self), None if any(shared(i) for i in ids) else ""):
   1214|             console.narrate(failures.shown_later(self.rng))
   1215|         for op_id in ids:
   1216|             with actor.input_origin(actor.actor_of(self), None if shared(op_id) else ""):
   1217|                 entry = pending[op_id]
   1218|                 excerpts = []
   1219|
   1220|                 def publish(name, *args, **kwargs):
   1221|                     fn = getattr(console, name)
   1222|                     if name in {"narrate", "say", "npc_says", "dialogue", "ledger"}:
   1223|                         from engine import interpreter_context
   1224|                         with interpreter_context.published_output(name) as delivered:
   1225|                             fn(*args, **kwargs)
   1226|                         excerpts.extend(delivered)
   1227|                     else:
   1228|                         fn(*args, **kwargs)
   1229|                         if name == "note" and op_id in order:
   1230|                             from engine import interpreter_context
   1231|                             record = records[order[op_id]]
   1232|                             proof = record.get("purchase_authority") or {}
   1233|                             support_note = record.get("support_note") if record.get("actor") == self.acting else~
   1234|                             declaration_note = record.get("declaration_note") if record.get("actor") == self.act~
   1235|                             excerpts.extend(interpreter_context.page([(name, args, kwargs)], price_note=proof.ge~
   1236|                                                                       support_note=mended(support_note),
   1237|                                                                       declaration_note=mended(declaration_note))~
   1238|
   1239|                 calls = entry.get("calls")
   1240|                 if calls is None:                                          # an entry from before the calls were~
   1241|                     calls = [["narrate", [line], {}] for line in entry.get("lines", [])]
   1242|                 untold = not calls or any(c[0] == "marker" and not c[2].get("receipts")
   1243|                                           and not (c[1] and op_id in told) for c in calls)
   1244|                 for name, a, k in calls:
   1245|                     if name == "marker" and k.get("receipts") and not k.get("told_by") and not (a and op_id in t~
   1246|                         for receipt in k["receipts"]:
   1247|                             line = mended(trade_narration.recovered(receipt, self.minutes))
   1248|                             publish("narrate", line)
   1249|                     fn = getattr(console, name, None) if name not in ("marker", "waited") else None
   1250|                     if fn is not None and entry.get("gated"):
   1251|                         args = tuple(mended(x) for x in a)
   1252|                         kwargs = {kk: mended(v) for kk, v in k.items()}
   1253|                         with console.passed():                     # (f848) shown as it was held: gated once, a ~
   1254|                             publish(name, *args, **kwargs)
   1255|                     elif fn is not None:
   1256|                         publish(name, *[mended(x) for x in a], **{kk: mended(v) for kk, v in k.items()})
   1257|                 if untold:
   1258|                     rec = self.store.find_operation(op_id) or {}
   1259|                     rows = [r for r in rec.get("rows", []) if r.get("facts") and not (r.get("wait_line") and op_~
   1260|                     for line in failures.stood_lines(rows, self.rng) if rows else []:
   1261|                         publish("narrate", mended(line))
   1262|                 self.store.mark_shown(op_id, recovered_excerpts=excerpts)
   1263|             _op.present(op_id, "recovered")
   1264|         self.recovered_at_load = len(ids)
   1265|         self.__dict__["_recovered_unreported"] = len(ids)
   1266|         return True
1.15 INVARIANT between op.held and op.lines, as the code keeps it (READ, with COUNTED search):
  - COUNTED: `grep -rnE "op\.lines|\.lines\.append|\.lines =" ...` outside tools/sim finds exactly one writer (world.py:1910)
     and
    one reader (storage/campaign.py:947 `"lines": list(op.lines)`).
  - A held entry has a line iff its name is in HELD and not in PANE and it came through the held closure.
  - Held entries with NO line: marker (owe_place 1925, mark_passage 2025), waited (show_waiting 2007), PANE (combat_state,
    combat_panel; the closure returns before the append, 1908-1909).
  - Lines with no held entry (breaks it): after flush's `del op.held[place:]`, the removed entries are re-added by
    op.held.extend(after) (4217) so they ARE in held again, but in a different position than their lines (lines keep say order).
  - Reordering places: flush (4193-4217); release (1941-1957): entries after a marker move to marker entry[3]; release then sets
    op.held=[] while op.lines stays full; give_back (2443) sets op.held=[] on a rolled-back op (op dropped).
  - op.lines is saved verbatim in the presentation entry but recovery only uses it when entry["calls"] is None (1243-1244).
  - A line printed by show_standin or by recovery is neither in op.held nor op.lines (it is published through the live console).

=====================================================================================================================
SECTION 2. ui/console.py
=====================================================================================================================

2.1 The channel and the door. READ.
  Channel (28-125): get(name) returns channel._standing[name] if set, else the channel's own method, else _PLAIN[name];
     set(name, fn)
  refuses a fn that is itself a door (fn.routed) and raises KeyError unless name in SEAM or in _PLAIN.
  Hold works thus: hold() calls ch = console.channel() and ch.set(name, held) for each HELD name; the console function `narrate`
  is the door `through`, which calls channel().get(name) = the held closure. So a console call reaches the scene's held through
  the channel in use (a contextvar, console.use(ch), line 156-175), per thread.
  [ui/console.py 28-57]
     28| class Channel:
     29|     """(f580) Where the console's text goes. (f635) And everything else the game shows or asks for: the methods ~
     30|     answers, and a window's page has its own (ui/gui/bridge.py Page). What stands in for an output (a test's cap~
     31|     hold, the turn log's tap, the recorder, the question fence) is set on the channel, and answers on that chann~
     32|
     33|     width = WIDTH              # what the story's lines are wrapped to
     34|     windowed = False           # whether a window draws the game: blow figures as hoverable tokens, a combat log~
     35|
     36|     def write(self, text: str, end: str = "\n") -> None:
     37|         raise NotImplementedError
     38|
     39|     def emit(self, args: tuple, sep: str, end: str, flush: bool) -> None:
     40|         self.write(sep.join(str(a) for a in args), end)
     41|
     42|     def get(self, name: str):
     43|         """(f635) What answers this output here now: what was put in its place, the channel's own method, or the~
     44|         standing = self.__dict__.get("_standing")
     45|         if standing and name in standing:
     46|             return standing[name]
     47|         own = getattr(self, name, None)
     48|         return own if callable(own) else _PLAIN[name]
     49|
     50|     def set(self, name: str, fn) -> None:
     51|         """(f635) This answers the output here from now on. A wrapper reads what answered before it (get) and pu~
     52|         done. The console's own function is refused: it asks the channel, so it would only call itself."""
     53|         if getattr(fn, "routed", None):
     54|             raise TypeError(f"console.{fn.routed} asks the channel and cannot stand in on it: console.now({name!~
     55|         if name not in SEAM and name not in _PLAIN:
     56|             raise KeyError(f"console.{name} is not an output a channel answers (ui/console.py NAMES)")
     57|         self.__dict__.setdefault("_standing", {})[name] = fn
  [ui/console.py 156-160]
    156| def channel() -> Channel:
    157|     """The channel in use on this thread; the process's where none is."""
    158|     mine = _bound.get()
    159|     return _process if mine is None else mine
    160|
2.2 _door(name) (302-349): the gate. READ. Gates the words (hygiene), counts mends in `tally` for COUNTED names, calls
  channel().get(name)(*a,**k). _passed (console.passed()) means "already gated when held": call goes straight to the channel.
  [ui/console.py 235-241]
    235| def passed():
    236|     """(f848) The call in this block hands words gated when they were held: not gated twice (the gate is not ide~
    237|     token = _passed.set(True)
    238|     try:
    239|         yield
    240|     finally:
    241|         _passed.reset(token)
  [ui/console.py 302-349]
    302| def _door(name: str):
    303|     """(f848) Gated as the game calls it, before whatever answers on the channel: what any of them keeps is what~
    304|     def through(*a, **k):
    305|         import collections
    306|         from engine import hygiene
    307|         if name in NO_WORDS:
    308|             return channel().get(name)(*a, **k)
    309|         if _passed.get():
    310|             again = _passed.set(False)
    311|             try:
    312|                 token = _printing.set(True)
    313|                 try:
    314|                     return channel().get(name)(*a, **k)
    315|                 finally:
    316|                     _printing.reset(token)
    317|             finally:
    318|                 _passed.reset(again)
    319|         tally = collections.Counter()
    320|         if name == "print":
    321|             if _printing.get():
    322|                 return channel().get(name)(*a, **k)
    323|             with hygiene.tallied(tally):
    324|                 a = _walk(a, _mend(name))
    325|             tally = collections.Counter()
    326|         elif name not in UNGATED and name not in AUTHORED:
    327|             mend, keep = _mend(name), HANDLES_OF.get(_scope(name, a, k), frozenset())
    328|             if name == "home":
    329|                 keep = keep | frozenset(AUTHORED)
    330|             with hygiene.tallied(tally):
    331|                 if name == "panel":
    332|                     a, k = (a[:1] + _walk(a[1:], mend, keep) if a else a), {x: v if x == "name" else _walk(v, me~
    333|                 else:
    334|                     a, k = _walk(a, mend, keep), {x: _walk(v, mend, keep) for x, v in k.items()}
    335|             if name == "say":
    336|                 a, k = _carried(a, k)
    337|             if name not in COUNTED:
    338|                 tally = collections.Counter()
    339|         box = {"tally": tally}
    340|         tokens = (_printing.set(True), _tally.set(box))
    341|         try:
    342|             return channel().get(name)(*a, **k)
    343|         finally:
    344|             _tally.reset(tokens[1])
    345|             _printing.reset(tokens[0])
    346|             if box.get("tally"):
    347|                 hygiene.book(box["tally"])
    348|     through.routed, through.gated = name, name not in UNGATED and name not in AUTHORED
    349|     return through
  [ui/console.py 371-383]
    371| def _seam(name: str):
    372|     """(f635) A name of the seam as the game calls it on the console: answered by the channel in use, (f848) thr~
    373|     through = _door(name)
    374|     through.__name__ = through.__qualname__ = name
    375|     through.__doc__ = getattr(Channel, name).__doc__
    376|     return through
    377|
    378|
    379| def _out(fn):
    380|     """(f635) An output written here, as the game calls it: answered by the channel in use, with this function w~
    381|     (f848) through the door."""
    382|     _PLAIN[fn.__name__] = fn
    383|     return functools.wraps(fn)(_door(fn.__name__))
2.3 The functions that are doors (declared with @_out, COUNTED by an ast script, ui/console.py): print, say, narrate, npc_says,
  dialogue, debug, out, credits, wait, note, ledger, show_class, show_actives, show_lessons, show_passives, show_stat_rules,
  show_sheet, header, show_player_block, inventory_observation, show_inventory, legendary_reveal, show_journal, show_help,
  combat_panel, combat_numbers (26). The seam names (_seam(...), SEAM tuple at line 22): ask, scope, kind, status_block,
     busy_text,
  panel, setup_progress, home, home_done, creation, creation_done, combat_state (12). NAMES = SEAM + tuple(_PLAIN) (1076 area).
  `action_result` and `passed` are NOT doors (plain functions).
  [ui/console.py 421-426]
    421| def narrate(text: str) -> None:
    422|     with kind("narration"):
    423|         print()
    424|         for para in text.strip().split("\n"):
    425|             if para.strip():
    426|                 print(textwrap.fill(para.strip(), width()))
  [ui/console.py 475-500]
    475| def note(message: str) -> None:
    476|     with kind("note"):
    477|         print(f"\n[{message}]")
    478|
    479|
    480| def action_result(message: str | None = None, *, facts: dict | None = None) -> None:
    481|     """(c138) An action's own result can follow its character, including an update shown only by a pane."""
    482|     from engine import operation
    483|     op = operation.current()
    484|     if message is not None:
    485|         mark = len(op.held) if op is not None else 0
    486|         note(message)
    487|         if op is not None and len(op.held) > mark:
    488|             name, args, _ = op.held[mark]
    489|             if name == "note":
    490|                 op.result_note = args[0]
    491|     if op is not None and facts:
    492|         op.result_facts = facts
    493|
    494|
    495| @_out
    496| def ledger(message: str) -> None:
    497|     """(f325) A mechanical fact - coins, a contract's state, a thing taken, a check's result - kept out of the s~
    498|     shows it small; the GUI folds it into the ticker under the status strip, where it stays until the next line ~
    499|     with kind("ledger"):
    500|         print(f"  . {message}")
2.4 What a new door needs (READ unless marked):
  - Declared with @_out in ui/console.py (that fills _PLAIN and NAMES; Channel.set refuses a name not in either: 55-56).
  - To be held in an operation: add to WorldScene.HELD (world.py:1705), else it prints at once, in the middle of a held
     operation.
  - To be a line of the page kept as a held line: turnlog.SHOWN_KINDS (turnlog.py:40) or it is joined as " ".join(args) at 1910.
  - To be kept by the recorder: engine/recording.py:54 STORY (loop at 312 wraps each); to be in the reader's page: the elif
     chain in
    interpreter_context.page (23-70: narrate/ledger/note/dialogue/... only; others are dropped from the excerpt, READ lines
       38-41).
  - Window renderer: ui/gui/bridge.py:98 `rendered` tuple lists names wrapped by Page._story (a name not in STORY or rendered
     is not
    wrapped into a passage); bridge.py:289 maps out.kind in ("narration","speech","note","wait","ledger","combat") to the view;
    ui/gui/web/app.js:159 `if (kind === "ledger") { tickerAdd(text); return; }` (the ledger goes to the ticker, not the log).
  - Tests that class every door: tools/sim/page_words_848_test.py:635-654 (door gated or declared UNGATED/AUTHORED; every name
     in
    console.NAMES must be in `known` = COMPOSED | TEXT | SEAMS | ..., else FAIL "every output the console answers is classed
       here",
    with a negative check that an extra name is caught); channel_580_test.py:26-42 CALLS lists a sample call per output and
       checks
    each writes the same bytes to stdout (a new door with no entry is not caught by it: GUESSED, only entries in CALLS are run);
    console_bytes_579_test.py (a similar table for show_*, GUESSED); layers_517_test.py:90 reads console.now(k) for every NAME;
    output_channel_635_test.py:266-276 (an operation holds its channel's note lines). There is no single "table of doors"
    beyond console.NAMES/_PLAIN/SEAM and these test lists. COUNTED: grep "NAMES" tools/sim ... shows the uses above.
  - simlib.py:673 `_c.put("ledger", lambda m: _c.note(m))` makes ledger a note under the stub; quiet_console (simlib 989) lists
    ("narrate","say","note","ledger") by default; tools/approaches.py:287 SILENT, tools/nightrun.py:119,
       tools/page_measures.py:20,
    tools/judge_sheet.py:39 FACT_KINDS know the ledger/note names (they would not know a new one).

=====================================================================================================================
SECTION 3. engine/operation.py and the presentation record
=====================================================================================================================

3.1 Operation class, fields. READ.
  [engine/operation.py 30-78]
     30| class Operation:
     31|     id: str
     32|     kind: str                       # what it is: line, action:<kind>, passage, round, aftermath, goddess, world~
     33|     steps: int                      # the input it belongs to (CampaignMeta.steps)
     34|     index: int                      # its place in the line, from 0
     35|     revision_seen: int              # the record's revision when it opened; a commit over another revision is st~
     36|     text: str = ""                  # the typed line, for the record
     37|     rows: list = field(default_factory=list)       # the ledger rows it committed (engine/ledger.py add stamps t~
     38|     lines: list = field(default_factory=list)      # what it will show, held until it commits (f463) and kept un~
     39|     state: str = "open"             # open | committed | rolled_back
     40|     held: list = field(default_factory=list, repr=False)   # (f463) the story calls held back (name, args, kwarg~
     41|     failure: str = ""               # (f466) why it did not stand, for the turn log: the model's failure, or the~
     42|     crashed: bool = False           # (f466) ...and which of the two
     43|     void: bool = False              # (f470) nothing took the line inside it: ended without a record, nothing wr~
     44|     given_back: bool = False        # (f850) void though it wrote: what it wrote is given back as a stand-down's~
     45|     actor: str = ""                 # (f629) the character whose entry opened it (engine/actor.py who); "" when ~
     46|     did: list = field(default_factory=list)        # (f644) what it did, in the player's terms, said as it ran; ~
     47|     speech: bool = False            # (f644) it did not stand because someone's spoken words could not be writte~
     48|     aim: str = ""                   # (f715) what its step set out to do, as a clause ("speak with the clerk"), ~
     49|     changed: list = field(default_factory=list)    # (f824) (a person's id, the change) an act's ruling wrote in~
     50|     transfers: list = field(default_factory=list)  # (c102) actual transfers in this operation, for its turn's n~
     51|     repairs: collections.Counter = field(default_factory=collections.Counter, repr=False)   # (f848) its held li~
     52|     undone: str = ""                # (f824) why its step was not done though nothing refused it (asked back, no~
     53|     unsaid: bool = False            # (f824) its talk said nothing aloud (the line was all deed); not saved
     54|     result_note: str = ""           # (c138) Only explicit game results can follow this actor to another screen.
     55|     result_facts: dict = field(default_factory=dict)
     56|     support_note: str = ""          # (c199) Match a physical assessment to the actual note released for this ac~
     57|     declaration_note: str = ""      # (c200) Only the offered terms or physical result actually shown can enter ~
     58|     settled: bool = False           # (f824) its step's hands laid on someone were judged by the law, once a ste~
     59|
     60|     submitted: str = ""             # (c160) A clarification can resume earlier text. Keep the new answer for th~
     61|     decision: dict | None = None    # (c160) The acting character's material choice is evidence only if this ope~
     62|     inspection_ref: str = ""        # (c161) The inspection's owner identifies the subject of its public result.
     63|     passage_source: str = ""        # (c161) A queued passage can be published by an operation of its own.
     64|     observation_marker: tuple[int, str] | None = None
     65|     compound_occurrence: int = 0
     66|     compound_effect: str = ""
     67|     compound_item: str = ""
     68|     compound_target: str = ""
     69|     compound_count: int = 0
     70|     compound_source: str = ""
     71|     heard_utterance: dict | None = None
     72|     deed: dict | None = None
     73|     deed_effect: str = ""
     74|     deed_plan: list = field(default_factory=list)
     75|     deed_outcomes: list = field(default_factory=list)
     76|     purchase: dict | None = None
     77|     purchase_authority: dict | None = None
     78|     relief: dict = field(default_factory=dict, repr=False)  # (c210) relief checks given to this attempt, (actor~
  (c-fields after line 78 are the c1xx additions to the same dataclass: lines 59-78 list passage_source, observation_marker,
   compound_*, heard_utterance, deed, deed_*, purchase*, relief. READ in the file.)

3.2 record() and presentation(). READ.
  record() (80-95): {"id","kind","steps","index","text","rows": list(self.rows) (a shallow copy: the SAME row dicts), + optional
  deed/purchase/... keys, "actor"}. It keeps NO lines, NO held, NO transfers (op.transfers is "for its turn's narration only",
  comment 52; op.did, changed, undone, unsaid, settled are "not saved").
  presentation() (97-115): turns op.held into JSON-able calls: skips combat_state/combat_panel; ["waited", [owner ids], {}] for
  "waited"; ["marker", ["line"] or [], dict(k)] for markers (the marker's fn/standin/after are NOT saved, only the kwargs, i.e.
  receipts and later told_by); a legendary_reveal as a note; others json.loads(json.dumps([name,list(a),dict(k)], default=str)).
  [engine/operation.py 80-115]
     80|     def record(self) -> dict:
     81|         """What the save keeps of it: no lines (they are the presentation entry's) and no state (a record is a c~
     82|         from engine import deed_history
     83|         return {"id": self.id, "kind": self.kind, "steps": self.steps, "index": self.index, "text": self.text, "~
     84|                 **({"deed": deed_history.receipt(self)} if self.deed else {}),
     85|                 **({"purchase": self.purchase} if self.purchase else {}),
     86|                 **({"purchase_authority": self.purchase_authority} if self.purchase_authority else {}),
     87|                 **({"action_contract": self.result_facts["action_contract"]} if "action_contract" in self.result~
     88|                 **({"shared_support": self.result_facts["shared_support"]} if self.result_facts.get("shared_supp~
     89|                 **({"support_note": self.support_note} if self.support_note else {}),
     90|                 **({"declaration_note": self.declaration_note} if self.declaration_note else {}),
     91|                 **({"deed_plan": self.deed_plan} if self.deed_plan else {}),
     92|                 **({"deed_outcomes": self.deed_outcomes} if self.deed_outcomes else {}),
     93|                 "actor": self.actor, **({"inspection_ref": self.inspection_ref} if self.inspection_ref else {}),
     94|                 **({"source_occurrence": self.compound_occurrence, "requested_effect": self.compound_effect}
     95|                    if self.compound_occurrence else {}), **({"heard_utterance": self.heard_utterance} if self.he~
     96|
     97|     def presentation(self) -> list:
     98|         """(f467) What it holds, as the calls the next load can make again through the installed bindings (scene~
     99|         recover_unshown): [name, args, kwargs] for each story call, ["marker", [], {}] where a passage was to be~
    100|         written: the record's rows stand in for it). A legendary reveal is kept as a note naming the find. Plain~
    101|         import json
    102|         out = []
    103|         for name, a, k in self.held:
    104|             if name in ("combat_state", "combat_panel"):           # (f497) the fight's pane: load re-shows it f~
    105|                 continue
    106|             if name == "waited":                                   # (f722) earlier operations' lines are their ~
    107|                 out.append(["waited", [e[4] for e in a[0]], {}])
    108|             elif name == "marker":
    109|                 out.append(["marker", ["line"] if a[0][0] == "line" else [], dict(k)])
    110|             elif name == "legendary_reveal":
    111|                 from engine import items
    112|                 out.append(["note", [f"A legendary find: {items.display_name(a[0])}."], {}])
    113|             else:
    114|                 out.append(json.loads(json.dumps([name, list(a), dict(k)], default=str)))
    115|         return out
3.3 current(), transfer(), stood(). READ.
  current (229-234): the open op on THIS thread only (mine.mine()); transfer (188-191) appends (actor_id, flow, name, row) to
  op.transfers; stood (223-226): not op.undone and no row of kind "refused" in op.rows.
  [engine/operation.py 188-191]
    188| def transfer(actor_id: str, flow: str, name: str, row: dict | None = None) -> None:
    189|     op = current()
    190|     if op is not None:
    191|         op.transfers.append((actor_id, flow, name, row))
  [engine/operation.py 223-234]
    223| def stood(op: Operation | None = None) -> bool:
    224|     """(f824) Whether the step of this operation (the open one by default) happened: nothing refused it and noth~
    225|     op = op or current()
    226|     return op is None or (not op.undone and not any(r.get("kind") == "refused" for r in op.rows))
    227|
    228|
    229| def current() -> Operation | None:
    230|     """The operation open now, on this thread. (f520) It belongs to the thread that plays the turn: a call made ~
    231|     at the same moment (the people written behind the scenes) is no part of it, so it is not filed under it (the~
    232|     audit's op, the ledger's stamp) nor counted as waiting inside its transaction (note_legacy)."""
    233|     mine = _actor.registers()
    234|     return mine.operation if mine.mine() else None
3.4 Where the presentation record is saved and read. READ.
  Save: storage/campaign.py commit_operation (921-958), inside the operation's transaction, line 947 writes
  pres[op.id] = {"lines": list(op.lines), "steps", "kind", "calls": op.presentation(), "actor", "gated": True, (+"reader_input",
  "local_only")} to the kv key "presentation". Also appends op.record() (entry) to kv "operations" (json.dumps(rec) at 943).
  Read: unshown() (963-966) returns the whole dict; recover_unshown (world.py:1189) reads it; mark_shown(op_id) (968-984)
  deletes the entry (drops the key when empty); find_operation(op_id) (960-961) returns the saved record of that op or None.
  remember_publication (999-1011) edits the "operations" record's recent_inputs page and, for observation markers,
  the presentation entry's marker kwargs (_settle_observation 987-997 sets markers[index]["told_by"]).
  [storage/campaign.py 921-984]
    921|     def commit_operation(self, op, *, keep: int | None = None) -> dict:
    922|         """Inside the caller's open transaction: the operation's record appended with the revision bumped, the r~
    923|         (engine/operation.py RETENTION["operations"]), and the presentation entry of its held lines, cleared whe~
    924|         (mark_shown). Raises StaleOperation, and writes nothing, when the record's revision is not the one the o~
    925|         opened: another writer committed meanwhile.
    926|         (f762) The meta is not written here: the operation's save_player writes it just before, at every commit.~
    927|         from engine import operation as _op
    928|         if self._depth == 0:
    929|             raise RuntimeError("commit_operation: no transaction is open; an operation commits inside its own")
    930|         rec = self.load_operations()
    931|         at = int(rec.get("revision") or 0)
    932|         if at != op.revision_seen:
    933|             raise StaleOperation(f"operation {op.id} ({op.kind}) saw revision {op.revision_seen}; the record is ~
    934|         rec["revision"] = at + 1
    935|         entry = {**op.record(), "revision": rec["revision"]}
    936|         from engine import interpreter_context
    937|         calls = op.presentation()
    938|         projected = interpreter_context.committed(rec, entry, op.submitted, op.decision, op.passage_source)
    939|         rec["ops"].append(entry)
    940|         keep = int(_op.RETENTION.get("operations") or 200) if keep is None else keep
    941|         if len(rec["ops"]) > keep:
    942|             del rec["ops"][:len(rec["ops"]) - keep]
    943|         self._put("operations", json.dumps(rec, ensure_ascii=False))
    944|         pres = self._kv("presentation") or {}
    945|         if op.observation_marker and interpreter_context.page([call for call in calls if call[0] == "narrate"]):
    946|             self._settle_observation(pres, op.actor, op.steps, op.passage_source, op.observation_marker, op.id)
    947|         pres[op.id] = {"lines": list(op.lines), "steps": op.steps, "kind": op.kind, "calls": calls,   # (f467) t~
    948|                        "actor": op.actor,                                                                       ~
    949|                        "gated": True}       # (f848) its calls passed the screen's gate as they were held; an en~
    950|         if projected:
    951|             pres[op.id]["reader_input"] = True
    952|         from core.typed import gameplay
    953|         from engine import actor
    954|         origin = actor.current().input_line
    955|         if origin is not None:
    956|             pres[op.id]["local_only"] = not gameplay(origin)    # (c139) The original input owns its telling, ev~
    957|         self._put("presentation", json.dumps(pres, ensure_ascii=False))
    958|         return entry
    959|
    960|     def find_operation(self, op_id: str) -> dict | None:
    961|         return next((o for o in self.load_operations()["ops"] if o.get("id") == op_id), None)
    962|
    963|     def unshown(self) -> dict:
    964|         """The presentation entries of operations whose lines have not reached the page: op id -> {"lines", "ste~
    965|         them at the next load)."""
    966|         return self._kv("presentation") or {}
    967|
    968|     def mark_shown(self, op_id: str, recovered_excerpts=None) -> None:
    969|         """The operation's lines reached the page: its presentation entry goes. Autocommit at depth 0, and exemp~
    970|         change to what is left to show is no change of state (storage/statehash.py NOT_STATE_ROWS)."""
    971|         with self.exempt(), self.transaction():
    972|             pres = self._kv("presentation") or {}
    973|             if op_id in pres:
    974|                 if recovered_excerpts:
    975|                     from engine import interpreter_context
    976|                     entry = pres[op_id]
    977|                     record = self.load_operations()
    978|                     if interpreter_context.recovered(record, op_id, entry, recovered_excerpts):
    979|                         self._put("operations", json.dumps(record, ensure_ascii=False))
    980|                 del pres[op_id]
    981|                 if pres:
    982|                     self._put("presentation", json.dumps(pres, ensure_ascii=False))
    983|                 else:
    984|                     self._drop("presentation")
  [storage/campaign.py 987-1011]
    987|     def _settle_observation(pending, actor, steps, source, marker, told_by):
    988|         # (c161) The committed page or its delivered factual stand-in replaces precisely its own pending receipt~
    989|         parent = pending.get(source, {})
    990|         if (parent.get("actor"), parent.get("steps")) != (actor, steps):
    991|             return False
    992|         index, receipt = marker
    993|         markers = [kw for kind, _, kw in parent.get("calls", ()) if kind == "marker"]
    994|         if 0 <= index < len(markers) and markers[index].get("receipts") == [receipt]:
    995|             markers[index]["told_by"] = told_by
    996|             return True
    997|         return False
    998|
    999|     def remember_publication(self, actor_id, steps, op_id, excerpts, *, replace=False, observation=None):
   1000|         """(c160) Delayed lines and stand-ins belong in the order the reader saw them."""
   1001|         from engine import interpreter_context
   1002|         with self.exempt(), self.transaction():
   1003|             record = self.load_operations()
   1004|             if observation:
   1005|                 source, marker = observation
   1006|                 pending = self.unshown()
   1007|                 if self._settle_observation(pending, actor_id, steps, source, marker, op_id):
   1008|                     self._put("presentation", json.dumps(pending, ensure_ascii=False))
   1009|                     op_id = source
   1010|             if interpreter_context.published(record, actor_id, steps, op_id, excerpts, replace):
   1011|                 self._put("operations", json.dumps(record, ensure_ascii=False))
3.5 Does a row saved in the operation's record keep every key the row had in memory? READ + reasoning.
  YES, at the moment of commit: record() copies the list, not the dicts, and `json.dumps(rec, ensure_ascii=False)` (no default=)
  serialises each key. Consequences: (a) tuples come back as lists, dict keys as strings (GUESSED from json semantics); (b) a
     value
  json cannot serialise raises TypeError inside the commit (GUESSED consequence; no default= at campaign.py:943); (c) a key
  set on the dict AFTER the commit (told by a later passage, stand-in or conflict check) is NOT saved: the record's JSON text is
  already written (READ campaign.py:937-946 and 957: the JSON is made inside commit_operation). Keys set before the commit are
     saved,
  which includes `told=True` passed to ledger.add (guild_actions 734, inventory_actions 1079, physical_request 327) or set on a
  row of the same operation. (d) custody_return.py:361 mutates operation.current().rows[-1]["custody_status"] before commit.
  (e) The row's "op" key is stamped only when an operation is open (ledger.py:98-100); a row added with none open is in no
     record.
  (f) Rows of a rolled-back op are not saved (no record): rollback_op takes them from the turn's rows.

=====================================================================================================================
SECTION 4. engine/ledger.py (all of it, 175 lines)
=====================================================================================================================
  [engine/ledger.py 49-116]
     49| def begin() -> None:
     50|     actor.registers().rows.clear()
     51|
     52|
     53| def end() -> list[dict]:
     54|     """The turn is over: its rows become the last turn's (last()), and are returned."""
     55|     mine = actor.registers()
     56|     mine.last = list(mine.rows)
     57|     mine.rows.clear()
     58|     return mine.last
     59|
     60|
     61| def last() -> list[dict]:
     62|     """The last turn's rows, once it has ended: what the recorder writes after an input, and a night's harness r~
     63|     itself, a new one at each turn's end."""
     64|     return actor.registers().last
     65|
     66|
     67| def totals() -> dict[str, int]:
     68|     """How many rows of each kind stand, over the campaign so far."""
     69|     return dict(actor.registers().totals)
     70|
     71|
     72| def _take_back(mine, rows) -> None:
     73|     for r in rows:
     74|         mine.totals[r["kind"]] -= 1
     75|         if mine.totals[r["kind"]] <= 0:
     76|             del mine.totals[r["kind"]]
     77|
     78|
     79| def rollback() -> None:
     80|     """(f455) The turn rolled back: its rows are taken back and the totals with them. The last turn's stay those~
     81|     stood, which is what the recorder writes after an input and the replayer compares."""
     82|     mine = actor.registers()
     83|     _take_back(mine, mine.rows)
     84|     mine.rows.clear()
     85|
     86|
     87| def add(kind: str, facts: dict | None = None, **fields) -> dict:
     88|     """A row of the turn's record. (f462) `facts` are the labels a stand-in line is filled from when the row's t~
     89|     (engine/failures.py stood_lines: what, who, amount), never ids; and when an operation is open (engine/operat~
     90|     its id and the operation keeps the row, so a rollback of that one operation takes back its rows alone (rollb~
     91|     if kind not in KINDS:
     92|         raise ValueError(f"ledger row of an undeclared kind: {kind}")
     93|     row = {"kind": kind, **fields}
     94|     if facts:
     95|         row["facts"] = {k: str(v) for k, v in facts.items() if v not in (None, "")}
     96|     from engine import operation
     97|     op = operation.current()
     98|     if op is not None:
     99|         row["op"] = op.id
    100|         op.rows.append(row)
    101|     mine = actor.registers()
    102|     mine.rows.append(row)
    103|     mine.totals[kind] += 1
    104|     return row
    105|
    106|
    107| def rollback_op(op_id: str) -> None:
    108|     """(f462) One operation rolled back: its rows and their totals go; the rest of the turn's stay."""
    109|     mine = actor.registers()
    110|     _take_back(mine, [r for r in mine.rows if r.get("op") == op_id])
    111|     mine.rows[:] = [r for r in mine.rows if r.get("op") != op_id]
    112|
    113|
    114| def this_turn() -> list[dict]:
    115|     """The turn's rows so far, in order: the rows themselves in a list of the caller's own."""
    116|     return list(actor.registers().rows)
  [engine/ledger.py 119-172]
    119| def mark_wait_shown(row: dict) -> None:
    120|     # (c125) Recovery can join a committed telling to the exact wait it has already presented.
    121|     if row.get("told"):
    122|         return
    123|     row["told"] = True
    124|     if row.get("op"):
    125|         add("happened", of=row["of"], wait_shown=row["op"])
    126|
    127|
    128| def count(kind: str) -> int:
    129|     return actor.registers().totals[kind]
    130|
    131|
    132| def told(but: tuple[str, ...] = ()) -> list[str]:
    133|     """The turn's rows as the narrator is given them: plain facts, the engine's, to tell and never contradict. E~
    134|     (f416) a row told in one passage is not told again in the next. but: kinds the caller tells under heads of i~
    135|     a fight lists what was found and what was left), marked told and not returned."""
    136|     out = []
    137|     for r in actor.registers().rows:
    138|         if r.get("say") and not r.get("told"):
    139|             if r["kind"] not in but:
    140|                 out.append(r["say"])
    141|             r["told"] = True
    142|     return out
    143|
    144|
    145| def told_marks() -> set[int]:
    146|     """(f720) The rows told so far, by identity: what an operation found told when it began (engine/session.py b~
    147|     return {id(r) for r in actor.registers().rows if r.get("told")}
    148|
    149|
    150| def untell(found: set[int]) -> None:
    151|     """(f720) An operation did not stand, so it told nothing: the rows it took to tell (told()) are untold again~
    152|     or the next passage to tell. Part of every rollback of one operation (engine/session.py rollback)."""
    153|     for r in actor.registers().rows:
    154|         if r.get("told") and id(r) not in found:
    155|             r.pop("told", None)
    156|
    157|
    158| def untold() -> list[str]:
    159|     """(f416) What the turn did that no passage has told yet, without marking it."""
    160|     return [r["say"] for r in actor.registers().rows if r.get("say") and not r.get("told")]
    161|
    162|
    163| def untold_deeds() -> list[str]:
    164|     """(f692) What the turn did that only a passage shows (a row added with passage_only=True: no line of its ow~
    165|     told yet."""
    166|     return [r["say"] for r in actor.registers().rows if r.get("passage_only") and r.get("say") and not r.get("to~
    167|
    168|
    169| def decided(viewer: str | None = None) -> list[str]:
    170|     """Facts settled this turn, limited to what the named viewer can know."""
    171|     return [r["say"] for r in actor.registers().rows if r.get("say")
    172|             and (viewer is None or "visible_to" not in r or viewer in r["visible_to"])]
4.1 Keys the module itself sets or reads (READ):
  sets: "kind" (87-92), "facts" (stringified, non-empty values only, 94-95), "op" (98, only with an operation open), "told"
  (mark_wait_shown 123, told() 140, and popped by untell 155). Also adds a row of kind happened with of=row["of"],
  wait_shown=row["op"] in mark_wait_shown (125).
  reads: "kind", "op", "say" (told, untold, untold_deeds, decided), "told", "passage_only" (untold_deeds), "visible_to"
     (decided: a
  viewer sees a row if the key is absent or contains the viewer, 171-172), "of" (mark_wait_shown), "facts" (add only).
  It never reads or writes "hidden", "shown", "cause", "n", "id", "line", "seen" (READ all 175 lines; COUNTED: `grep -c hidden
  engine/ledger.py` gives 0).
4.2 Exactly when `told` is set, and by whom (COUNTED: grep -rnE "\"told\"" over *.py outside tools/sim, then READ each ledger
   hit):
  - ledger.told() (ledger.py 132-142): every row with `say` and not told, in the turn's rows, is marked; called by _narrate_now
    (world.py:4637) after an accepted outcome telling, and by (COUNTED: grep -rn "ledger.told(" outside tools/sim)
       scenes/combat_scene.py:1779 (but=gained,left), world.py:500, 526
    and 4566 (the narrator is handed the rows as `told=`, which marks them told as it reads).
  - ledger.mark_wait_shown (119-125).
  - scenes/world.py:2071 stood_standin (rows with facts and not told) in memory.
  - scenes/trade_narration.py:388, 392, 396, 399 (receipts); engine/outcome_prose.py:51 (Facts.mark_encounter_told) and
     143-156 read it;
    engine/observation_answers.py:355; scenes/custody_return.py:354; scenes/part_actions.py:1021
       (`ledger.this_turn()[-1]["told"] =
    True`); scenes/physical_request.py:274; and at add time told=True in guild_actions:734, inventory_actions:1079,
    physical_request:327.
4.3 told_marks and untell: told_marks() (145-147) returns the id() of every row currently told; session.begin_turn stores it in
  turn.snapshot (engine/session.py:255); session.rollback (257-283) calls ledger.rollback_op(op_id) (or rollback()), then
  ledger.untell(told): every row that is now told and was NOT in the marks loses `told` (pop). So a rollback of a passage
     operation
  puts back to "untold" the rows that passage told, for the stand-in or the next passage (comment f720). Rows are dropped by
  rollback_op only for the op's own rows. Only "told" is undone; any other key set in memory stays.
  [engine/session.py 229-283]
    229|     def begin_turn(self, scene) -> None:
    230|         """The turn (or the pane command) begins, inside its transaction: the map's additions and the scene's pr~
    231|         stand, so a rollback can put back what the database's rollback cannot. The truth scene (`_truth`) is lef~
    232|         builds it again from the restored state. (f493) And it is dropped here, as every operation opens: each a~
    233|         reads the scene of the state it starts from. Its key (engine/truth.py Scene.key) does not see the townsf~
    234|         writes, so a scene built before a tail's populate_place was read by the first attempt of the next talk a~
    235|         with two more of the town's people in it: the post-D night's hire_chat Drift."""
    236|         scene.__dict__.pop("_truth", None)
    237|         from engine import crashlog
    238|         held = {}
    239|         for k, v in scene.__dict__.items():
    240|             if not k.startswith("_") or k == "_truth":
    241|                 continue
    242|             held[k] = v                                # a cache that cannot be copied is kept by reference: the~
    243|             with crashlog.carried(f"a scene cache copied for the rollback (kept by reference): {k}"):   # (f781)~
    244|                 held[k] = copy.deepcopy(v)
    245|         from engine import actor
    246|         turn = actor.turn_of(scene)                    # (f631) the turn's own fields live on its context, the r~
    247|         rolled = {}                                    # (f465) the scene's declared state (WorldScene.ROLLED), ~
    248|         for k in getattr(scene, "ROLLED", ()):
    249|             home = turn.values if k in actor.FIELDS else scene.__dict__
    250|             if k in home:
    251|                 rolled[k] = home[k]                    # (f781) kept by reference when it cannot be copied, and ~
    252|                 with crashlog.carried(f"a scene's declared state copied for the rollback (kept by reference): {k~
    253|                     rolled[k] = copy.deepcopy(home[k])
    254|         from engine import ledger                      # (f499) the fight's marks are its row's: the transaction~
    255|         turn.snapshot = (self.world.snapshot(), held, rolled, ledger.told_marks())   # (f720) ...and which of th~
    256|
    257|     def rollback(self, scene, op_id: str = "") -> None:
    258|         """The turn rolled back (scenes/world.py reload_after_rollback, first thing): the map's additions, the s~
    259|         the ledger's rows and totals and the casting cache go back to the turn's start. The store's reload follo~
    260|         one operation of the line rolled back: that operation's ledger rows alone go (engine/ledger.py rollback_~
    261|         (f720) untold again where this operation took them to tell."""
    262|         from engine import ledger
    263|         if op_id:
    264|             ledger.rollback_op(op_id)
    265|         else:
    266|             ledger.rollback()
    267|         from engine import actor
    268|         turn = actor.turn_of(scene)
    269|         if turn.snapshot is None:
    270|             return
    271|         snap, held, rolled, told = turn.snapshot
    272|         turn.snapshot = None
    273|         ledger.untell(told)                            # (f720) rows of the line that this operation took to tel~
    274|         self.world.restore(snap)
    275|         for k in [k for k in scene.__dict__ if k.startswith("_")]:
    276|             del scene.__dict__[k]
    277|         scene.__dict__.update(held)
    278|         for k in getattr(scene, "ROLLED", ()):       # (f465) the declared state goes back to the operation's st~
    279|             home = turn.values if k in actor.FIELDS else scene.__dict__
    280|             if k in rolled:
    281|                 home[k] = rolled[k]
    282|             else:
    283|                 home.pop(k, None)
=====================================================================================================================
SECTION 5. engine/failures.py
=====================================================================================================================
  [engine/failures.py 64-100]
     64| STAND_INS = {"stood_any": set(), "part_stood": {"done", "missed"}, "shown_later": set(), "round_stood": set(),
     65|              "victory_stood": {"xp", "coins", "fallen", "found"}, "goddess_silent": set(),
     66|              "fight_begun": {"foe", "count"}, "fight_let_go": set()}     # the placeholders each list may use; (~
     67| #                                                                           (f507) a saved fight this game could~
     68| STOOD_PLACEHOLDERS = {"what", "who", "amount"}
     69|
     70|
     71| def _placeholders(line: str) -> set[str]:
     72|     return set(PLACEHOLDER.findall(line))
     73|
     74|
     75| def _fill(key: str, lines_: list[str], facts: dict, rng: random.Random | None) -> str:
     76|     """One of the lines whose placeholders the facts can fill, never the one shown last for this key, filled."""
     77|     facts = {k: str(v) for k, v in (facts or {}).items() if v not in (None, "")}
     78|     fit = [l for l in lines_ if _placeholders(l) <= set(facts)]
     79|     if not fit:
     80|         return ""
     81|     return _pick_from(key, fit, rng).format_map(facts)
     82|
     83|
     84| def stood_lines(rows: list[dict], rng: random.Random | None = None) -> list[str]:
     85|     """One plain line per ledger row telling that what it records stood, filled from the row's facts (labels, ne~
     86|     `facts` field with Bundle C's record). A row of a kind with no list, or with no facts a line needs, is told ~
     87|     out = []
     88|     for r in rows or []:
     89|         if r.get("wait_line") and r.get("elapsed_minutes"):
     90|             out.append(r.get("wait_opening") or r["wait_line"])
     91|             continue
     92|         kind = r.get("kind", "")
     93|         line = _fill(f"stood.{kind}", (F.get("stood") or {}).get(kind) or [], r.get("facts") or {}, rng) if kind~
     94|         out.append(line or _fill("stood_any", F["stood_any"], {}, rng))
     95|     return out
     96|
     97|
     98| def stood_any(rng: random.Random | None = None) -> str:
     99|     """(f464) One plain line that the deed stands, when its telling could not be written and no row of it has fa~
    100|     return _fill("stood_any", F["stood_any"], {}, rng)
  [engine/failures.py 215-221]
    215| def _pick_from(key: str, lines_: list, rng: random.Random | None) -> str:
    216|     """One of the lines, never the one said last for this key (the acting character's: engine/actor.py Caches)."~
    217|     said = actor.caches().said_failure
    218|     pick = [l for l in lines_ if l != said.get(key)] or lines_
    219|     line = (rng or streams.get("scene")).choice(pick)
    220|     said[key] = line
    221|     return line
5.1 How one line is picked. _pick_from(key, lines, rng): never the one said last for this key
   (actor.caches().said_failure[key]),
  chosen with rng or streams.get("scene"). _fill keeps the lines whose placeholders the row's facts can fill, then _pick_from,
     then
  .format_map(facts); returns "" when none fits. stood_lines: one line per row; a row with wait_line and elapsed_minutes
     yields its
  wait_opening or wait_line; else the stood.<kind> list; an empty result falls back to stood_any (so a row with no usable facts
  still produces a line). It never reads `told`, `op` or `say`; it needs only kind and facts.
5.2 Startup check on stood.<kind> (failures.problems, called by engine/data_check.py:1163): READ.
  [engine/failures.py 293-302]
    293|     stood = d.get("stood") if isinstance(d, dict) else None
    294|     if not isinstance(stood, dict):
    295|         bad.append("failures.yaml stood: needs one list per kind of ledger row")
    296|     else:
    297|         from engine import ledger
    298|         for kind in ledger.KINDS:
    299|             look(f"stood.{kind}", stood.get(kind), 6, STOOD_PLACEHOLDERS)
    300|         for kind in sorted(set(stood) - set(ledger.KINDS)):
    301|             bad.append(f"failures.yaml stood.{kind}: no such kind of ledger row")
    302|     return bad
  and the generic look() at 245-266 requires >= 6 distinct lines, no machinery words, no dash, placeholders only within
  STOOD_PLACEHOLDERS = {"what","who","amount"} (line 68), each fillable by the sample FACTS (line 62). A stood list per
     ledger.KINDS
  is required; a kind in data/rules/failures.yaml stood: not in ledger.KINDS is an error.
5.3 Every caller of stood_lines (COUNTED: grep -rn "stood_lines\|stood_any" outside tools/sim; READ each):
  - scenes/world.py:1260 recover_unshown: rows = saved rows with facts and not (wait_line and op in delivered_waits). No told
     filter.
  - scenes/world.py:2072 stood_standin: this turn rows with facts and not told (marks them told); else stood_any.
  - scenes/world.py:4574 observation_lines: a synthetic {"kind":"moved","facts":{"what":arrived}} row.
  - scenes/world.py:4604 show_conflict: facts.untold (Facts.untold, outcome_prose.read: this actor's passage_only rows with
    facts and not told, plus synthetic {"kind","facts":{"what"}} rows from op.transfers whose row is not told).
  - scenes/custody_return.py:353: stood_lines([row]) of a row at hand.
  - scenes/trade_narration.py:398: stood_lines([row], rng) for rows with facts, then row["told"]=True (399).
  - scenes/work_actions.py:276: a synthetic {"kind":"not_done","facts":{"what": job task}} row.
  stood_any callers: world.py:2072 only (plus failures.stood_lines internals). Tests: budget_data_459_test, escapes_837_test,
  part_line_715_test, road_rescue_live_drafts_c210_test, rollback_455_test, untold_moment_711_test (COUNTED by grep -l).

=====================================================================================================================
SECTION 6. Collisions
=====================================================================================================================
6.1 Keys passed to ledger.add by callers (COUNTED, ast script scratchpad/b25/addkeys.py over all .py outside tools/sim): 62
  ledger.add( call sites, 9 of them pass a **splat (features.py:240, matters.py:370, observation_answers.py:357,
  inventory_actions.py:75 and 816, party_actions.py:1230, part_actions.py:895; the splat contents are GUESSED not enumerated).
  Keyword keys (de-duplicated): amount say facts ref name to how target object_effect why of activity holder condition check
     hard
  degree minutes removed place_effect actor source selected origin speaker source_speaker minute overheard visible_to
     subject_kind
  subject_ref steps item lots count place elapsed_minutes sleeping stop interrupted wait_line observation concealed close asleep
  guarded spot quarry_stage species attempt withdrew_from who quest passage_only contract told what before after location
  route_decision step utterance recipient delivery speech_form occurrence.
  Kinds passed as literals: hurt arrived changed made left happened carried refused found not_done gained failed moved took
     given
  tended closed end departed. Other keys appear on rows written elsewhere (purse.move fields, custody_status, wait_shown,
  physical_publication, passage_only), e.g. rows[-1]["custody_status"] at custody_return.py:361 and
     row.update(physical_publication=)
  at physical_request.py:274.
  NOT among the keys: shown, cause, n, id, line, seen (COUNTED: absent from the list above). `actor`, `name`, `step`, `before`,
  `after`, `place`, `item`, `count` ARE used.
6.2 Reads or writes of those names on ledger rows in engine/ scenes/ services/ storage/ llm/ npc/ (COUNTED: grep with the
   pattern
  `get("shown")|["shown"]|"cause"|["n"]|r["id"]|get("seen")|["line"]...` over those dirs, then each hit judged by context):
  No hit is on a ledger row. The hits are other structures: engine/interpreter_context.py:177,191,223 focus["shown"] and the
  recent-inputs turn["shown"] (a reader projection, not the ledger); scenes/world.py:1854 `_op.present(op.id,"shown")` is a
  string how-value; world effect dicts "cause" (engine/drift.py:196,209,216; events.py:263,1236,1468; pulse.py:57,102,108;
  road_actions.py:152,342; arc_actions.py:669,675; obligations.py:110,198: effects and obligations, not ledger rows); "line" on
  moments/motives/party offers (moments.py:35,149,162; motives.py:42,45,74; party.py:205; matters.py:317); "id"/"n" on map,
  party, shop rows (many). engine/act.py:110 builds its own dict with "told": True (a local `row`, not a ledger row).
  scenes/world.py:1197 reads r["wait_shown"] from saved rows (a ledger key added by mark_wait_shown). Second pass (COUNTED):
     for every file in
  engine scenes services storage llm npc that mentions ledger.this_turn/last/add, op.rows or ["rows"], grep for "shown" "cause"
  "seen" ["n"] ["id"] ["line"] found only non-ledger uses (threads, roads, party, effects, the reader's focus["shown"] at
  interpreter_context.py:174-191 and turn["shown"] at :223, th["moment"]="shown" at matters.py:319,327). GUESSED: a ledger row
  read through a differently named local with one of those keys would not be seen by a pattern grep; the ast list of keys passed
  to ledger.add (6.1) is the firmer evidence.
  tools/judge_sheet.py:43 NOT_FACT_FIELDS = {"kind","op","say","facts","told","id","uid"} and engine/purse.py:127
  RESERVED = {"kind","amount","why","say","facts","op","told","of"} are the places where row keys are listed as the row's own.
6.3 Replay goldens see every row key: engine/recording.py:410 `"outcomes": ledger.last()` and tools/rerun.py:448 compare it;
   rerun.py
  :450-453 compares the saved ops' rows; :458 the presented list; :460 the hash of what was shown (recording.py:410 "shown").

=====================================================================================================================
SECTION 7. Tests that pin this machinery (COUNTED: 51 files in tools/sim match one of the patterns; relevant ones below. Files
that only matched "held"/"presentation" in an unrelated sense, e.g. situation_parts.held, purse.held, Registers.held, are
omitted: actor_caches_634, actor_reactions_c180, agreement_reader_c156, claims_482, coin_direction_806, follow, gate_leaks_729,
gate_speech_723, held_stock_545, intent_fields_646, live_gate_719, market_click_c131, marker_authority_c151, prefs_636,
recall_827, registers_633, road_relief_c210, side_gone_774b, tally_669, work_barter_c130.)
=====================================================================================================================
Assertions below are from the matching lines or the file docstring (READ the matches; whole files not read, GUESSED beyond
   them).
 - executor_463_test.py:59 an operation holds a line until its commit: op.lines == ["held until the commit"],
    op.rows[0]["op"]==op.id.
 - operation_record_462_test.py:32-40 op.lines is saved as the entry's "lines"; the entry shape {"lines","steps","kind","calls",
   "actor","gated"} is pinned; stale revision, retention, mark_shown clears an entry.
 - page_order_722_test.py:156-188 the one passage of a line has a place; later steps wait behind it; the stand-in for a lost
   passage takes its place; recover_unshown after (docstring + matches).
 - page_words_848_test.py:306 held lines carry no raw words (op.lines clean); :545 PASSED lists world.py recover_unshown and
    show
   as places words pass the gate; :635-654 the door classing; :908 op4.presentation() calls pinned.
 - pane_first_790_test.py:161-198 release() with hand-built held lists including ("marker", ([...],), {}) : pane shows first
    except
   behind a fight opening.
 - first_result_821_test.py:293 release() stamps the first result handed (turnlog.result_shown) for a held list with a marker.
 - part_line_715_test.py:55-57 line_standin == [] when a step failed and part line is the one line; stood_standin still says
   the deed stood.
 - untold_moment_711_test.py:80,97 stood_lines(rows[-1:]) for rows told after a long walk.
 - budget_data_459_test.py:51-53 stood_lines fills facts into one line per row; unknown kind falls to stood_any.
 - rollback_455_test.py (matches stood_lines) a rolled-back turn takes back rows, totals, caches (docstring).
 - gargoyle_467_test.py:91,131 after a crash after the commit the pending presentation has a marker and "Victory" calls; the
   next load shows them once and a second load shows nothing and changes no state.
 - interpret_outside_497_test.py:80-83 wraps Operation.presentation to check combat_state/panel are not in the record.
 - output_channel_635_test.py:266-276 an operation holds its channel's notes until it stands.
 - inspection_focus_c161_test.py:29,55,129 an op holds a ledger call; a partially shown presentation cannot authorize a
    reference;
   recover_unshown.
 - interpreter_context_c160_test.py:71-80,114-220 pane text stays out of prompts; presentation entry injected; recover_unshown.
 - handoff_view_c139_test.py:249,372-378 a second player's outstanding presentation (legacy entry without actor) and recovery.
 - input_outcome_c138_test.py:298-317 a committed purchase has unshown presentation; recover_unshown once, store.unshown()
    empty.
 - log_rows_628_test.py:57-62 and who_acted_629_test.py:83,130 the presentation entry is handed to the save with actor.
 - retention_471_test.py (docstring) turn log rows carry operations, stand-ins, recovered-on-load counts.
 - c-series recovery tests (each asserts recover_unshown() is true once and false after): action_contract_c208:198-206,
   contract_physical_c209:293, declaration_question_c200:137-138, displayed_price_c195:157, observation_wait_c125:158,
   pack_observation_c190:163-166, private_record_c158:224, purchase_handoff_c197:114, support_publication_c199:57-63,
   trade_publication_c128:125-128. Also (matched by marker/mark_shown/run_passages names, not read): approach_859,
   lodging_guest_c154, lodging_opening_c154, outcome_passage_c132, record_denial_c158, panels, standing, rollback_fields_579,
   turn_fields_628, observation_camp_c125, interview_evidence_c157, prepared_offer_turn_c205, telling_memory_761 (pins the
   presentation row is not state, line 275), side/others.
 - tools/rerun.py (not a sim test) replays goldens: outcomes, saved rows, presented, shown-hash (448-461).
 No test was found that names ledger.shown or a stand-in preceding a passage (COUNTED: none of the patterns match such a name).

=====================================================================================================================
SECTION 8. interpreter_context accumulate / committed; outcome_prose.read; ws.line_ops
=====================================================================================================================
8.1 accumulate (98-134) and committed (147-162). READ. accumulate is run over the saved ops (previous()) and at each commit
  (committed, called by commit_operation with the op's record BEFORE it is appended); for "line"/"action:" ops it turns each
  saved row of this actor into {"kind", "detail"} where detail = row["why"] (refused/failed) or row["say"] or facts["what"];
     skips
  rows whose "of" is another actor or whose "visible_to" lacks character:<actor>. It reads only kind, of, visible_to, why,
     say, facts.
  [engine/interpreter_context.py 98-134]
     98| def accumulate(turns, op, actor, submitted=None):
     99|     """Advance the projection alongside its operation, preserving the extra prior turn during a reread."""
    100|     if op.get("actor") != actor or not actor:
    101|         return
    102|     steps, kind, text = op["steps"], op["kind"], op["text"]
    103|     if text.startswith("#") or kind == "world:open" or kind.startswith("command:"):
    104|         return
    105|     rules = I["recent_inputs"]
    106|     new_turn = not turns or turns[-1]["steps"] != steps
    107|     if new_turn:
    108|         if not (text.strip() and (kind in {"line", "clarify"} or kind.startswith("action:"))):
    109|             return
    110|         turns.append({"steps": steps, "submitted": excerpt(submitted or text, rules["input_chars"]), "outcomes":~
    111|         del turns[:-(rules["turns"] + 1)]
    112|     turn = turns[-1]
    113|     if kind.startswith("action:"):
    114|         turn["single_action"] = kind.partition(":")[2] if "single_action" not in turn else ""
    115|     if new_turn and kind.startswith("action:") and op.get("inspection_ref"):
    116|         turn["inspection"] = {"op": op["id"], "ref": op["inspection_ref"]}
    117|     elif "inspection" in turn:
    118|         from engine.operation import players_own
    119|         if kind == "passage" and turn["inspection"]["op"] == op.get("inspection_source"):
    120|             turn["inspection"]["passage"] = op["id"]
    121|         elif kind != "passage" and players_own(kind):
    122|             turn.pop("inspection")
    123|     if kind == "line" or kind.startswith("action:"):
    124|         for row in op["rows"]:
    125|             if row.get("of", actor) != actor or ("visible_to" in row and f"character:{actor}" not in row["visibl~
    126|                 continue
    127|             detail = row.get("why") if row["kind"] in {"refused", "failed"} else ""
    128|             detail = detail or row.get("say") or (row.get("facts") or {}).get("what")
    129|             outcome = {"kind": row["kind"]}
    130|             if detail:
    131|                 outcome["detail"] = excerpt(str(detail), rules["excerpt_chars"])
    132|             turn["outcomes"].append(outcome)
    133|             del turn["outcomes"][:-rules["outcomes"]]
    134|     return turn
  [engine/interpreter_context.py 147-162]
    147| def committed(record, op, submitted, decision=None, passage_source=""):
    148|     actor = op["actor"]
    149|     if not actor:
    150|         return
    151|     turns = previous(record, actor)
    152|     if passage_source and op["kind"] == "passage" and turns and turns[-1]["steps"] == op["steps"]:
    153|         if (turns[-1].get("inspection") or {}).get("op") == passage_source:
    154|             op["inspection_source"] = passage_source
    155|     turn = accumulate(turns, op, actor, submitted)
    156|     if turn is not None:
    157|         if decision and op["kind"] == "action:" + decision["kind"]:
    158|             choices = turn.setdefault("decisions", [])
    159|             choices.append(decision)
    160|             del choices[:-I["actions_per_line"]]
    161|         record.setdefault("recent_inputs", {})[actor] = turns
    162|         return True
8.2 outcome_prose.read (121-176), the walk over op.transfers and ws.line_ops (lines 145-157). READ.
  It reads ledger.this_turn(); for "failed"/"refused" rows of the actor it collects lock failures and transfers; a
     passage_only row
  with facts and not told is `untold`; then for each op in [*ws.line_ops, operation.current()] it walks op.transfers
  (actor, flow, name, row): "left" adds a failed in-transfer; else flow is "succeeded" and, if its row exists and is not told,
     an
  UNTOLD synthetic {"kind": row["kind"], "facts": {"what": name}} is added to Facts.untold, which show_conflict prints with
  stood_lines when a passage contradicts the engine (world.py:4604).
  [engine/outcome_prose.py 121-160]
    121| def read(ws, actor_id: str, site) -> Facts:
    122|     """A successful later step can open the same lock or supply the same item."""
    123|     actor = ws.player_of(actor_id)
    124|     places = {actor.location: site}
    125|     closed = {lock["name"] for lock in site.locks if not locks.is_open(lock)}
    126|     failed_locks, transfers, untold, succeeded = set(), set(), [], set()
    127|     rows = ledger.this_turn()
    128|     for row in rows:
    129|         if row.get("kind") in ("failed", "refused") and row.get("of") == actor_id:
    130|             after = row.get("after") or {}
    131|             if after.get("lock_id"):
    132|                 place = after["place"]
    133|                 if place not in places:
    134|                     places[place] = ws.store.load_place(place)
    135|                 for lock in places[place].locks:
    136|                     if lock["id"] == after["lock_id"] and not locks.is_open(lock):
    137|                         failed_locks.add(lock["name"])
    138|                         closed.add(lock["name"])
    139|             item = after.get("item") or after.get("ware")
    140|             step = row.get("step")
    141|             if item and step in _IN | _OUT:
    142|                 transfers.add(("in" if step in _IN else "out", item))
    143|         elif row.get("passage_only") and row.get("facts") and not row.get("told") and row.get("of", actor_id) ==~
    144|             untold.append(row)
    145|     for op in [*ws.line_ops, operation.current()]:
    146|         if op is None:
    147|             continue
    148|         for who, flow, what, row in op.transfers:
    149|             if who != actor_id:
    150|                 continue
    151|             name = re.sub(r" x\d+$", "", what)
    152|             if flow == "left":
    153|                 transfers.add(("in", name))
    154|             else:
    155|                 succeeded.add((flow, name))
    156|                 if row and not row.get("told"):
    157|                     untold.append({"kind": row["kind"], "facts": {"what": what}})
    158|     transfers = {(flow, item) for flow, item in transfers if not any(
    159|         flow == actual and objects.same_thing(item, name) for actual, name in succeeded)}
    160|     aliases = {}
8.3 ws.line_ops: a LINE-scoped field of the turn's context (engine/actor.py:85 `"line_ops": _f(LINE, fresh=list)`, comment "its
  operations that stood, in order"). Filled: scenes/world.py:1852 `self.line_ops.append(op)` right after the commit and before
  release (so op.transfers and op.did are visible to later passages of the same line). Cleared: begin_line (world.py:1713-1717
     ->
  actor.turn_of(self).begin_line) resets every LINE field to fresh at the start of each typed input (input() at 1443-1456 calls
  begin_line). Not cleared mid-line: given_back/rolled-back ops are in line_failed, not line_ops (world.py:2151 sorts both).
  Readers (COUNTED by grep): compound_turn.py:39,244; custody_return.py:198; journey_sequence.py:35; world.py:1468 (not line_ops
  ->reload_meta), 1638, 2151, 2540, 2615, 2626, 2741, 2747; outcome_prose.py:145. READ the ones quoted.
  [engine/actor.py 84-92]
     84|     "last_crash": _f(LINE, fresh=bool),                    # the line's last failure was the game's own fault
     85|     "line_ops": _f(LINE, fresh=list),                      # its operations that stood, in order
     86|     "line_failed": _f(LINE, fresh=list),                   # ...and the player's that did not
     87|     "line_world_failed": _f(LINE, fresh=list),             # ...and the world's own that did not
     88|     "passages": _f(LINE, fresh=list),                      # the passages its operations queued
     89|     "line_untold": _f(LINE, fresh=list),                   # the passage operations told by a stand-in
     90|     "unshown_ops": _f(LINE, fresh=dict),                   # operations whose later lines wait on a passage
     91|     "waiting": _f(LINE, ROLLED, fresh=list),               # what waits behind the line's one passage (f722)
     92|     "collecting": _f(LINE, fresh=bool),                    # the line's actions are running