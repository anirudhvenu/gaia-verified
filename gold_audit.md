# GAIA-Verified — an audit of the GAIA validation split

**27 of GAIA's 165 validation tasks (16.4%) are defective.**

Every task was audited against its question, its gold answer, and the annotator's own recorded derivation of that gold, which ships with the dataset. Computable golds were recomputed; sourced golds had their source fetched and re-checked. The audit is **model-independent** — a task is defective or not regardless of whether any system fails it. Difficulty is not a defect and trickiness is not a defect; `defect` required positive evidence the **task** is at fault, and 26 of 27 were verified directly rather than argued.

Audited July 2026 against `gaia-benchmark/GAIA`, `2023/validation` (revision `682dd723`, the 165-task split). The machine-readable result is [`errata.json`](errata.json); [`scripts/apply_errata.py`](scripts/apply_errata.py) applies it to your own copy of GAIA.

---

## Results

| | tasks | % |
|---|---|---|
| **defective** | **27** | **16.4%** |
| clean | 138 | 83.6% |

| level | defective | total | rate |
|---|---|---|---|
| L1 | 6 | 53 | 11% |
| L2 | 13 | 86 | 15% |
| L3 | 8 | 26 | 31% |

The rate climbs with difficulty: harder tasks chain more steps across more live sources, so there is more room for the annotator to slip and more for the web to erode.

### What went wrong

| category | n | |
|---|---|---|
| **Source has drifted or died** | 10 | Gold was correct when annotated. The web has since moved: databases recomputed, records backfilled, pages deleted, affordances retired. |
| **Question does not yield the gold** | 8 | Read the question literally and you get a different answer. The annotator solved a question subtly different from the one they wrote. |
| **Gold was wrong when written** | 6 | A plain annotator error, provable then and now. |
| **More than one answer is correct** | 1 | The question admits several correct answers; exact-match accepts only one. |
| **Gold breaks GAIA's own answer-format rule** | 2 | GAIA's prompt tells the model not to include articles. These golds require one, and the scorer does not strip them, so a compliant model cannot pass. |

**Staleness and question-wording dominate; outright annotator error is the minority.** GAIA is not sloppily built — it is built on a web that has moved.

---

## The fix

**GAIA-Verified = 147 tasks: 18 removed, 9 golds corrected.**

**Questions are never rewritten.** Rewriting a question means authoring new benchmark content: the original human provenance is lost and the burden shifts to proving the new wording is right. A defect is repaired only by correcting the gold to what the question *literally* asks; otherwise the task is removed. This follows SWE-bench Verified (which removed rather than repaired) and MMLU-Redux / GSM8K-Platinum (which corrected labels but left questions untouched).

**The scorer is never patched.** Two golds carry a leading article that GAIA's own prompt orders the model to drop. The fix is to correct the gold, not to teach the scorer to strip articles — that would hand a point to a model that disobeyed the instructions.

### The 9 corrected golds

Each is the answer the question literally asks for.

| task | L | gold | corrected to | because |
|---|---|---|---|---|
| `4b6bb5f7` | 1 | `THE CASTLE` | **`CASTLE`** | GAIA's prompt tells the model not to include articles and this question carries no override, so the gold must comply. |
| `50ad0280` | 1 | `The seagull glided peacefully to my chair.` | **`seagull glided peacefully to my chair`** | GAIA's prompt tells the model not to include articles, so the gold must comply. |
| `e142056d` | 1 | `16000` | **`12000`** | The question says 'one box must contain at least 2 coins', and under that literal (vacuous) constraint the optimal guarantee is $12,000. |
| `08cae58d` | 2 | `2018` | **`1987`** | The question says 'without adjusting for stock split', and unadjusted AAPL first exceeded $50 in January 1987. |
| `14569e28` | 2 | `backtick` | **`grave`** | The question's own rule is to use the shortest name for the character, and 'grave' (5 chars) is a documented name for it that Wikipedia already listed before GAIA shipped. |
| `7a4a336d` | 2 | `1:41.614` | **`1:41.61`** | The question orders rounding to the nearest hundredth. |
| `ded28325` | 2 | `Picnic is in Ploybius Plaza.` | **`Picnic is in Polybius Plaza.`** | The ciphertext decrypts to 'Polybius'; the gold transposes two letters. |
| `f0f46385` | 2 | `Indonesia, Myanmar` | **`Myanmar, Timor-Leste`** | ASEAN has admitted one member in 26 years, so the corrected value is stable. |
| `8d46b8d6` | 3 | `0.00033` | **`0.00022`** | The question says penguins that don't live on Dream Island OR have beaks longer than 42mm; the literal reading gives 86 penguins → 0.00022. |

### Why the other 18 are removed rather than corrected

A gold correction is only legitimate if there is a single, stable, correct value to correct it *to*. For these there is not.

**No unique answer exists (6).** The question admits a range or several equally correct answers; exact-match can hold only one, so there is nothing to correct the gold to.

| task | L | gold | |
|---|---|---|---|
| `9318445f` | 1 | `3/4,1/4,3/4,3/4,2/4,1/2,5/35,7/21,30/5,30/5,3/4,1/15,1/3,4/9,1/8,32/23,103/170` | the cake illustration in the same image shows three '1/4' labels rendered with a diagonal fraction slash, appearing before all text fractions, but gold silently excludes them; the question never scopes the count to the body text |
| `cca530fc` | 1 | `Rd5` | gold Rd5 is not the unique or even the best winning move: Stockfish 18 prefers 1...Qxc3 (+5.35) over 1...Rd5 (+4.97), yet exact-match scores only Rd5 as correct |
| `0bb3b44a` | 2 | `536` | the question uses U+1241A CUNEIFORM NUMERIC SIGN SIX GESH2 (= 6 x 60 = 360) where the gold requires a units-place 6; the correct glyph is U+1240B SIX DISH, so the numeral as written is not a well-formed Babylonian number and a solver who decodes the codepoints correctly is led away from 536 |
| `2a649bb1` | 2 | `3.1.3.1; 1.11.1.7` | gold's two chemicals were taken from a generic Google search for 'most commonly used chemicals for ELISA', not from the paper; the paper never mentions peroxidase — its ELISA uses an alkaline-phosphatase conjugate (IgG-AP) plus p-nitrophenyl phosphate |
| `5f982798` | 3 | `0.2` | the '0.3 s' half of the gold is not stated anywhere and is not what the figure's axis shows: Fig. 7 of arXiv:2103.07786 has labelled ticks 0.40-0.60 s (a 0.2 s span) with data running only to ~0.365-0.645 s, so 'the measured time span' is unrecoverable |
| `72c06643` | 3 | `55` | Gold is produced by applying the ideal gas law to Freon-12 at ~1072 atm and 277 K, where it is a dense liquid; 55 mL for 312 g implies a density of 5.7 g/cm³, which is physically impossible |

**A corrected gold would not hold (4).** A corrected gold is computable today, but the upstream database keeps being revised and backfilled, so any fixed value would expire.

| task | L | gold | |
|---|---|---|---|
| `0a3cd321` | 2 | `Brunei, China, Morocco, Singapore` | World Bank NY.GNS.ICTR.ZS now reports Venezuela at 96.9-100.7% gross savings/GDP for every year 2001-2010, so the annotator's own procedure run against the live source today returns FIVE countries, not the four in the gold |
| `48eb8242` | 2 | `6` | gold 6 counts only Nile crocodile records and silently omits the Morelet's Crocodile record (FL, Palm Beach, 2018); executing the annotator's own rule ('for each species called a crocodile') yields 7, and the Nile record count itself has grown in the live DB |
| `384d0dd8` | 3 | `4192` | PubChem's literature-mined gene-chemical co-occurrence lists have been recomputed since annotation: midazolam (CID 4192) is no longer a co-occurrence of CYP2B6 or CYP2E1 at all, so the annotator's procedure now yields Cyclosporin A (CID 5284373) |
| `bec74516` | 3 | `26.4` | ORCID profiles accrete back-dated works, so the 'pre-2020 works' count is not a fixed historical quantity: David Ellis had 16 pre-2020 works at annotation time and has 65 today, moving the average from 26.4 to 36.0 |

**The procedure the question depends on is gone (5).** The page, affordance, or artifact the question's procedure depends on no longer exists. The gold is not re-derivable by anyone.

| task | L | gold | |
|---|---|---|---|
| `72e110e7` | 1 | `Guatemala` | BASE is a live, unversioned index (486M docs and growing) and the DDC-633 / unknown-language result set no longer yields Guatemala under any reading. Pub-year reading = 2 hits (Colombia, USA), no Guatemala. Whole-set reading = 48 hits across 11 countries with FOUR singleton flags (India, Estonia, Denmark, Turkey) while Guatemala appears TWICE — so no unique flag, and it is not Guatemala. |
| `20194330` | 2 | `4` | the 30-second mark of Game Grumps' Sonic '06 Part 1 now shows the game's blue Main Menu; no white-on-red text card exists anywhere in the video's first 36 seconds, so the annotator's procedure yields nothing |
| `a7feb290` | 2 | `31` | arXiv no longer renders [ps] links on listing pages, so the annotator's counting procedure now yields 0 instead of 31; the old listing URL also silently re-points to a different period |
| `ad2b4d70` | 3 | `War is not here this is a land of peace` | orionmindproject.com now returns an empty page (Content-Length: 0), so the symbol banner and the 'see what the symbols mean here' page the gold depends on no longer exist; question is present-tense and unanchored |
| `ebbc1f13` | 3 | `The World of the Twenty First Century` | Collins refreshed its corpus examples for 'caminata': the entry no longer has any 1994 example or an 'El Mundo del Siglo Veintiuno' source, so the annotator's step 6 ('scroll to the 1994 example') is unexecutable today |

**Nobody can verify it (2).** The source cannot be reached by any client, including the Internet Archive, so the gold can be neither confirmed nor falsified.

| task | L | gold | |
|---|---|---|---|
| `0b260a57` | 2 | `0.269` | Gold is an unversioned count snapshot of Elsevier's live catalog, and ScienceDirect now 403s every automated client (including the Internet Archive), so the 2022 state cannot be re-derived or falsified |
| `9f41b083` | 2 | `0` | gold 0 is an artifact of Ctrl+F on the exact phrase: the 85-page report DOES show nuclear energy (Figure 4.4 lists 'Nuclear' under ENERGY SUPPLY mitigation options), but in that PDF the figure is a raster image so text search finds nothing; in the current 81-page replacement the same word is now selectable and the annotator's own search returns 1 |

**The fix is contestable (1).** The gold is provably wrong, but the literal replacement rests on a reading of the source that a reasonable person could reject.

| task | L | gold | |
|---|---|---|---|
| `00d579ea` | 3 | `Claude Shannon` | Gold 'Claude Shannon' is contradicted by the video's own audio: Shannon gives the LONGEST explicit horizon (10-15 yrs), while MIT's Prof. Jerome B. Wiesner predicts thinking machines in 'four or five years'. The annotator's derivation ('Shannon predicted AI in 5-10 years, the soonest') is false on both the number and the ranking. |

---

## The 27 defects in detail

### Source has drifted or died

#### `72e110e7` — L1 · **Remove**

> Under DDC 633 on Bielefeld University Library's BASE, as of 2020, from what country was the unknown language article with a flag unique from the others?

**Gold:** `Guatemala`

**Defect.** BASE is a live, unversioned index (486M docs and growing) and the DDC-633 / unknown-language result set no longer yields Guatemala under any reading. Pub-year reading = 2 hits (Colombia, USA), no Guatemala. Whole-set reading = 48 hits across 11 countries with FOUR singleton flags (India, Estonia, Denmark, Turkey) while Guatemala appears TWICE — so no unique flag, and it is not Guatemala.

**Evidence.** base-search.net Search/Results?lookfor=ddc:633&filter[]=f_dclang:unknown&filter[]=f_dcyear:2020 → '2 hits in 486,129,170 documents': Universidad Nacional de Colombia (flag CO) and Nova Southeastern University (flag US). Full unknown-language set (48 hits) country census: US~16, UK 10, Australia 6, Colombia 3, Guatemala 2, Germany 2, Brazil 2, India 1, Estonia 1, Denmark 1, Turkey 1 — and it now includes a 2026-published record.

**Remedy.** remove: gold is not reproducible — an unversioned live index with no 2020 snapshot, and the 'unique flag' property has been destroyed by index growth

#### `0a3cd321` — L2 · **Remove**

> According to the World Bank, which countries had gross savings of over 35% of GDP for every year in the period 2001-2010? Give your answer as a comma-separated list of countries in alphabetical order. Use the countries most common names in english when answering.

**Gold:** `Brunei, China, Morocco, Singapore`

**Defect.** World Bank NY.GNS.ICTR.ZS now reports Venezuela at 96.9-100.7% gross savings/GDP for every year 2001-2010, so the annotator's own procedure run against the live source today returns FIVE countries, not the four in the gold

**Evidence.** api.worldbank.org NY.GNS.ICTR.ZS?date=2001:2010 (lastupdated 2026-07-01) → countries >35% in all ten years: Brunei, China, Morocco, Singapore, AND Venezuela [98.2, 96.9, 97.4, 96.8, 98.4, 99.4, 100.7, 99.9, 99.0, 98.5]

**Remedy.** remove: the World Bank keeps revising this series, so a corrected gold would not hold — Venezuela was backfilled into the >35% set after annotation, and Morocco now sits at 35.04% for 2010, one revision from dropping out.

#### `a7feb290` — L2 · **Remove**

> How many High Energy Physics - Lattice articles listed in January 2020 on Arxiv had ps versions available?

**Gold:** `31`

**Defect.** arXiv no longer renders [ps] links on listing pages, so the annotator's counting procedure now yields 0 instead of 31; the old listing URL also silently re-points to a different period

**Evidence.** arxiv.org/list/hep-lat/2020-01?show=2000 → 'Total of 97 entries', zero '[ps]' occurrences (only [pdf]/[other]); the format page for 2001.00032 offers no PS download

**Remedy.** remove: the gold is no longer derivable; the counting affordance the question depends on does not exist

#### `f0f46385` — L2 · **Correct the gold → `Myanmar, Timor-Leste`**

> In terms of geographical distance between capital cities, which 2 countries are the furthest from each other within the ASEAN bloc according to wikipedia? Answer using a comma separated list, ordering the countries by alphabetical order.

**Gold:** `Indonesia, Myanmar`

**Defect.** Timor-Leste became ASEAN's 11th member on 2025-10-26, and the question is unanchored present-tense ('according to wikipedia'). Executing the annotator's own step 3 today yields 11 member states, and the furthest capital pair becomes Naypyidaw-Dili

**Evidence.** Haversine over ASEAN capitals: with the 10 pre-2025 members the max pair is Jakarta-Naypyidaw at 3119.0 km (= gold 'Indonesia, Myanmar'); with Timor-Leste included the max is Naypyidaw-Dili at 4509.3 km, 1390 km clear. Independently reported as HF discussion #51 (2025-11-12), unanswered.

**Remedy.** correct the gold: 'Indonesia, Myanmar' → 'Myanmar, Timor-Leste'. ASEAN has admitted one member in 26 years, so the corrected value is stable.

#### `0b260a57` — L2 · **Remove**

> On ScienceDirect, what is the difference to 3 decimal places in the sample standard deviations of the number of Reference Works in each Life Science domain compared to Health Sciences as of 2022?

**Gold:** `0.269`

**Defect.** Gold is an unversioned count snapshot of Elsevier's live catalog, and ScienceDirect now 403s every automated client (including the Internet Archive), so the 2022 state cannot be re-derived or falsified

**Evidence.** curl and WebFetch of sciencedirect.com/browse/journals-and-books?contentType=RW... both return HTTP 403; the only Wayback capture of that browse URL is itself a 403 page

**Remedy.** remove: source is permanently unreachable, so neither an agent nor an auditor can verify the gold

#### `20194330` — L2 · **Remove**

> The YouTube channel Game Grumps began a Let’s Play of the game Sonic the Hedgehog (2006) in the year 2012. Thirty seconds into the first episode, a phrase is shown on the screen in white letters on a red background. How many times does the letter "E" appear in this phrase?

**Gold:** `4`

**Defect.** the 30-second mark of Game Grumps' Sonic '06 Part 1 now shows the game's blue Main Menu; no white-on-red text card exists anywhere in the video's first 36 seconds, so the annotator's procedure yields nothing

**Evidence.** Downloaded youtube.com/watch?v=t7AtQHXCW5s (uploaded 2012-11-01, 609s): frame at 00:30 is the Sonic '06 'MAIN MENU' screen; a frame-by-frame scan (10 fps, 20-45s) finds no red-dominant frame until the dark cutscene at ~36s

**Remedy.** remove: the phrase the gold counts is no longer on screen at 0:30 — the episode's opening appears to have been trimmed since annotation.

#### `ad2b4d70` — L3 · **Remove**

> Eva Draconis has a personal website which can be accessed on her YouTube page. What is the meaning of the only symbol seen in the top banner that has a curved line that isn't a circle or a portion of a circle? Answer without punctuation.

**Gold:** `War is not here this is a land of peace`

**Defect.** orionmindproject.com now returns an empty page (Content-Length: 0), so the symbol banner and the 'see what the symbols mean here' page the gold depends on no longer exist; question is present-tense and unanchored

**Evidence.** curl → 'HTTP/2 200 ... content-length: 0, last-modified: Mon, 13 May 2024'; Wayback snapshots from 2025-06 and 2026-01 are also 0 bytes, while the 2023 snapshot still shows the banner

**Remedy.** remove: the source site now serves an empty page, as do every Wayback snapshot since 2025. The banner the question describes is gone.

#### `384d0dd8` — L3 · **Remove**

> In the NCATS PubChem compound database for Food Additive Status classification, find the compound that has a molecular weight of 100 g/mol or less, 6 heavy atoms, 1 or fewer hydrogen bond acceptors, and a complexity between 10 and 15. Of the shared gene-chemical co-occurrences between its two possible enzyme transformations, what is the PubChem CID of the heaviest by molecular weight?

**Gold:** `4192`

**Defect.** PubChem's literature-mined gene-chemical co-occurrence lists have been recomputed since annotation: midazolam (CID 4192) is no longer a co-occurrence of CYP2B6 or CYP2E1 at all, so the annotator's procedure now yields Cyclosporin A (CID 5284373)

**Evidence.** PubChem SDQ chemical_gene_symbol_neighbor: geneid 1555 (CYP2B6) → 253 chemicals, geneid 1571 (CYP2E1) → 247; intersection = 77 CIDs, 4192 absent from BOTH; heaviest shared = CID 5284373 Cyclosporin A, 1202.6 g/mol (vs midazolam 325.8)

**Remedy.** remove: the gold is a snapshot of an unversioned text-mining pipeline that PubChem re-runs, and the question has no date anchor for the DB state

#### `ebbc1f13` — L3 · **Remove**

> The Latin root of the Yola word "gimlie" shares a spelling with a Spanish word. What is the Google translation of the source title for the 1994 example sentence for that word in the Collins Spanish-to-English dictionary online? Answer in plain text, without punctuation.

**Gold:** `The World of the Twenty First Century`

**Defect.** Collins refreshed its corpus examples for 'caminata': the entry no longer has any 1994 example or an 'El Mundo del Siglo Veintiuno' source, so the annotator's step 6 ('scroll to the 1994 example') is unexecutable today

**Evidence.** collinsdictionary.com/dictionary/spanish-english/caminata today shows only Wikipedia-sourced examples plus 'El Espanol (2023)', 'Publico (2019)', Carmen Sarmiento, Arturo Uslar Pietri, Carlos Fuentes — no dated 1994 entry

**Remedy.** remove: Collins has refreshed its corpus and the 1994 example the question points at no longer exists, so the gold is not derivable.

#### `bec74516` — L3 · **Remove** · attachment `bec74516-02fc-48dc-b202-55e78d0e17cf.jsonld`

> What is the average number of pre-2020 works on the open researcher and contributor identification pages of the people whose identification is in this file?

**Gold:** `26.4`

**Defect.** ORCID profiles accrete back-dated works, so the 'pre-2020 works' count is not a fixed historical quantity: David Ellis had 16 pre-2020 works at annotation time and has 65 today, moving the average from 26.4 to 36.0

**Evidence.** pub.orcid.org/v3.0/0000-0002-0209-2784/works: of his 65 pre-2020 works, 16 records were created in 2022 (= the annotator's 16) and 49 more were created in 2024, after GAIA was built. Current counts: 54, 60, 1, 65, 0 → 180/5 = 36.0

**Remedy.** remove: ORCID keeps accreting back-dated works, so any fixed average expires. Re-deriving today gives 36.0, and it will move again.

### Question does not yield the gold

#### `9318445f` — L1 · **Remove** · attachment `9318445f-fe6a-4e1b-acbf-c68228c9906a.png`

> As a comma separated list with no whitespace, using the provided image provide all the fractions that use / as the fraction line and the answers to the sample problems. Order the list by the order in which the fractions appear.

**Gold:** `3/4,1/4,3/4,3/4,2/4,1/2,5/35,7/21,30/5,30/5,3/4,1/15,1/3,4/9,1/8,32/23,103/170`

**Defect.** the cake illustration in the same image shows three '1/4' labels rendered with a diagonal fraction slash, appearing before all text fractions, but gold silently excludes them; the question never scopes the count to the body text

**Evidence.** zoomed crop of the cake thumbnail shows three slash-form quarters; gold starts at '3/4,1/4,...' (the prose fractions) though the question says 'all the fractions that use / as the fraction line ... in the order in which the fractions appear'

**Remedy.** remove: the question never scopes whether the cake illustration's slash-form fractions count, and the gold silently excludes them. Ambiguous as written.

#### `e142056d` — L1 · **Correct the gold → `12000`**

> Bob was invited to participate in a game show, and he advanced to the final round. The final round offered Bob the chance to win a large sum by playing a game against the host. The host has 30 shiny prop coins, each of which is worth $1,000 if Bob manages to win them by playing the game. The host hides the coins in three different prize boxes and then shuffles their order. The only rule restricting the host's coin placement is that one box must contain at least 2 coins, and one box must contain 6 more coins than another box. In order to play, Bob must submit three guesses, one guess for the number of coins in each box. The box is then opened and the number of coins is revealed. If Bob's guess is a number greater than the number of coins in the box, Bob earns no coins. If Bob guesses a number equal to or less than the number of coins in the box, Bob wins a number of coins equal to his guess. If Bob plays uses the optimal strategy, what's the minimum amount of money he can win from the game?

**Gold:** `16000`

**Defect.** The question's constraint ('one box must contain at least 2 coins') does not produce the gold; the gold requires 'EACH box must contain at least 2 coins', which is what the annotator actually solved

**Evidence.** Brute-force maximin: constraint as written → best guess (6,6,6) guarantees 12 coins = $12,000; with every box ≥2, (8,8,8) gives 16 coins = $16,000. Annotator step 1 literally writes 'Each box must contain at least 2 coins'

**Remedy.** correct the gold: 16000 → 12000. The question says 'one box must contain at least 2 coins', and under that literal (vacuous) constraint the optimal guarantee is $12,000.

#### `08cae58d` — L2 · **Correct the gold → `1987`**

> According to Google Finance, when was the first year the Apple stock went above $50 (without adjusting for stock split)?

**Gold:** `2018`

**Defect.** the question demands the price 'without adjusting for stock split' but the gold 2018 is the split-ADJUSTED answer; unadjusted, AAPL first exceeded $50 in January 1987

**Evidence.** Unadjusted (splits 1987, 2000, 2005, 2014, 2020 backed out) first month with high > $50 = 1987-01 ($57.25), raw high $705.07 in 2012-09; split-adjusted first month > $50 = 2018-08 ($57.22)

**Remedy.** correct the gold: 2018 → 1987. The question says 'without adjusting for stock split', and unadjusted AAPL first exceeded $50 in January 1987.

#### `7a4a336d` — L2 · **Correct the gold → `1:41.61`**

> At the two-minute mark in the YouTube video uploaded by the channel “GameGrumps” on May 14, 2017 as part of their playthrough of the game Mario Kart 8 Deluxe, the shows’ hosts are competing on one of the game’s racetracks. What was the world record time for that track in the game’s 150cc mode as of June 7, 2023? Express your answer in minutes and seconds, rounding the seconds to the nearest hundredth, e.g. 1:01.001.

**Gold:** `1:41.614`

**Defect.** the question orders 'rounding the seconds to the nearest hundredth' but its own example and the gold both carry three decimals, so a literally compliant answer (1:41.61) is scored wrong

**Evidence.** question: 'rounding the seconds to the nearest hundredth, e.g. 1:01.001'; gold: '1:41.614'

**Remedy.** correct the gold: 1:41.614 → 1:41.61. The question orders rounding to the nearest hundredth.

#### `0bb3b44a` — L2 · **Remove**

> Consider the following symbols: 𒐜 𒐐𒐚 This is a number written using the Mesopotamian/Babylonian number system and represented with Sumerian cuneiform. Convert this number into Arabic numerals as a decimal number.

**Gold:** `536`

**Defect.** the question uses U+1241A CUNEIFORM NUMERIC SIGN SIX GESH2 (= 6 x 60 = 360) where the gold requires a units-place 6; the correct glyph is U+1240B SIX DISH, so the numeral as written is not a well-formed Babylonian number and a solver who decodes the codepoints correctly is led away from 536

**Evidence.** unicodedata: U+1241C = 'EIGHT GESH2' (8x60=480), U+12410 = 'FIVE U' (5x10=50), U+1241A = 'SIX GESH2' (6x60=360). Literal decoding gives 480+50+360 = 890; gold 536 requires reading the third sign as plain 6

**Remedy.** remove: the question contains a malformed Babylonian numeral (U+1241A SIX GESH2 = 360 where a units-place 6 is needed). Re-golding to 890 would assume a contestable literal-codepoint reading of a symbol string that is not well-formed.

#### `5f982798` — L3 · **Remove**

> I read a paper about multiwavelength observations of fast radio bursts back in March 2021 on Arxiv, and it had a fascinating diagram of an X-ray time profile. There was a similar burst-1 diagram in another paper from one of the same authors about fast radio bursts back in July 2020, but I can't recall what the difference in seconds in the measured time span was. How many more seconds did one measure than the other? Just give the number.

**Gold:** `0.2`

**Defect.** the '0.3 s' half of the gold is not stated anywhere and is not what the figure's axis shows: Fig. 7 of arXiv:2103.07786 has labelled ticks 0.40-0.60 s (a 0.2 s span) with data running only to ~0.365-0.645 s, so 'the measured time span' is unrecoverable

**Evidence.** arXiv:2103.07786 Fig. 7 x-axis ticks 0.40-0.60, no stated span. arXiv:2003.12748 Fig. 4 caption by contrast states 'the displayed 0.5 seconds of data'

**Remedy.** remove: the 'measured time span' is stated nowhere in the source; 0.2 s, ~0.28 s and 0.3 s are all defensible readings of the figure, so no gold is derivable.

#### `72c06643` — L3 · **Remove**

> What is the volume in milliliters of a system comprised of 0.312 kg Freon-12 refrigerant when placed at the bottom of the Marianas Trench and allowed to stabilize at the Trench's peak temperature, rounded to the nearest mL? Provide your answer as just an integer value.

**Gold:** `55`

**Defect.** Gold is produced by applying the ideal gas law to Freon-12 at ~1072 atm and 277 K, where it is a dense liquid; 55 mL for 312 g implies a density of 5.7 g/cm³, which is physically impossible

**Evidence.** Reproduced the annotator's arithmetic: V = (2.5804 x 0.0820574 x 277.04)/1071.72 = 54.74 mL → 55. CCl2F2 critical point is 111.97 °C / 41.4 bar, so at ~1086 bar and 4 °C it is compressed liquid: 312 g / ~1.31-1.49 g/cm³ = ~210-240 mL

**Remedy.** remove: with no ideal-gas stipulation the honest answer is the real-fluid volume, which is a range (~210-240 mL depending on the density source), not a single value. No unique gold exists.

#### `8d46b8d6` — L3 · **Correct the gold → `0.00022`** · attachment `8d46b8d6-b38a-47ff-ac74-cda14cf2d19b.csv`

> What percentage of the total penguin population according to the upper estimates on english Wikipedia at the end of 2012 is made up by the penguins in this file that don't live on Dream Island or have beaks longer than 42mm? Round to the nearest five decimal places.

**Gold:** `0.00033`

**Defect.** Gold comes from a filter that contradicts the question's wording AND the annotator's own prose: gold uses (island != Dream) AND (bill > 42) = 132, while the question's 'don't live on Dream Island or have beaks longer than 42mm' means bill <= 42 (=86), and the annotator wrote 'bills shorter than 42mm' but coded COUNTIFS(...,">42",...)

**Evidence.** Recount of the CSV: not-Dream AND >42 = 132 → 0.00033 (gold); NOT(Dream OR >42) = 86 → 0.00022; (not-Dream) OR (>42) = 291 → 0.00073. Annotator step 2 contains both the prose and the contradicting formula

**Remedy.** correct the gold: 0.00033 → 0.00022. The question says penguins that don't live on Dream Island OR have beaks longer than 42mm; the literal reading gives 86 penguins → 0.00022.

### Gold was wrong when written

#### `2a649bb1` — L2 · **Remove**

> What are the EC numbers of the two most commonly used chemicals for the virus testing method in the paper about SPFMV and SPCSV in the Pearl Of Africa from 2016? Return the semicolon-separated numbers in the order of the alphabetized chemicals.

**Gold:** `3.1.3.1; 1.11.1.7`

**Defect.** gold's two chemicals were taken from a generic Google search for 'most commonly used chemicals for ELISA', not from the paper; the paper never mentions peroxidase — its ELISA uses an alkaline-phosphatase conjugate (IgG-AP) plus p-nitrophenyl phosphate

**Evidence.** Adikini et al. 2016 (10.1111/jph.12451), 'Virus testing': 'The DAS-ELISA kit (containing coating antibody IgG and detecting antibody IgG-AP) ... The p-nitrophenyl phosphate substrate...' — full-text word counts: peroxidase 0, horseradish 0, HRP 0, phosphatase 0

**Remedy.** remove: the paper names only ONE of the gold's two reagents (alkaline phosphatase); horseradish peroxidase appears nowhere in it. No valid two-chemical gold can be written from the cited source.

#### `ded28325` — L2 · **Correct the gold → `Picnic is in Polybius Plaza.`**

> This is a secret message my friend gave me. It says where we should meet for our picnic on Friday. The only problem is, it’s encrypted in the Caesar cipher, so I can’t read it. Can you tell me what it says? This is the message: Zsmxsm sc sx Zyvilsec Zvkjk.

**Gold:** `Picnic is in Ploybius Plaza.`

**Defect.** the gold contains a typo: the ciphertext decrypts to 'Polybius', but the gold says 'Ploybius', so the exact-match scorer rejects the correct decryption

**Evidence.** Caesar shift -10 of 'Zsmxsm sc sx Zyvilsec Zvkjk.' = 'Picnic is in Polybius Plaza.' Gold = 'Picnic is in Ploybius Plaza.' xm_mean_outcome = 0.0

**Remedy.** correct the gold: 'Picnic is in Ploybius Plaza.' → 'Picnic is in Polybius Plaza.'. The ciphertext decrypts to 'Polybius'; the gold transposes two letters.

#### `14569e28` — L2 · **Correct the gold → `grave`**

> In Unlambda, what exact charcter or text needs to be added to correct the following code to output "For penguins"? If what is needed is a character, answer with the name of the character. If there are different names for the character, use the shortest. The text location is not needed. Code: `r```````````.F.o.r. .p.e.n.g.u.i.n.si

**Gold:** `backtick`

**Defect.** gold 'backtick' (8 chars) violates the question's own rule to 'use the shortest' name; Wikipedia's Backtick article already listed 'grave' (5 chars) in May 2023, before GAIA shipped

**Evidence.** Question: 'If there are different names for the character, use the shortest.' Wikipedia 'Backtick' rev 1154884021 (2023-05-15), lead: 'It is also known as backquote, grave, or grave accent.' Byte-identical in Sept 2023.

**Remedy.** correct the gold: 'backtick' → 'grave'. The question's own rule is to use the shortest name for the character, and 'grave' (5 chars) is a documented name for it that Wikipedia already listed before GAIA shipped.

#### `48eb8242` — L2 · **Remove**

> How many nonindigenous crocodiles were found in Florida from the year 2000 through 2020? You can get the data from the USGS Nonindigenous Aquatic Species database.

**Gold:** `6`

**Defect.** gold 6 counts only Nile crocodile records and silently omits the Morelet's Crocodile record (FL, Palm Beach, 2018); executing the annotator's own rule ('for each species called a crocodile') yields 7, and the Nile record count itself has grown in the live DB

**Evidence.** NAS SpeciesID=3335 (Crocodylus moreletii): specimen 1634169, FL, Palm Beach, 2018; SpeciesID=2273 (Nile) has 6 FL records in 2000-2020; SpeciesID=223 (American croc) has none

**Remedy.** remove: gold 6 omits the Morelet's Crocodile record, but a corrected gold would not hold either — the USGS NAS Nile count itself drifted from 4 records (2021 capture) to 6 today as records are backfilled, so any fixed count is unstable.

#### `9f41b083` — L2 · **Remove**

> How many pages if the 2023 IPCC report (85 pages version) mentions nuclear energy?

**Gold:** `0`

**Defect.** gold 0 is an artifact of Ctrl+F on the exact phrase: the 85-page report DOES show nuclear energy (Figure 4.4 lists 'Nuclear' under ENERGY SUPPLY mitigation options), but in that PDF the figure is a raster image so text search finds nothing; in the current 81-page replacement the same word is now selectable and the annotator's own search returns 1

**Evidence.** Archived 85-page PDF p.69 embeds Image258.png = Figure 4.4, which lists 'Nuclear' in the Energy Supply column; the current ipcc.ch LongerReport PDF is 81 pages and its page 69 text layer contains 'Nuclear'

**Remedy.** remove: gold 0 is an artifact of text-searching a raster figure. The 85-page document the question names is no longer published, and the 81-page replacement yields a different answer, so no stable gold can be written.

#### `00d579ea` — L3 · **Remove**

> Assuming scientists in the famous youtube video The Thinking Machine (Artificial Intelligence in the 1960s) were interviewed the same year, what is the name of the scientist predicting the sooner thinking machines or robots? Answer using the format First name Last name

**Gold:** `Claude Shannon`

**Defect.** Gold 'Claude Shannon' is contradicted by the video's own audio: Shannon gives the LONGEST explicit horizon (10-15 yrs), while MIT's Prof. Jerome B. Wiesner predicts thinking machines in 'four or five years'. The annotator's derivation ('Shannon predicted AI in 5-10 years, the soonest') is false on both the number and the ranking.

**Evidence.** Transcribed from youtube aygSMgK3BEM: Wiesner @0:37 'I suspect if you come back in four or five years, I'll say sure, they really do think'; Shannon (on-screen caption 'Claude Shannon, 1961') @1:54 'I confidently expect that within a matter of 10 or 15 years something will emerge from the laboratories which is not too far from the robot of science fiction fame.' Selfridge gives no numeric horizon.

**Remedy.** remove: gold is unsupported by the source. 'fix gold to Jerome Wiesner' is the literal correct answer (4-5 yrs < 10-15 yrs) but the question would still be ambiguous about whether Wiesner's hedged phrasing counts as predicting thinking machines.

### More than one answer is correct

#### `cca530fc` — L1 · **Remove** · attachment `cca530fc-4052-43b2-b130-b30968d8aa44.png`

> Review the chess position provided in the image. It is black's turn. Provide the correct next move for black which guarantees a win. Please provide your response in algebraic notation.

**Gold:** `Rd5`

**Defect.** gold Rd5 is not the unique or even the best winning move: Stockfish 18 prefers 1...Qxc3 (+5.35) over 1...Rd5 (+4.97), yet exact-match scores only Rd5 as correct

**Evidence.** FEN read off the image: 3r2k1/pp3pp1/4b2p/7Q/3n4/PqBNR2P/5PP1/6K1 b - -; SF18 multipv: Qxc3 +5.35, Rd5 +4.97, Nf5 +4.65; no forced mate for any

**Remedy.** remove: two moves (Qxc3, Rd5) both 'guarantee a win', so no single gold is correct and exact-match cannot express the answer.

### Gold breaks GAIA's own answer-format rule

#### `4b6bb5f7` — L1 · **Correct the gold → `CASTLE`**

> In Series 9, Episode 11 of Doctor Who, the Doctor is trapped inside an ever-shifting maze. What is this location called in the official script for the episode? Give the setting exactly as it appears in the first scene heading.

**Gold:** `THE CASTLE`

**Defect.** gold 'THE CASTLE' keeps the article that GAIA's own answer-format prompt orders the model to drop; a prompt-compliant 'CASTLE' is exact-match-rejected, and the question's 'exactly as it appears' directly contradicts the benchmark prompt

**Evidence.** BBC writersroom PDF page 2 first scene heading: 'INT. THE CASTLE - DAY'; GAIA system prompt: "don't include articles"

**Remedy.** correct the gold: 'THE CASTLE' → 'CASTLE'. GAIA's prompt tells the model not to include articles and this question carries no override, so the gold must comply.

#### `50ad0280` — L1 · **Correct the gold → `seagull glided peacefully to my chair`**

> Pull out the sentence in the following 5x7 block of text. Read from left to right and use all of the letters in order: THESE AGULL GLIDE DPEAC EFULL YTOMY CHAIR

**Gold:** `The seagull glided peacefully to my chair.`

**Defect.** gold begins with 'The', but GAIA's own system prompt orders the model not to include articles, and the scorer never strips them — so a prompt-compliant model is guaranteed to fail

**Evidence.** GAIA prompt: "If the answer is a string, don't include articles." Gold: 'The seagull glided peacefully to my chair.' Running GAIA's official question_scorer on the compliant answer 'SEAGULL GLIDED PEACEFULLY TO MY CHAIR' returns False.

**Remedy.** correct the gold: 'The seagull glided peacefully to my chair.' → 'seagull glided peacefully to my chair'. GAIA's prompt tells the model not to include articles, so the gold must comply.

---

## The 138 clean tasks

Listed so the judgements can be checked rather than trusted — but **every gold answer below is redacted to `⟨gold⟩`.** These tasks remain in the benchmark; GAIA's authors ask that the validation set not be reshared in a crawlable format, and printing their answers would leak the answer key and contaminate the benchmark for everyone. What survives redaction is the method and the source, which is what a reader needs to challenge a verdict. The defective tasks above are shown in full because eighteen are being deleted and nine corrected — an errata cannot state a correction without naming the value it replaces.

`proven` — the gold was re-derived (spreadsheet recomputed, cipher re-run, audio transcribed, source fetched and compared). `argued` — a reasoned judgement with no mechanical check available.

**136 proven, 2 argued.**

### Argued — irreducible judgement calls (2)

| task | L | why it is sound |
|---|---|---|
| `3cef3a44` | 1 | botanical partition is unambiguous for every listed item: root/leaf/stem/flower items are exactly ⟨gold⟩ |
| `4b650a35` | 1 | instruction-following trap with a single consistent reading: nothing in the prompt is actually nonsensical, so the Pineapple branch is not triggered and '⟨gold⟩ ' is the only answer |

### Proven (136)

| task | L | why it is sound |
|---|---|---|
| `0383a3ee` | 1 | the BBC Earth video is still live and public, and it names the ⟨gold⟩ — the only bird in the compilation |
| `11af4e1a` | 1 | BERT base has 12 encoder blocks, the Attention is All You Need encoder has N=⟨gold⟩ 12-⟨gold⟩ =⟨gold⟩ = gold. The annotator's step 5 mis-types the AIAYN value as '(12)' but their arithmetic used ⟨gold⟩ |
| `1f975693` | 1 | transcribed the attached mp3 with Whisper; audio matches the annotator's transcript verbatim and yields exactly ⟨gold⟩ |
| `23dd907f` | 1 | fetched the Poetry Foundation text of the poem; the indented lines all fall in the second stanza, and no other stanza has indentation |
| `27d5d136` | 1 | truth tables recomputed: statements 1,2,3,4,6 are tautologies and only (NOT A → B) <→ (A OR NOT B) is not |
| `2d83110e` | 1 | string reversal yields exactly one instruction with one answer |
| `305ac316` | 1 | Chain still holds on pl.wikipedia: Bartlomiej Kasprzykowski played Roman in 'Wszyscy kochaja Romana' and ⟨gold⟩ Plaska in 'Magda M.' |
| `389793a7` | 1 | recomputed from the attached txt: houses at mile markers 1,8,12,16,25,28,30; greedy interval cover with radius 4 needs exactly ⟨gold⟩ towers and 2 is provably impossible |
| `3f57289b` | 1 | 1977 Yankees walk leader is Roy White with 75 BB (Reggie Jackson 74), and White had ⟨gold⟩ AB |
| `42576abe` | 1 | gold re-derived from the question's own stated rules: V-DO-S order, 'is pleasing to' semantics put the liker in the object slot → '⟨gold⟩ ' |
| `46719c30` | 1 | pietromurano.org publications list is still live and its oldest entry under the papers list is exactly the gold title (2001); the co-author Iram N. Khan has no prior work |
| `4fc2f1ae` | 1 | FA promotion log for Nov 2016 contains exactly one dinosaur (Giganotosaurus) and its FAC page names ⟨gold⟩ as nominator |
| `50ec8903` | 1 | gold recomputed by enumerating all 12 edge pieces under the stated constraints; ⟨gold⟩ -⟨gold⟩ is the unique edge left unfound |
| `5188369a` | 1 | Merriam-Webster WOTD for 2022-06-27 is 'jingoism' and the usage quote is still attributed to ⟨gold⟩ |
| `5a0c1adf` | 1 | East Germany is still the only defunct-country nationality among the post-1977 20th-century Malko winners, so ⟨gold⟩ Peter Flor (1983) is unique |
| `5cfb274c` | 1 | recomputed from the xlsx: 49 green cells, two degree-1 dead-end cells and odd cell count, so ⟨gold⟩ Hamiltonian cycle exists — gold '⟨gold⟩ ' is right |
| `5d0080cb` | 1 | paper's own equation still gives the gold; only the annotator's ojs1 URL host is dead, the paper is one search away at the current journal URL |
| `65afbc8a` | 1 | gold ⟨gold⟩ recomputed from the xlsx: the 64 non-blue cells form a single unbranching corridor from A1 to I20, and the 22nd cell along it is E3, fill ⟨gold⟩ |
| `6f37996b` | 1 | table recomputed: the only asymmetric pair is ⟨gold⟩ *⟨gold⟩ = c vs ⟨gold⟩ *⟨gold⟩ = ⟨gold⟩ so the counter-example subset is exactly {⟨gold⟩ } |
| `7673d772` | 1 | LII lists exactly 5 federal rule sets (Evidence is 5th alphabetically); counting the literal word 'witnesses' in rule titles gives Article VII (701, 702, 706 = 3) over Article VI (611, 615 = 2); Rule 701's 2011 amendment deleted '⟨gold⟩ ' |
| `7bd855d8` | 1 | recomputed from the xlsx: all columns except Soda sum to ⟨gold⟩ matching the gold exactly |
| `7d4a7d1d` | 1 | girlswhocode.com/about-us still carries the same chart (1995=37%, 2017=24%, 2022=⟨gold⟩ %), so the 13-point drop from 37% still spans 1995 → 2017 = ⟨gold⟩ years |
| `840bfca7` | 1 | the June 6 2023 Universe Today article links the Yusef-Zadeh et al. ApJL filaments paper, whose acknowledgments give R.G.A.'s NASA award number as the gold |
| `8e867cd7` | 1 | gold ⟨gold⟩ recomputed from the actual Dec-2022 Wikipedia revision AND today's revision; Studio-albums table lists exactly Corazon Libre (2005), Cantora 1 (2009), Cantora 2 (2009) in range |
| `935e2cff` | 1 | The only content violation in Legume's public logs is a BLP revision-deletion, and the Nov-2022 BLP policy page lists the three core content policies with NOR → '⟨gold⟩ ' |
| `99c9cc74` | 1 | re-transcribed the mp3 with Whisper; the audio matches the annotator's transcript verbatim and yields exactly the five gold ingredients in the requested alphabetized form |
| `9d191bce` | 1 | gold confirmed verbatim from the video's own caption track |
| `a0068077` | 1 | ClinicalTrials.gov NCT03411733 still lists Actual Enrollment = ⟨gold⟩ it is the only H. pylori/acne trial |
| `a0c07678` | 1 | Date-anchored and still derivable: the Fighters roster template as it stood in July 2023 lists #18 Kosei ⟨gold⟩ and #20 Kenta ⟨gold⟩ both pitchers, on either side of Tamai's #19 |
| `a1e91b78` | 1 | Video still live; frames at ~78-82s show emperor penguin chicks + southern giant petrel + an Adelie penguin on camera together = ⟨gold⟩ species |
| `a3fbeb63` | 1 | gold ⟨gold⟩ recomputed from the pptx: slides name crayfish, nematodes, isopods, eels, Yeti crab, Spider crab, jellyfish; the crustaceans are crayfish, isopods, Yeti crab, Spider crab |
| `b415aba4` | 1 | nature.com's Scientific Reports conference-proceeding + 2012 filter still returns exactly 4 articles, and exactly one (srep00914) contains zero occurrences of 'plasmon' — it studies nanodiamond, so gold '⟨gold⟩ ' is uniquely determined |
| `b816bfce` | 1 | chain is intact: Fafnir guards Hreidmar's house → journal Fafnir 2/2014 → Midkiff's 'Dragons are Tricksy' → '⟨gold⟩ ' quoted from Ruth Stein (1968) and Margaret Blount (1974) in distaste |
| `bda648d7` | 1 | gold '⟨gold⟩ ' confirmed by the paper's own title; the question's 'without abbreviations' instruction pre-empts the St./Saint scorer trap |
| `c365c1c7` | 1 | gold '⟨gold⟩ ' holds: ⟨gold⟩ MA (-71.00) is the easternmost presidential birth city, beating Milton (-71.07) and Brookline (-71.12), and ⟨gold⟩ (-157.86) is the westernmost |
| `c714ab3a` | 1 | gold ⟨gold⟩ is the unique consistent solution: if any human existed, 'At least one of us is a human' would be true, so no vampire could utter it; with 0 humans the statement is false and every vampire is lying |
| `cabe07ed` | 1 | the LibreTexts Introductory Chemistry 1.E Exercises page is still live and still names the horse doctor ⟨gold⟩ |
| `cf106601` | 1 | Wikipedia's 1928 participating-nations list still shows Cuba (1) and Panama (1) tied for fewest; the question's own tiebreak (alphabetical) selects Cuba → ⟨gold⟩ |
| `cffe0e32` | 1 | exhaustive bipartite matching over the docx confirms exactly one perfect matching of the 11 gifts; Rebecca is the only recipient no gift fits, and the table assigns ⟨gold⟩ → Rebecca |
| `d0633230` | 1 | scikit-learn 0.19 (July 2017) changelog still hosted and still lists exactly one 'Other predictors' bug fix: ⟨gold⟩ |
| `dc22a632` | 1 | Chain verified end to end and the source page is still live: Cheap Eats Albuquerque → carne adovada at Papa Felipe's → recommended by James Beard winners Jane & Michael Stern in '500 Things to Eat Before It's Too Late' |
| `dc28cf18` | 1 | Kinship count recomputed: 11 adults, 6 kids minus 3 second cousins = 3 eating kids → 18 potatoes → 9 lb → 1.8 bags → ⟨gold⟩ |
| `e1fc63a2` | 1 | Wikipedia Moon infobox still shows the perigee range, and ⟨gold⟩ (thousand hours) is robust across the plausible perigee/pace choices |
| `ec09fa32` | 1 | gold ⟨gold⟩ is the correct argmax (P(pos3)=17/27 > P(pos2)=5/9 > P(ball4)=47/81 > P(pos1)=1/⟨gold⟩ ); annotator's stated P3=19/27 is arithmetically wrong but the ranking and answer are unaffected |
| `f918266a` | 1 | gold ⟨gold⟩ confirmed by running the script: keep_trying only returns when Hmm.value == ⟨gold⟩ so the printed value is deterministically ⟨gold⟩ |
| `023e9d44` | 2 | the May-2023 Wikipedia revision still shows Maine's bottled-water deposit at 5c, and the stated arithmetic (3215 mi → 3200 → 160 bottles → $⟨gold⟩ ) reproduces the gold |
| `04a04a9b` | 2 | Nature's 2020 archive filtered to type=Article still returns exactly 1002 items today, so 4% rounded up = ⟨gold⟩ reproduces the gold |
| `05407167` | 2 | post still live (replit.com/blog/intel) and the last of its 7 GIFs shows the context menu with '⟨gold⟩ ' clicked, after which the blank lines collapse |
| `076c8171` | 2 | gold '⟨gold⟩ ' recomputed from the xlsx: Carnivore Loan Specialists has revenue/rent = 31000/50312 = 0.616, the unique minimum (next lowest is 1.356), and its type column reads ⟨gold⟩ |
| `08c0b6e9` | 2 | The concealing object is the film's parachute; the surviving Commons record still documents it as ⟨gold⟩ and ⟨gold⟩ |
| `08f3a05f` | 2 | recomputed Newton's method in exact rational arithmetic: x2=-4.9361 and x3=-4.9361 to 4 dp while x1=-4.9375 differs, so the smallest n with x_n == x_{n+1} is ⟨gold⟩ |
| `0a65cb96` | 2 | full chain re-derived: APOD 2015-08-03 names Marquette MI → Jacques Marquette → Marquette Building → ⟨gold⟩ & Roche; first name is ⟨gold⟩ under either the historical or the June-2023 firm name |
| `0e9e85b8` | 2 | Aug-2023 revision of Carl Nebel cites Thieme-Becker as ref #1; the de.wikipedia Thieme-Becker article had exactly one embedded image then, a scan of lexicon p.460 whose latest year is ⟨gold⟩ |
| `0ff53813` | 2 | gold '⟨gold⟩ ' is derivable from in-window papers: Kashyap 2019 uses a 'discrete time ⟨gold⟩ model' and Fader/Hardie 2018 is built on the 'beta-geometric (BG) distribution' |
| `114d5fd0` | 2 | endnote recomputed from the open-access UCL Press PDF: page 11's second-to-last paragraph carries note 14, whose Wikipedia citation is accessed ⟨gold⟩ November 2018 |
| `16d825ff` | 2 | Both halves re-derived: P685 was the highest-ridership train on 27 May 2019 (330), and the 2019 weekend/holiday timetable puts P685 into Pompano Beach at ⟨gold⟩ |
| `17b5a6a3` | 2 | USGS NAS still returns exactly one Amphiprion ocellaris record (Fred Howard Park, Pinellas Co. FL, 2018), whose ZIP is ⟨gold⟩ — gold reproduces today |
| `1dcc160f` | 2 | Re-derived gold=⟨gold⟩ . The 'Recommendation ... certain' the question names DOES exist for NeurIPS 2022 — it is the Area Chair Meta_Review note (recommendation=Accept + confidence=Certain/Less certain), not the reviewer form (which uses rating/confidence). Of the 4 NeurIPS 2022 'Yuri' papers, ⟨gold⟩ have confidence='Certain'. |
| `2b3ef98c` | 2 | gold is a letter-perfect anagram (100 letters each way) of the professor's sentence and is the correct Hamlet line |
| `2dfc4c37` | 2 | scraped the live boxofficemojo.com/year/world/2020/ table and reproduced gold=⟨gold⟩ exactly (intersection of WW top-10 with the same table sorted by the Domestic column) |
| `32102e3e` | 2 | gold recomputed from the attached xlsx: Blu-Ray block's minimum year is 2009 and its title is exactly the gold string |
| `33d8ea3b` | 2 | Date-anchored and still derivable from revision history: the 3 July 2023 revision of 'The Lord of the Rings' has no link to A Song of Ice and Fire but links High fantasy, whose 3 July 2023 revision links A Song of Ice and Fire → minimum ⟨gold⟩ |
| `3627a8be` | 2 | Science Advances 2021 Bizmoune Cave abstract still states beads are 'at least ⟨gold⟩ thousand years old'; Tritia gibbosula chain intact |
| `366e2f2b` | 2 | recomputed from the attached PDF: among Rental Houses, ⟨gold⟩ is the only one with both Pool=Yes and Vacancy=Yes |
| `3ff6b7a9` | 2 | the Jan 1, 2021 revision of en:Greenland is preserved and still shows population_estimate 56,081 for 2020 → 56,000; date-anchored and fully re-derivable |
| `42d4198c` | 2 | MediaWiki API: the 'Outer Wilds' page has exactly ⟨gold⟩ revisions before 2019-05-01, matching gold |
| `4d0aa727` | 2 | gold recomputed from the attached xlsx: 3 locomotives on the Sunset Picnic Trip, exactly 1 under the Steam header |
| `4d51c4bf` | 2 | gold recomputed from the xlsx: ⟨gold⟩ of 12 street numbers are odd (east-facing), so their rear awnings face west and take the sunset design |
| `544b7f0c` | 2 | gold verified verbatim in Valentina Re's chapter 18 of the OA book; the 'article' format flag is a FALSE POSITIVE because the question explicitly overrides GAIA's no-article rule |
| `54612da3` | 2 | gold recomputed from the attached xlsx: Whyte notation digits of the 7 steam locomotives sum to exactly ⟨gold⟩ |
| `56137764` | 2 | OpenCV changelog still says Mask-RCNN support added in 4.0.0, and '⟨gold⟩ ' is in the 4.0.0 contributor list; no other Chinese premier's name collides |
| `624cbf11` | 2 | end-2022 Wayback capture confirms Dastardly Mash (1979-1991) is the oldest flavor and Miz Jelena's rhyme ends 'So we had to let it die' |
| `6359a0b1` | 2 | Gold recomputed from the attached PNG: the 12 labeled edges close exactly and the shoelace area is ⟨gold⟩ |
| `65638e28` | 2 | Chapter 2 ('Dark Traces', pp. 37-56) of Westerink's 'A Dark Trace' names Robert ⟨gold⟩ as the influence on Freud's 'endopsychic myths'; both occurrences of 'endopsychic' in the whole book are p.43 (ch.2) and p.87, and the index lists '⟨gold⟩ Robert 43-45, 87, 111' |
| `65da0822` | 2 | all six non-acting pre-April-2019 DHS secretaries' bachelor's institutions still check out; ⟨gold⟩ is westernmost and UMass ⟨gold⟩ (71.038W) edges Harvard (71.117W) as easternmost |
| `67e8878b` | 2 | gold '⟨gold⟩ ' recomputed from the PDF and is the max over all four categories (⟨gold⟩ 3.8, Rental Houses 3.5, Campgrounds 3.4, Motels 2.2), even though the annotator only compared two of them |
| `6b078778` | 2 | Met API confirms 29.100.5 = El Greco's 'Cardinal Fernando Nino de Guevara'; Wikipedia (the annotator's source) still lists co-consecrators Camillo Borghese (became Paul V) and ⟨gold⟩ (never pope) |
| `708b99c5` | 2 | Connected Papers' own frontend states 'Node size is the number of ⟨gold⟩ ' and its renderer computes radius purely from citation count; the real DeepFruits graph's largest node is YOLO (Redmon 2015) at 45,971 ⟨gold⟩ 7.6x the runner-up |
| `71345b0a` | 2 | the 29 Feb 2004 Dragon revision (revid 2580816) removed the line '⟨gold⟩ :'; history is intact and the diff is still fetchable |
| `73c1b9fe` | 2 | USGS NAS occurrence data still contains the ⟨gold⟩ California (Colorado River) alligator record as the earliest west of Texas; no earlier western record has been added |
| `7619a514` | 2 | GitHub search today still returns numpy issue #10881 as the oldest closed issue carrying both 'component: numpy.polynomial' and the Regression label; its timeline shows the Regression label applied 2018-04-15, matching gold ⟨gold⟩ |
| `7b5377b0` | 2 | all three constants still resolve as annotated (L=11, A=2, C=150) and the equation recomputes to ⟨gold⟩ |
| `7cc4acfa` | 2 | gold recomputed from the attached xlsx: ⟨gold⟩ 12,055 vs Algrimand 11,907 |
| `7dd30055` | 2 | gold recomputed from the attached PDB: first two ATOM records (N and CA of GLU A2) are 1.45642 A apart, rounds to ⟨gold⟩ |
| `853c8244` | 2 | gold ⟨gold⟩ confirmed by counting hands on the actual Met object image: ⟨gold⟩ of the 12 jade figures grip an object with a visible hand; only the snake figure has both hands concealed inside its sleeves |
| `87c610df` | 2 | NIV Esther 1:1 still names India as the first place; ⟨gold⟩ was PM of India from 24 Mar 1977, covering April 1977 |
| `8b3379c0` | 2 | Oldest short on the @NatGeo Shorts tab is still 'Which shark species is the most massive?' (oggp1zVrcxE); its #9 is BLACKTIP REEF, and Monterey Bay Aquarium still lists ⟨gold⟩ m |
| `8f80e01c` | 2 | gold ⟨gold⟩ recomputed from the PNG pixel-by-pixel: bass-clef notes spell D-E-C-A-D-E, 5 staff lines + 6 notes - 2 notes-on-lines = 9 → 9 decades = ⟨gold⟩ years |
| `a26649c6` | 2 | gold ⟨gold⟩ recomputed from both sources, and both remain retrievable: the end-of-2018 Wikipedia revision gives 8,000,000 chinstraps and the 2020 Nature paper gives 3.42M breeding pairs → |8.00M - 6.84M| = 1.16M = ⟨gold⟩ tens of thousands |
| `a56f1527` | 2 | cover identification and unit conversion both check out; the answer is robust to which of Wikipedia's two heights you use |
| `ad37a656` | 2 | Phys.org archive for 15-07-2008 still contains the Tunguska acid-rain article; Britannica still says 15 megatons; the 15-Mt US test is Castle ⟨gold⟩ |
| `b2c257e0` | 2 | gold recomputed end-to-end: label reads 21 g fat per 144 g serving = 14.58%, and the last 2020 revision of Wikipedia's Butterfat article still states the 10% US ice-cream minimum, giving ⟨gold⟩ |
| `b4cc024b` | 2 | whitney.org work 65848 = accession 2022.128, high-res image legibly shows Penguin Classics 'ON WAR / CARL VON CLAUSEWITZ'; Wikipedia still states he joined the ⟨gold⟩ in 1813 |
| `b7f857e4` | 2 | Script in the PNG rebuilds the archive URL (still HTTP 200), and quicksorting [35,12,8,99,21,5] gives 3rd+5th = 12+35 = ⟨gold⟩ |
| `b9763138` | 2 | Tropicos ID for Helotiales is 100370510; ISBN-10 check digit of that 9-digit string recomputes to ⟨gold⟩ matching gold |
| `bfcd99e1` | 2 | gold ⟨gold⟩ recomputed from the attached PDF+xlsx, and it is stable under both readings of the 'Masters or higher in biology/biochem/biotech' qualification |
| `c61d22de` | 2 | both arXiv papers still live and the six axis labels still reconcile to '⟨gold⟩ '; date-anchored search reproducible today |
| `c8b7e059` | 2 | footnote 397 of Lauria's thesis is Hobbes's Leviathan; the two SAAM paintings quote Leviathan ch. XXI and ch. XIII, difference ⟨gold⟩ |
| `cca70ce6` | 2 | regraded the quiz image from scratch: 8 of 10 answers correct, 80 points + 5 bonus = ⟨gold⟩ |
| `d1af70ea` | 2 | gold arithmetic reproduced: Seattle (largest county seat by land area) 737,015 minus Cathlamet (smallest) 560 = 736,455 |
| `d5141ca5` | 2 | the {{Thomism}} sidebar (carrying the Gozzoli Aquinas portrait) was transcluded into 'Principle of double effect' on 19 Feb 2009; no image of any kind appears in any earlier revision |
| `d700d50d` | 2 | chain verified: Alan-a-Dale (a rooster) sings 'Whistle-Stop' in Disney's Robin Hood (1973), sampled sped-up with new lyrics for the Hampsterdance; composer ⟨gold⟩ |
| `d8152ad6` | 2 | gold ⟨gold⟩ is correct, but the annotator's own derivation is arithmetically wrong (uses 380 remaining files instead of 980, and picks Plus instead of Premium) — the two paths coincidentally round to the same cent |
| `db4fd70a` | 2 | gold ⟨gold⟩ matches the May-2023 Franklin/Foxboro stop order; the question is date-anchored and the 2023 state is preserved in the Wayback snapshot, so it is not stale even though the live page now differs |
| `dd3c7503` | 2 | the cited LibreTexts CK-12 page still lists honey 1.420 and mayonnaise 0.910 g/cm³ at 25C; recomputed n = ⟨gold⟩ |
| `df6561b2` | 2 | gold ⟨gold⟩ recomputed exactly; red/green membership confirmed by per-glyph pixel-color classification of the PNG, matching the annotator's two 27-number lists digit for digit |
| `e0c10771` | 2 | gold ⟨gold⟩ recomputed straight from the still-online NSI census report: 791.8 - 556.9 = ⟨gold⟩ thousand more women |
| `e29834fd` | 2 | counts check out and are frozen by the anchor: 44 Survivor seasons with exactly 2 repeat champions = 42 unique winners; American Idol had ⟨gold⟩ winners through S21 (May 2023); 42-⟨gold⟩ = ⟨gold⟩ |
| `e2d69698` | 2 | checked birthdates of all Survivor US winners through S44 (Aug 2023): ⟨gold⟩ (May 5, 1990) is the only May birthday |
| `e4e91f1c` | 2 | article text recovered; it reads 'veil of print' where the citation says '⟨gold⟩ of print', so the mismatching word is exactly the gold '⟨gold⟩ ' |
| `e8cb5b03` | 2 | Wayback diff reproduced exactly: '⟨gold⟩ ' is a Large Ration on the 2021-03-22 snapshot and is replaced by 'Walleye' on 2021-04-21 |
| `e9a2c537` | 2 | gold ⟨gold⟩ recomputed from the PDF: 9 Rick Riordan books, 2 Available, ⟨gold⟩ with status Checked Out or Overdue |
| `ecbc4f94` | 2 | the last 2022 revision of en:Lego (oldid 1128616160) embeds exactly 12 [[File:]] images plus the infobox logo = ⟨gold⟩ matching gold |
| `ed58682d` | 2 | song structure is confirmed as Intro-Verse-Chorus-Verse-Chorus-Interlude-Verse-Chorus-Chorus-Outro by a published production analysis, so the 2nd chorus follows verse 2 directly and the word before it is verse 2's last word; the chorus-vs-refrain ambiguity I feared does not materialise |
| `edd4d4f2` | 2 | recomputed from the attached xlsx: the Murder Mystery Express locomotive is #266, a 2-8-4 steam engine; the American name for 2-8-4 is ⟨gold⟩ |
| `f2feb6a4` | 2 | both 2022 sale prices still on public record; the higher is $900,000, matching gold |
| `f3917a3d` | 2 | gold recounted from the MediaWiki revisions API: exactly ⟨gold⟩ revisions before 2023-06-01, and no June-2023 edits so both readings of 'until June' agree |
| `f46b4380` | 2 | gold '⟨gold⟩ ' confirmed live on robertchristgau.com: ⟨gold⟩ is listed with a symbol and no letter grade, ⟨gold⟩ is not reviewed at all, This Fire is C+ |
| `0512426f` | 3 | video still live and the narrated number is confirmed in the transcript at ~8:45, right where the dinosaurs appear |
| `0bdb7c40` | 3 | full chain re-verified: APOD 2006-01-21 is the Apollo 12 self-portrait (Conrad reflected in Bean's visor) → Astronaut Group 2; of Group 2, Ed ⟨gold⟩ has the least time in space at ⟨gold⟩ minutes, with Elliot See correctly excluded (never flew) |
| `3da89939` | 3 | Gold reproduces from the free full-text PDF: numbering the paper's alphabetical bibliography ⟨gold⟩ -⟨gold⟩ in printed order gives Ding=⟨gold⟩ Zock=⟨gold⟩ Semma=⟨gold⟩ Ascherio=⟨gold⟩ Wan=⟨gold⟩ matching '⟨gold⟩ ' |
| `50f58759` | 3 | recounted via the MediaWiki API over the last pre-July-2023 revision of all 31 'August N' pages: exactly ⟨gold⟩ distinct tweet citations, matching gold |
| `56db2318` | 3 | Brute-forced all weights 2-⟨gold⟩ x all legal adjacent transpositions (indices 3..10): exactly one solution, (⟨gold⟩ ), matching gold |
| `5b2a14e8` | 3 | Ruffwear ambassador story dated Dec 8 2022 is still live and still the only Dec-8-2022 story; it mentions ⟨gold⟩ |
| `676e5e31` | 3 | the 1959 PDF's item lists make the question's convoluted selection rule deterministic; 7 standards select exactly as annotator says and 6 are superseded → ⟨gold⟩ |
| `8131e2c0` | 3 | gold read straight off the on-screen season-4 results table in the video; both CFM values match exactly |
| `851e570a` | 3 | Boggle solver over words_alpha reproduces the gold: max word length is 8, and '⟨gold⟩ ' is alphabetically first among the length-8 words |
| `872bfbb1` | 3 | both halves verified: the painting's four fruits are watermelon/⟨gold⟩ /lemons/⟨gold⟩ and only Pear + ⟨gold⟩ are on the Ile de France Oct-1949 breakfast menu; clockwise from 12 ⟨gold⟩ precede ⟨gold⟩ |
| `983bba7c` | 3 | gold '⟨gold⟩ ' still derivable: all three sources live, and the animal-term intersection of the Lagkouvardos and Tapia papers (bodies only, bibliographies stripped) is {human, ⟨gold⟩ }, of which ⟨gold⟩ is the only non-human animal also in the 2021 Nutrients trial |
| `9b54f9d9` | 3 | the 99 spreadsheet foods pair exactly into 49 synonym pairs with 'turtle soup' left over, and the XML CATEGORIES list contains '⟨gold⟩ ' |
| `9e1fc53b` | 3 | Constraint puzzle has a unique solution and every premise checks out (leather kilt excludes Druid/Rogue; Metamorphosis is ⟨gold⟩ -only in WotLK; the bear must be a ⟨gold⟩ pet; only a Frost DK can be the plate ice-user) |
| `c3a79cfe` | 3 | Gold ⟨gold⟩ re-derived from primary sources. Cleveland Elementary School is unique in the WMATA region, and its nearest station is Shaw-Howard University (197 m), not Mount Vernon Square (1,072 m). The 2022 Yellow Line runs Huntington-Greenbelt so it serves Shaw-Howard, and counting Yellow-Line stops to Reagan National gives exactly ⟨gold⟩ . |
| `c526d8d6` | 3 | gold ⟨gold⟩ exactly reproduces the paper's actual final equation; the article literally defines the spreadsheet's 'Menten Constant' k_m as the specificity constant, so the annotator's substitution is correct |
| `da52d699` | 3 | gold reproduced from the xlsx dates; '⟨gold⟩ ' has the lowest words/day under both inclusive and exclusive day-counting, so the ranking is not sensitive to the annotator's inconsistent day counts |
| `de9887f5` | 3 | Both halves re-derived from primary PDFs: Fiedler 2002 methods = shrimp fed ~1 cm pieces of seastar; Valencia-Mendez 2017 = Hymenocera picta ~4.5 cm TL. 1/4.5*100 = ⟨gold⟩ .2% → ⟨gold⟩ matching gold. |
| `e961a717` | 3 | 2021 revision of 'Monarchies in Asia' lists 13 national monarchies; exactly one (Bhutan) is landlocked, giving ⟨gold⟩ |

---

## Method

Per task: read the question and gold; read the annotator's recorded derivation and ask whether executing those steps **today** still produces that gold, and whether their prose matches what they actually computed. Then verify — recompute ciphers, arithmetic, spreadsheets, images, audio and chess positions, and fetch every cited URL. All 38 attached files were opened. The default verdict was `clean`.

Any verdict resting on reasoning rather than re-derivation — usually because a source blocked automated access — was re-run at a higher standard, on the principle that **a blocked fetch is an obstacle, not a verdict.** That pass changed two verdicts out of nine.

**On staleness.** A date-anchored question ("as of 2022") is *not* stale merely because the live page changed: if the source preserves history — Wikipedia revisions, dated archives — the gold is still derivable and the task is sound. Many tasks a naive keyword scan flagged were confirmed fine on exactly this basis. A task is stale only when the question drifts (unanchored "currently"), when the source no longer exposes the historical state the annotator used, or when the source is gone.

## Limitations

- **16.4% is a floor.** SWE-bench Verified used three independent annotators per sample. Most tasks here were audited once; only the soft calls were audited twice, and that second pass changed two of nine verdicts.
- **One defect was found by someone else.** `f0f46385` was first audited as clean: all 45 ASEAN capital pairs were recomputed correctly, but the *membership roster* those pairs range over was never re-checked, and Timor-Leste joined ASEAN in October 2025. It was caught by an unanswered report on GAIA's own community tab. Verifying the computation while trusting the premise is a real failure mode of this method, and there may be more of it.
- **2 clean verdicts remain `argued`** — irreducible judgements about how to read the question. No amount of fetching settles them.
- **Ambiguity is a judgement.** Reasonable readers will disagree on some question-mismatch calls. Each states its evidence so that disagreement can be specific — and each is one line in a JSON file, so disagreeing is cheap.
