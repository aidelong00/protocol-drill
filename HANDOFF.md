# Protocol Drill — handoff script for the next session

Follow this to keep building Protocol Drill exactly where the last session left off (handoff: 2026-11-21, updated 2026-12-01).
Sections 0–3 are the procedure; 4–5 are the reference you'll need while changing things; 6–8 are tests, open threads, history.

---

## 0. Who this is for and how to work with them

- **The user:** a paramedic student studying San Diego County EMS (LEMSIS) protocols. Protocol Drill is their
  typing drill for memorizing the **County of San Diego EMS P-115 Medication List (7/1/2026)** and (since
  2026-12-01) the **adult and pediatric treatment protocols** from the 2026-27 packet, word for word.
  They use it mostly on their phone (Claude mobile app / phone browser), sometimes on a PC.
- **Standing preferences (always apply):**
  - Double-check yourself before giving any dosing, protocol or medication-indication answer.
  - Protocol study material must be the **full verbatim P-115 text**: never condense, shorten or reword the card data.
- **How they work:**
  - Requests arrive in small batches, often several in a row while you're still working. Handle them all.
  - They hate guessing. When a request changes behavior and could reasonably go two ways, ask **one** short
    question first (AskUserQuestion, 2–3 options, previews for layouts). Past examples where asking was right:
    the progress-bar rules, "warn vs. stop" for skipped words, one box per drug vs. names pre-typed in the box.
  - **Going live:** if they say "do not go live yet", make and test the change, report, and wait for "push it" /
    "go live". Otherwise, fixes and requested changes were published right away. When in doubt, ask.
  - Every change goes to **both** versions (Claude artifact and website).
  - Report briefly in plain language (they read on a phone): what changed, in their terms; anything that still
    behaves differently than they might expect; at most one offer. No internals or jargon.
  - Screenshots from them are photos of a screen: read the "You wrote" line and the card name, reproduce the exact
    input in a test, then fix.

## 1. Where everything lives

| Thing | Where |
|---|---|
| Claude version (artifact) | slug `b4eff82c-d9f9-4038-a0e1-5061c9accc87`, https://claude.ai/artifact/PLtae1h23avPqFDEyhwaHL, title "Protocol Drill", shared **public** (publishing needs `shared_live:'public'` and `artifact_title:'Protocol Drill'`). Live version at last update: see the latest commit message. |
| Artifact capabilities | `db` rules `[{path:"",read:"admin",write:"admin"},{path:"data/users/{self}",read:"interact",write:"interact"}]`, plus `user`. Each person's progress is the doc `data/users/<id>/state`. **Platform rule:** link viewers are "Viewers" and can never write the db, whatever the rules say (the tool also refuses to loosen rules on a public artifact). That's why the website exists. |
| Website | https://aidelong00.github.io/protocol-drill/ (GitHub Pages, branch `main`, root). Repo **aidelong00/protocol-drill** (public). The Claude GitHub App is installed on the account, so `add_repo` with `access:"push"` works. |
| Repo layout | `index.html` (built site), `config.js` (Firebase web config, public by design), `firebase.js` (bundled Firebase SDK: app, auth, firestore/lite), `manifest.webmanifest`, icons, `.nojekyll`, **`src/index.html` (the app source, same file as the artifact)**, `tools/` (build-web.py, fb-entry.js, setup.sh, run-tests.sh, tests/), this file. |
| Firebase | Project `protocol-drill-7743c` on the user's Google account. Google sign-in on. Authorized domain `aidelong00.github.io`. Firestore rules: `match /users/{uid} { allow read, write: if request.auth != null && request.auth.uid == uid; }`. Website progress = Firestore doc `users/<uid>`; signed out = this device only. You can't reach Firebase from the sandbox: the user changes the console. |

The Claude version and the website are separate apps with separate progress (Claude account vs. Google account).

**Two chats work on this app.** On 2026-12-01 another chat in this project published a "Learned in class" tab
(see the project doc `claude/protocol-drill-learned-in-class.md`) while this one was working. Before publishing,
always `get_artifact`: if the live version isn't the one you started from, download it with
`read_file(paths:['index.html'])` (it saves to a local file), diff it against your base, re-apply your patch on top,
re-test, and publish over the live version. Never publish your old copy over someone else's version. The website
repo gets the same merged file.

## 2. Start-of-session setup

1. `add_repo` owner `aidelong00`, repo `protocol-drill`, access `push`. Clone to **`/home/claude/gh-site`**
   (not `/home/claude/protocol-drill`: that path is the working copy of the source):
   `git clone --depth 1 https://github.com/aidelong00/protocol-drill /home/claude/gh-site`
2. `bash /home/claude/gh-site/tools/setup.sh`. This recreates `/home/claude/protocol-drill/index.html` (source),
   `/home/claude/web/` (build script and site files), `/home/claude/tests/` and `/home/claude/packet/cards.json`
   (test fixture). The tests and build script use these absolute paths.
3. Check that the source is current: `get_artifact` on the slug. If the live version isn't the one in the latest commit message (`1796932042-3ba2` at 2026-12-10), or
   isn't the one noted in the latest commit message, `read_artifact` it and save that HTML as the source
   (`/home/claude/protocol-drill/index.html` and `src/index.html`).
4. Baseline: `bash /home/claude/gh-site/tools/run-tests.sh` (`node` argument = grading suites only, a few minutes;
   the flows take about 10 more).
5. Rebuild `firebase.js` only if `fb-entry.js` changes:
   `cd /home/claude/web && npm init -y && npm i firebase esbuild && npx esbuild fb-entry.js --bundle --minify --format=iife --target=es2019 --outfile=site/firebase.js`

## 3. Change → test → publish loop

1. Back up first: `cp /home/claude/protocol-drill/index.html /home/claude/protocol-drill/index.vNN.html`.
2. Edit the source with small Python patch scripts that **assert each search string matches exactly once**
   before replacing. Gotchas: use literal characters for curly quotes and `•`; in Python string literals `\u{...}`
   is a syntax error, so put emoji in literally; JS regex backslashes need doubling inside normal Python strings.
3. Add a test for the new rule or flow. Grading rules get a node test (copy the header of any `*.test.js`: it
   evals the CORE and DATA blocks). UI behavior gets a `flowNN.py` (copy `flow30.py`: settings are seeded via
   localStorage, cards are found by name).
4. Run the tests. Re-run any flow that fails once before debugging: flows 20/25/28/29 pick random cards.
5. "Don't go live yet": stop here and report.
6. **Publish the Claude version:** `get_artifact` (for the live version), then `publish_files` with
   `{slug, base_version:<live version>, shared_live:'public', artifact_title:'Protocol Drill',
   files:[{as:'index.html', path:'/home/claude/protocol-drill/index.html'}], label:'<short change note>'}`.
7. **Publish the website:**
   ```bash
   python3 /home/claude/web/build-web.py            # fails loudly if a source string it patches has changed
   cd /home/claude/gh-site
   cp /home/claude/web/site/index.html index.html
   cp /home/claude/protocol-drill/index.html src/index.html
   cp /home/claude/web/build-web.py tools/          # if you changed it
   git add -A && git -c user.name=aidelong00 -c user.email=aidelong00@users.noreply.github.com commit -m "<what changed>

   <attribution lines from this session's system reminder>"
   git -c push.negotiate=true push
   ```
   Then wait about 50 s and run `gh api repos/aidelong00/protocol-drill/actions/runs --jq '.workflow_runs[:1][]|{status,conclusion,sha:.head_sha[0:7]}'`
   to confirm the deploy. Run `web1.py`/`web3.py` after building. A long chained command once came back as
   "did not run", so check `git log -1` before assuming it pushed.
8. Tell the user it's live and to refresh.

**What `build-web.py` does to the source:** adds manifest/icon/theme tags, loads `config.js` + `firebase.js`;
adds CSS for the account row; keeps `store.uid`; replaces the whole block from `/* Account sync:` through
`function updateSync(){…}` with the Firebase version (sign-in popup with redirect fallback, `users/<uid>` doc,
merge/pull logic, sign-out clears the device, account-switch safety); puts `${acctHTML()}` above `${dayRow()}`
on the home screen; adds `signin`/`signout` actions; replaces the Claude hot-reload line with `start({})`. If you
rename anything it searches for, update the script.

## 4. App architecture (one file, about 2,500 lines)

- **Layout:** CSS → HTML shell → one script. Inside the script, `/*CORE-START*/ … /*CORE-END*/` is the grading
  engine (pure functions; node tests eval this block), and `/*DATA-START*/ … /*DATA-END*/` is the P-115 data and
  the decks. After those come the store and sync, then the UI.
- **Data:** `MOA [drug, text]`, `CLASS`, `IND [drug, text, protocols]`, `CONTRA [drug, text, none?]`, `PEDS`,
  `DOSE`, `ADV [drug, text, mnemonic]`, `NOTES`; `CLASS_ALT`, `MOA_ALT` (allowed phrase swaps).
  `BUILTIN` decks and item flags:
  - `moa`: `nw, eff, andok, alt`
  - `class`: `any, phr, alt`
  - `ind`: `nw, p` (protocols)
  - `contra`: `nw, none`
  - `dose`
  - `peds`: `na`
  - `adv`: `mn, any, lenient`
  - `notes`: `nw, any`

  Drug cards: `cardDeck(name)`, id `'card:'+name`, sections in `CARD_ORDER` (class, moa, ind, contra, dose, peds,
  adv, notes). The Albuterol / Levalbuterol card has a separate MOA item for each drug. Custom decks use
  `question :: answer` with `[key words]` (see `EXAMPLE`).
- **Grading core:**
  - `norm` lowercases, then runs `spellNumbers` (number words and ordinals to digits), then hyphen/range rules, then `SYN`.
  - `ABBR` with `canonRef`/`canonUser`, plus `LONGS`/`badExpansions` (a spelled-out term must be right if it's given).
  - `tokEq`: OSA fuzzy matching with length tolerance and a 3-letter plural rule, `EQUIV`, the `OPPOSITE` guard.
  - `LEEWAY.keys`/`LEEWAY.exact` and `CRIT`.
  - `refOf` (cached).
  - `userToks`: `smallTypo`, doubled-word `dedupe`, `EFF` effects→activity, `SAME_WORDS`, leeway filter.
  - `gradePlain`: LCS plus displaced words (`ORDER_SLACK=2`, `ORDER_MAX=2`), critical extras, slash-"and",
    "or"-for-"and", mistake clusters.
  - `anyMatch` (any-order lists and phrase groups), `gradeKeys`, `gradeProt`, `gradeItem`.
  - `fixTargets` (mistakes become clause ranges, which are merged).
  - `liveCheck` (warn/stop, plus marks for the stop screen).
  - `nextWord` / `nearLast` (alignment that prefers nearby matches, `NEAR_GAP=0.3`).
  - `partialInfo` (grade only the typed part).
- **State:** `store` in localStorage `pdrill:v1`:
  - `settings {mode:'keys'|'exact', auto, live, prot, warnMiss, mnemView, v:3}`
  - `progress {deckId: {streak, learned, mastered, strikes, lastPct, lastMisses, lastAt…}}`
  - `custom`, `mnem`, `mnemLast`
  - `streak {days[], today{d,k[]}}`
  - `runs {deckId: run | {gone:t}}`
  - `stamp {part: time}`, `updatedAt` (plus `uid` on the web)

  Sync works through `mergeStores` (part by part, newest wins; streak days are unioned; runs compared by `t`),
  `adoptStore` (a drill on screen jumps to the newer run), read-before-write, and a pull on focus, on visibility
  and every 30 s.
- **Run object:** `ids, queue, cleared, missed, missCount, phase ('answer'|'retype'|'correct'), fix {targets,i}, pres
  (per-showing flags: missed, hinted, assisted, redo, fail, nw), last, draft, t`. `normFix` merges every fix target
  into **one** step (`part` with `texts`/`n`, or `full`, plus `prot:true`; or `memory` after a stop or cut-off).
- **Screens:** home, drugs, protos, plist (`ui.grp` 'a'/'p', search in `ui.pqa`/`ui.pqp`), cards, drill, results,
  study, edit, about. Back buttons come from `backFor(deck)` / `backBtn(deck)` / `goBack(deck)`.
- **Treatment protocols** (added 2026-12-01):
  - Data: `PROTOS` in the DATA block, one line of JSON: `{id, num, t (title), g ('a'|'p'), parts:[[stage, lvl, text]],
    n (notes)}`; `lvl` is 'BLS', 'ALS' or 'BLS and ALS'; `stage` is '' or e.g. 'Predelivery' (S-133/S-166 only).
    Text keeps bullets ("• ", two spaces per nesting level), Ⓐ (AEMT mark), ✪ (public-safety footnote mark) and
    superscript footnote digits; the grader ignores all of those (norm drops non-ASCII). `˂` was turned into `<`.
  - Made from the user's "2026-2027_Protocol_Packet.pdf" (pages 75-153) with `tools/protocols/build.py`
    (spec.json maps pages to protocols; ext.py has helpers). Put the PDF at `/home/claude/pk/packet.pdf`, run
    `python3 build.py` there; it writes protos.json and coverage.txt (any text not captured: should be empty).
    Then convert to the `const PROTOS=` line (see the snippet in history). The PDF itself isn't in the repo.
  - Decks (outside CORE/DATA): `protoDeck(pid)` = id `proto:<pid>`, `card:true, proto:true, ordered`, sections =
    parts then Notes, item `{d:'Title (S-xxx)', a, sec:pSec(stage,lvl), nw:1, ac:1}`. `sideDeck(g,'BLS'|'ALS')` in
    `PDECKS` (ids `pbls-a`, `pals-a`, `pbls-p`, `pals-p`, `pside:true`): one card per matching part, shuffled,
    `lab` = label with stage. `pSec` registers section descriptors (`psec:stage|lvl`) in `BY_ID` (ask/hint/ph only).
  - `acronymOf(text)` (CORE): first letter of each line, uppercase; a line starting with a number gives the whole
    number (sign kept: "≥20"); bullets, "1."/"a." list markers and footnote marks skipped. Button `#acBtn` + panel
    `#acPanel`, shown on `item.ac` while answering (not on the redo step); `pres().ac`; using it sets `hinted`
    (hintKind 'acronym' / 'acronym+next'). Review page shows "Acronym: …" for every protocol entry.

## 5. Behavior rules agreed with the user (don't regress these)

### Grading
- Typos are forgiven. Words that change treatment must match: **and/or, numbers, units, routes, not/no,
  comparison signs** (type `>=`/`<=` for ≥/≤).
- "Word for word" switch off (`keys`) makes the small words optional (the `LEEWAY.keys` list). On (`exact`), only
  a/an/the/but are optional.
- **Typos of small words** count as those words ("te"/"teh"/"hte" = the, "fo" = of, "ot" = to), unless the typed
  thing is a real word anywhere in the cards ("iv", "im") or a word start ("non", "anti", "pre"…).
- **Doubled words** are ignored ("and and", "heart heart rate") unless the card itself repeats the word. Doubled
  numbers, "not" and "no" still count.
- **Extra words count (2026-12-05).** Any word you add that isn't in the card is a mistake, named as extra "…" in
  the Missing or wrong line (user's case: "management of mild, moderate, and acute pain" for Acetaminophen's
  "Management of acute pain" passed before). Same words the mistake warning already flagged live. Not counted: the
  small words you may leave out (mode's `LEEWAY`), a joining "and"/"or", a doubled word (also "calcium calcium
  chloride"), a word split in two ("mu opioid", "ST segment"), an abbreviation right after its own term
  ("Wolff-Parkinson-White (WPW)"). Counted: an abbreviation in the wrong place ("Lown-Ganong-Levine (WPW)").
  Extra words in a row are one mistake; a wrong word where a card word is missing is named once (as the card word).
  Code: the `strays` block in `gradePlain`. When fixing a part, the whole answer typed out right also passes, and on
  two-drug cards the "Naloxone:" label isn't graded against the part (`gradePart`); empty drug boxes add no
  "Name:" line (`composeDrugs`). Test: `extra`.
- **Same meaning:**
  - within = in, onto = to
  - effects = activity (on cards that use "activity")
  - NSAID = nonsteroidal anti-inflammatory drug (either one or both; any hyphenation)
  - WPW = Wolff-Parkinson-White, **LGL = Lown-Ganong-Levine** (either one or both, any hyphenation). A typo in a
    hyphenated name ("Lown-Ganog-Levine", "Wolff-Parkinson-Whit") is forgiven like the spaced form (`canonUser`
    matches the joined word against the term with `tokEq`).
  - ASA = aspirin, "sodium bicarb" = sodium bicarbonate, "not given" = withheld
  - 5-HT3 is one token
  - hr = heart rate = hour where it fits
  - **numbers written out** = digits ("beta two" = beta-2, "three times" = 3 times, "twenty-four" = 24)
  - **ordinals** ("second-degree" = 2nd = 2), but "6-second" stays a length of time
- **"B of A" = "A B":** "synthesis of prostaglandin" = "prostaglandin synthesis", "action of acetylcholine" =
  "acetylcholine action" (either way round, "the" allowed in between). Applies only when the card has one form and
  not the other; never with and/or, not, no or numbers. (`ofSwap` in `userToks`.)
- **Spoken forms (voice to text, 2026-12-01):** SBP/systolic blood pressure, MR/may repeat, mL/milliliters, BHO/BHPO
  were already in; added PRN = "as needed", BH = "base hospital", O2 = oxygen (and "02"), SpO2 = "O2/oxygen
  saturation", EtCO2 = "end tidal CO2/carbon dioxide", CO2, RR, CPR, ECPR, BVM, AED, AICD, VAD, TAH, CPAP, LOC = level
  of consciousness, NPO = nothing by mouth, PO = by mouth, ODT, MDI, ET/NG/OG spelled out, ALS/BLS/EMS/EMT, ROSC, TOR,
  v tach / v fib, STEMI, LBBB/RBBB, COPD, TIA, SOB, BS = blood glucose, BSA, MCI, IC, AMA, ED = emergency department,
  BPM, AAA, EJ, TKO, HOB, LBRT, COWS, D50, C-spine, cmH2O, "for example". Spoken signs: "greater than (or equal to)",
  "less than (or equal to)", "plus", "times" (= x), "percent", "slash" (dropped), liters/pounds/deciliters/milliamps,
  Fahrenheit/Celsius, ratios "1 to 10,000" = 1:10,000. **Optional words:** mmHg (also "mm Hg", "millimeters of
  mercury"), "degrees" (from °), "per". All in `ABBR`/`SYN`/`LEEWAY`. Engine changes that came with it: spoken
  comparisons are ABBR phrases (not norm regexes) so a card's own "less than" reads the same; canonUser may skip a
  small word *inside* a term in keys mode (`longAt`); canonRef never merges words into a small optional word
  (SO, e.g.); smallTypo leaves alone the card's pre-merge words and words of applicable spelled-out terms
  (`rawSet`, `longWords`); next word shows only the rest of a term once its first words are typed. Test: `voice`.
- **≥ / ≤ without "or equal to" (2026-12-07, user's rule):** typing ">" (or "greater than") where the card has
  "≥" (and "<" for "≤") is **accepted with a note**: "Correct, but check the sign" + "The card says “≥90” (greater
  than or equal to), not “>90”." (`EQUIV` 'gte|gt','lte|lt'; `signNotes()` in `grade()` returns `g.signs`; the
  extra-sign count lets ">" stand in for a spare "≥"). The other way round (≥ typed where the card has >) still
  fails. The packet prints some ≥ as ">" with a drawn line under it; those five spots now read ≥ (S-126 SBP ≥100,
  A-fib Rate ≥180, S-138 SBP ≥90 twice, S-163 Adjunct AICD firing ≥2), and `tools/protocols/build.py` detects the
  underline. Tests: `sign`, `flow36`; v3/grade2/fix were updated to the new rule.
- Abbreviation or spelled-out term are both fine. If both are given, the spelled-out part must be right
  ("supraventricular bradycardia (SVT)" fails).
- Opposites are never typos: hyper/hypo, brady/tachy, incr/decr, inter/intra, and so on.
- **Order:** up to 2 words out of place, each within 2 positions, passes with an order note. More than that fails.
- **"and/or" is word for word:** "and" or "or" alone fails, "or/and" fails, a doubled "and and/or" passes.
  "and or" without the slash passes (punctuation is never graded).
- An extra "and"/"or" joining a list is fine, except "IV and IO" for "IV/IO".
- **Mechanisms only:** a joining "and" can be left out ("glucose, inhibits…"). Writing "or" in its place fails.
  "and/or" stays word for word. Show next word still shows the "and".
- **Dose boxes: the drug's own name is optional (2026-12-10, user's rule: "if it says the drug itself in the dose box
  it can be omitted because obviously it's that drug").** Adult and pediatric dose items (`dn:1` on DOSE/PEDS, also
  in drug cards) get `optsOf(item).dn = drugToks(item.d)`: the name's token sequences (whole name only: "calcium
  chloride"/"CaCl2", never the "calcium" of "calcium channel blocker"; "albuterol" and "levalbuterol" separately;
  Bup-Nal also "Suboxone", `DRUG_ALSO`). Card side: `andSkips` makes those tokens optional (checked before the
  slash guard, so "albuterol/levalbuterol" is optional too). Your side: `userToks` drops them, wherever you write
  them (so writing "Fentanyl" where the box doesn't name it is fine, typos too via `tokEq`). Not optional: the
  concentration ("1:10,000"), "D10" (Claude's call, offered to the user), "Push-dose", any other drug in the box.
  `nextWord` reads with the name kept (`dn:null`) so it still shows the name. Test: `drugname`; `v6` now expects
  "324 mg chewable PO" to pass for Aspirin.
- **mg/dL is optional (2026-12-10, user's rule: "for blood sugars you don't need to write mg/dL every time").**
  Every mg/dL in the cards and protocols is a blood sugar (16 places). Works like mmHg: `ABBR` `mg dl` / `mg per dl`
  → `mgdl`, which is in both `LEEWAY` sets (and canonRef merges it like mmhg). "mg" alone is still an extra word,
  and the number still counts. Show next word skips it, like mmHg.
- **The "or" that ends a comma list can be left out, on every card and protocol (2026-12-10, user's Activated
  Charcoal case: "Caustic agents, hydrocarbons, liquid ingestions" for "…, hydrocarbons, or liquid ingestions").**
  Writing "and" in its place fails ("“and” for “or”"), except on lenient (adverse-effect) cards. Only ", or"
  (comma right before it); never part of "and/or". Show next word still shows the "or". Code: `x.lor` in `refOf`,
  `andSkips`, the `andOr` block in `gradePlain`. 39 such "or"s (4 on cards, 35 in protocols). Test: `listor`.
  (Claude extended it from the one card to every list "or" and told the user; a list-ending "and" outside
  mechanisms is still required.)
- Aspirin mechanism: "antipyretic and analgesic" may be swapped.
- **Class cards:** comma phrases in any order. Flipping words inside a phrase passes with an order note (not a
  fail). Phrases must stay under their drug label. Bup-Nal: "partial opioid agonist" = "opioid partial agonist".
- Adverse effects: any order, lenient. Mnemonic views (book / A–Z / custom). Show answer lists them in the view
  last used for that drug.
- **Memorize acronyms (2026-12-11, user's request):** a deck that's a subsection of Adverse effects on the Drugs tab
  (row right under it, indented with a connector: `.row-sub`; deck `ACR_DECK`, id `acr`, `sub:'adv'`, not in
  `BUILTIN` so VOCAB/tests that loop over BUILTIN don't see it; in `decks()` and `BY_ID`). One card per drug (25):
  type the first letter of each adverse effect, **in the view you last used for that drug** (user's choice: book
  order, A–Z, or your own mnemonic's order; book order if you never switched, the global mnemView setting doesn't
  apply): `acrView(d)`, `acrList(it)`. Item getters `a` (letters), `hint` ("First letter of each adverse effect, in
  A–Z order"; the card shows `item.hint` over the deck hint) and `n` (the effects in that order, shown after
  checking and on Review). `sig` uses the effects, not the letters, so switching views doesn't restart a run.
  Grading `gradeAcr` (CORE): letters in order, spaces/case/punctuation ignored, missing named "letter 5 “H”", extra
  "extra “X”"; a miss is `special` (retype the whole thing). No mistake warning, no cut-off, no "count as
  correct" link, no Show mnemonic; Show next word gives the next letter (`acrNext`). Review intro is `deck.lede`.
  Tests: `acr`, `flow37`.
  **Changing the order after the answer shows (2026-12-11, user's request):** on the answer screens (right or
  missed) an "Order for this drug" panel (`acrPanel`): Book order / A–Z / Mine, and for Mine your mnemonic with
  Edit, or a box to write one (Enter saves; Delete). It uses the same saved choice and the same `mnview` /
  `mnedit` / `mnsave` / `mndelete` actions as the Adverse effects mnemonic panel; `repaintMn()` repaints the whole
  card for acronym cards, so the answer letters and the card hint switch at once and what you typed stays. A saved
  mnemonic that spells out fewer than half the effects says so (book order is used; `mnemonicPicks`). Test: `flow38`.
- Notes: bullets in any order. Contraindications "None" and peds "NA" accept variants (`NONE_OK`/`NA_OK`).
- Indications: protocol numbers when "Ask for protocol numbers" is on. Numbers only is fine; extra numbers are flagged.
- "Count my answer as correct (the grader missed a synonym)": when used on the run's only miss, it undoes the run's fail.

### Screens and flow
- **Home:** header (tag, About button, title), then on the website the account row (just the email + Sign out, or
  "Sign in with Google"), then a centered row with the date (e.g. "November 21, 2026") and "🔥 N day streak",
  then one settings card of switches: Word for word / Mistake warning / Warning counts as a miss / Ask for
  protocol numbers / Skip ahead after a correct answer. Then **Study** with two tabs, **Drugs** and **Treatment
  Protocols**, then Your decks (custom decks stay on home). Explanations live on the About page. No color stripes or
  drug-class labels (they gave answers away).
- **Drugs tab:** Learn a drug card, then the 8 medication-list decks (what used to be on home).
- **Treatment Protocols tab:** Adult, then Pediatric (user chose separate groups), each with three blocks: Learn a
  protocol (list with search by name or number, Review button per protocol) / Learn every BLS protocol / Learn every
  ALS protocol. Back buttons: drill → "Adult protocols"/"Pediatric protocols" or "Treatment Protocols"; drug decks →
  "Drugs"; drug cards → "Drug cards"; About/edit → "Home".
- **Protocol rules agreed with the user:** text is word for word. Each area of S-127 (and S-163) is its own protocol
  (CPR / Arrhythmias page 1, Unstable Bradycardia, SVT, A-fib/flutter, VT, VF/pulseless VT, PEA, Asystole/TOR, ROSC,
  Adjunct Cardiac Devices, ECPR Criteria); those have only an ALS side, so they're not in the BLS deck. Notes and
  footnotes under the boxes are a **Notes** section in Learn a protocol only (user's choice), not in the BLS/ALS
  decks. Charts, flowcharts and forms are **left out** (user's choice): FAST-ED, COWS, DuoDote charts, ECPR and
  traumatic-arrest flowcharts, birth report form, neonatal target-SpO2 table. S-133/S-166 keep their stages
  (Predelivery, Delivery, Mother Post-Delivery, Neonatal Post-Delivery) as separate sections/cards; "BLS and ALS"
  parts are in both the BLS and ALS decks (Claude's call, mentioned to the user).
- **Acronym** (protocols only, user's choice): first letter of every line of the section; a line starting with a
  number shows the full number ("100% O2 via mask" → 100). **Counts as a miss** (user's choice), like Show next
  word. All other drill features (warnings, next word, skip, drafts, progress, decay, streak, drill one) apply.
- **Deck progress bar:** shows "x% learned" (share of first-try answers in the last full run; starts at 0%).
- **Learned:** a perfect full run (no misses, no go-backs) makes the deck Learned, and the mastery bar starts at
  10%. Each further perfect run adds 10%.
- **Mastered:** 10 perfect runs in a row.
- **Failed runs:** a run fails at its first miss. A failed run puts the mastery bar back to 0%. Two failed runs in a
  row: Mastered drops to Learned, and Learned drops to 0. A perfect run clears the strike. Drill-missed (subset)
  runs don't count. The results screen warns about a failed run.
- **Decay:** 169 h without finishing a full run resets the deck to 0. A red h:mm:ss countdown shows top-right of
  the deck row for the last 24 h.
- **Streak:** a day counts after **3 different things answered with no mistakes** (cards in any deck, or drug-card
  sections). Repeats count once. Missed-then-retyped doesn't count; "I was right" does. Days follow the phone's
  calendar. The streak shows the count through yesterday until today counts. The fire stays grey until today counts
  (Claude's addition, offered to change). Streak days merge across devices.
- **Drill header and buttons:**
  - Back button: an outlined pill ("‹ All decks" / "‹ Drug cards").
  - Drug-card header: the section is the big title, with the drug small and grey above. In regular decks, the deck
    name is small and the drug big.
  - Buttons: **Check**, **Show answer** beside it, **Show next word** full width under them (greys out after use;
    using it counts as a miss).
  - Switches under the box: Mistake warning and Warning counts as a miss.
- **Skip for now** (any deck, next to Show next word): the card or drug-card section goes to the end of the line and
  comes back after all the others. A skip is not a miss, but a hint or warning already shown on that card still
  counts. Shown only before you've answered, not during a drug card's "once more from memory" step, and not on the
  last card left.
- **Drill one thing:** every card or section on the Review page has a small **Drill** button. It starts a practice
  run of just that one ("just this section" in the header; back button goes to Review). It doesn't count toward the
  deck's progress, isn't saved, and never touches a run of the whole deck you have going (`run.one`; `saveRun`
  skips it, `adoptStore` ignores it). The result screen offers "Drill it again" / "Back to review". Correct answers
  still count toward the daily streak.
- **Opening and backing out isn't progress:** a run nothing was done in (nothing cleared, missed, skipped or typed,
  no hint) isn't saved (`untouched(r)`; `saveRun` and `startDeck` skip it), one that becomes untouched again (typed,
  then erased) is dropped when you leave the drill, and the list never shows "In progress 0/x" for it.
- **Typing is saved with the run** and comes back when you return, on any device. A revealed next word still fits it.
- **Show next word:** uses the alignment that stays near your position. Words you typed out of order count as
  done. A wrong word at the end counts as your try at that spot. A half-typed word (no space yet) keeps showing that word.
- **Mistake warning:**
  - "Something's off…" shows 2 words after a slip. A stop comes 5 words after.
  - **Skipped words** warn as soon as the 2 words after the gap match, and stop 2 words later.
  - A stop cuts the box back to the start of that sentence. The stop screen shows the full answer with the problem
    in **bold** and "You wrote: …" with your wrong or stray word in bold.
  - Extra words are never inserted into the answer as "+word" (the user found "+3 +6 +12" confusing). They're
    named in the "Missing or wrong" / "Still not right" lines instead (e.g. extra "3"), and extra protocols as
    "extra protocol S-…".
  - A warning counts as a miss unless that switch is off. A stop is always a miss.
- **After a miss:**
  - "N mistakes: fix just this part / fix these parts / retype the whole answer" (3 or more mistakes means retype
    the whole answer).
  - When you retype a part, the full answer on top shows mistakes in **bold** and only the dashed retype box is
    highlighted.
  - **Everything is one step with one Check:** two parts go in one box with "…" between them, and the protocols box
    sits on the same screen. A failed Check adds a "Still not right: …" line. Overlapping parts are merged, so
    nothing appears twice.
  - Drug cards ask for the section once more from memory afterwards.
- **Show answer:** with nothing typed, it shows the answer and you retype the whole thing. Typed and right: counts
  as correct. Typed to the end with mistakes: the normal fix. Typed partway: a **cut-off**.
- **Cut-off** happens on Show answer partway, Check after a stop, or Check while the warning is showing. Only what
  you typed is graded; the part you haven't reached isn't a mistake. Your text stays in the box. The screen says
  "Fix the bold part, then keep going from where you left off", and it counts as one miss. Pressing Check on an
  unfinished answer with no warning or stop still grades the whole answer (offered to change).
- **Two-drug cards:** the Bup-Nal class card shows one box per drug with fixed "Buprenorphine:" / "Naloxone:"
  labels. Enter moves to the next box, and in the last box it checks. The boxes are written into the hidden main
  box as "• Name: …" lines. The Albuterol / Levalbuterol mechanism sections show "Albuterol:" or "Levalbuterol:"
  above the box.

### Saving and sync
- The run in progress, deck progress, streak and settings follow the account across devices, merging part by part
  so two devices never overwrite each other. A device catches up when you come back to it, and a drill that's open
  jumps to the newer spot. Restarting or finishing a deck on one device doesn't bring the old run back on another.
- Website: signing out clears the device. A device's copy is never pushed into a different account.
- Updates never touch anyone's saved progress. Only a half-finished run whose deck wording changed starts over.

## 6. Tests (`tools/tests`, run with `tools/run-tests.sh`)

- **Grading (node):**
  - `v3`–`v8`, `grade2`: core grading and live check.
  - `abbr`: abbreviations. `andor`, `andor2`: and/or rules. `cls`: class phrases. `fix`: fix parts.
  - `mnorder`: mnemonic order. `dup`: doubled words on every card. `skip`: skipped-word warnings vs. flips.
  - `numw`: number words. `andopt`: optional "and" in mechanisms. `smalltypo`: small-word typos.
  - `ofswap`: "B of A" = "A B" (replays the user's Acetaminophen answer).
  - `voice`: spoken / spelled-out forms on every card that uses each abbreviation.
  - `extra`: extra words fail (Acetaminophen case), with the forgiven cases. `lgl`: LGL = Lown-Ganong-Levine.
  - `listor`: every list-ending ", or" can be left out; "and" in its place fails. (`grade2` skips those "or"s.)
  - `mgdl`: mg/dL optional on every card and protocol section that has it.
  - `acr`: acronym grading and next letter.
  - `drugname`: every dose box passes with its own drug name left out or added; concentration, D10, other drugs count.
  - `proto`: protocol data shape, acronym rules, and every protocol section typed as shown passes (both modes),
    live check stays ok, next word works.
  - `grade.test.js` was retired: it predates the verbatim cards.
- **Next-word accuracy:** `nwacc.js` compares the source with a saved baseline. Before a change that touches next
  word, run `cp /home/claude/protocol-drill/index.html /home/claude/protocol-drill/index.base.html`, then run it
  after the change.
- **Flows (Playwright):**
  - 33: Drugs / Treatment Protocols tabs, protocol card, Acronym, BLS/ALS decks, back buttons.
  - Older flows reach the medication decks through the Drugs tab (they click it first via `evaluate`).
  - 5/7/8: core drill, search, results. 9/17/18: progress bar and mastery. 10/11: assisted cards, stops, warnings.
  - 12: class and redo. 13: mnemonic views. 16: next word "ions".
  - 19: drafts. 20/21: retype fixes and protocols. 22: skip warn/stop. 23: streak and back button.
  - 25/26: one-step fix. 27: drug boxes. 28: warning switch. 29: Show answer. 30: cut-off (replays the user's
    Magnesium Sulfate typing). 31: Skip for now. 32: drill one thing from Review.
    34: opening a deck and backing out leaves no "In progress 0/x". 37: Memorize acronyms (row, views, Review, miss,
    run kept after switching a view). 38: changing the order / mnemonic after the answer shows.
- **Sync:** `web1` (one device), `web3` (two devices), `art2dev` (Claude version, two devices), `migrate`
  (old run keys). `web2` takes screenshots.
- `livecal.js` replays the Calcium Chloride skipped-words case.

## 7. Open threads (offered to the user, not decided)

1. Check on an unfinished answer with no warning or stop grades the whole answer. Offered: treat it as a cut-off too.
2. The streak fire is grey until today counts. Offered: always lit.
3. "and or" without the slash passes. Offered: require the slash.
4. The stop screen shows the whole answer. Offered: show only the sentence with the mistake.
5. Next-word trade-off: an extra word typed at the very end now skips one word ahead (94% vs. 98% before).
6. 3 of 211 skipped-word cases (in the last couple of words of an answer) aren't caught live; Check catches them.
7. The website saves on every typing pause (a read and a write each time). That's fine on Firebase's free tier for
   a few users. If many classmates use it, lengthen the save delay.
8. Old `ABBR` entries for "1st"/"first" are dead code now (ordinals become digits first). Harmless.
9. Acronym skips "1."/"a." list markers (shows the first letter of the item instead of 1, 2, 3). Not asked about.
10. Dose boxes: "D10" (Dextrose) is still required, like epinephrine's concentration. Offered: make it optional too.

## 8. History (what was built, in order)

Verbatim P-115 cards and decks, then: typo-tolerant grading with critical words; mistake warning; Show next word;
drug cards; progress bar with Learned/Mastery and 169 h decay; one settings card plus an About page; color
stripes removed; "within" = "in"; drafts saved; bold-vs-highlight on misses; doubled words; errors marked in the
text; "or/and" fails; Claude-account limits found, then the **website** (GitHub Pages + Firebase Google sign-in,
autosave, two-device sync tests); Mistake warning renamed; skipped words warn, then stop; stop screen shows the
answer with bold; daily streak and date row; clearer back button; runs synced across devices with part-by-part
merging; next word prefers nearby matches (Ipratropium "acetylcholine" case); number words; one-step fixing; box
per drug; onto = to; optional joining "and" in mechanisms; warning-counts-as-miss switch (home and card screen);
Show answer checks typed text; fix parts never doubled; small-word typos ("te" for "the", Glucagon case); cut-off
grading of only the typed part (Magnesium Sulfate case). Handoff script; then "synthesis of prostaglandin" =
"prostaglandin synthesis" (Acetaminophen case); Skip for now; Drill one card or section from Review; no "+word" markers in shown answers. 2026-12-01: Treatment Protocols
(58 protocols from the 2026-27 packet), Drugs tab, Acronym; grader fixes found by the protocol text: "15 to 33 kg"
in exact mode (refOf now reads a standalone "to"/dash between numbers as a range), and two typed words are no
longer joined when the card itself has them side by side ("<70mm Hg" on a card that also says "mmHg").
2026-12-05: extra words count as mistakes; LGL = Lown-Ganong-Levine. 2026-12-10: a list-ending "or" may be left out; mg/dL optional; a dose box's own drug name optional. 2026-12-11: Memorize acronyms deck.

`nwacc.js` last results: verbatim 100%, swapped words 98.5%, wrong word 86.8%, word from later 83.3%, inserted
word 93.9%.
