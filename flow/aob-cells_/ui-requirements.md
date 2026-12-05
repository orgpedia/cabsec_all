# Requirements: the cells chart and video

**Version:** 0.25 · **Date:** November 30, 2026 · **Status:** requirements only, agreed with Mukund before coding. The data is specified in `requirements.md`; this document specifies what is drawn from it. The look and the event animations follow the storyboard (`ui/storyboard.html`).

---

## 1. Purpose and scope

- **U1. Two outputs, one engine.** An interactive web page and a short video for LinkedIn and X are drawn by the same code from the same data, so they never differ.
- **U2. The whole run, or one Prime Minister's term.** The page plays the whole run from 15 August 1947 (`timeline.json`: 392 frames, 379 events, 33 salient; the years before the Rules of 14 January 1961 from the cabinet lists, U24b), or one Prime Minister's term, chosen in a row of chips above the stage (it scrolls sideways; a fading edge and ‹ › arrows show there is more, and move it): "All", then one per term in order, each with the photo, the name, the years and the number of changes. A repeated term is its own chip (Indira Gandhi 1966–1977 and 1980–1984; Vajpayee 1996 and 1998–2004); a term with no change stays, faded. The link names the term (`#pm-manmohan-singh`, `#pm-indira-gandhi-1980`). Before 2004 the readings of the scanned gazettes still have known gaps (`review/states-issues.md`), noted under the stage. A cell's size is scaled to the whole run's largest frame in every term, so sizes compare across terms (864 subjects in 1961, 1,846 at most).
- **U2a. A term** is cut from the whole run in the page: it opens on the government as it stood on the day of swearing-in, plays the changes notified in the term (from the day of swearing-in to the day before the next Prime Minister's), and ends on the day before the next one, with a card for its last seconds: "Under Manmohan Singh: 42 → 51 ministries · 4 created, 2 abolished, …". A change belongs to the term in which it was notified, even if the government before decided it. In the whole run, a thin band under the scrubber marks the terms; clicking one plays it.
- **U3. Top-level units only.** A cell is a top-level unit of the First Schedule (requirements R1). Departments inside a ministry are not drawn.
- **U4. English only** for now. The data keeps the Hindi names for later.

## 2. The engine

- **U5. Deterministic.** The animation is driven by a timeline clock, not the wall clock: fixed physics steps (60 a second) and seeded randomness. The same time `t` always draws the same picture, live or frame by frame.
- **U6. Seekable.** Play, pause, scrubbing and jumping to a year or an event are all "go to time t".
- **U7. One script, two directors.** A timeline (§9) lists every year's events with their timing. The **Full run** and the **Story** (§3) are two ways of timing the same script.

## 3. The two views

- **U8. Full run.** The cell chart alone, as one continuous animation from the first frame to the last: every year and every event, at a steady pace of about 1.5–2 seconds a year, with no stops. The camera stays wide. Each event plays its animation where it happens, with a small badge beside the cell ("+ AYUSH", "Coal & Mines splits") instead of a caption card, so the whole government is seen changing over the years.
- **U9. Story.** The same run, but time slows at the **salient** events: the camera eases in, a veil fades the other cells, and a caption card names the change. Between salient events, the years pass quickly with small badges, as in the Full run.
- **U10. Salient events** are chosen by a person in the corrections file (`cells-names.yml`), each with an optional caption of its own. The rest are captioned from the data (requirements R12).
- **U11. Year by year.** Events are grouped by calendar year. Within a year they play in date order; events on the same date play one after the other, in the order of requirements R8.
- **U12. Small changes** below a good share resize a cell smoothly at the year's change, without a badge (requirements R9).

## 4. The web page

| Area | What it shows |
|---|---|
| Header | A slim black bar: orgpedia's mark and wordmark, then "Evolution of Ministries"; no other links, no breadcrumb and no introduction, so the stage and its controls fit on a laptop screen without scrolling. Under it, one line: the page title, and "All ministries and their histories →" |
| Left: event list | As tall as the chart's card beside it. Its count and a "Show ▾" menu of checkboxes, one per kind of change (§4a), then the search, then a scrollable list of every event, grouped by year, each with its kind badge and caption. The current event is highlighted and the list scrolls with the animation. Clicking an event jumps there. Salient events are marked. |
| Centre: stage | The cells (§6) |
| Stage, top left | The year, large and faint; under it, very faint, the count of units: "44 ministries · 7 departments & offices" |
| Stage, top right | "In office" (§8): the President, the Prime Minister and the Cabinet Secretary as three small circles |
| Stage, bottom | The caption card (Story), or the badges (Full run) |
| Under the stage | Play/pause, the timeline scrubber (as long as the row allows) with year ticks and a mark for each event, the clock, and a button that reads as one ("⚙ Story · 1× ▾", tinted blue) opening a menu with the Story / Full run toggle, the speed and sound on/off (off by default). The previous or next change is the ← → keys; there are no buttons for them |
| Under the controls | One line: "Size of a cell = the number of subjects the Allocation of Business Rules give it", the Rules linking to cabsec.gov.in/documents/rules-of-business, and "About the data", folded: a short list (what a subject is, the sector colours, before 1961, before 2004, the terms, the sources of In office). There is no other chart: the cells are the whole picture. |
| Footer | As on orgpedia.in: the black bar with the wordmark, Disclaimer, Report an error, View on GitHub, CC BY 4.0 |

- **U13. Hover or tap a cell:** its full name, subjects, sector, and its names over time.
- **U14.** The page works on a phone: the event list moves under the stage, the "In office" strip is hidden, and the caption card is one line (cut with "…").
- **U15. Hosting.** A self-contained static site, with no server, on Cloudflare Pages at **ministry-evolution.orgpedia.in** (U63), built from the repository `orgpedia/site.cabsec-aob`.

## 4a. Search and the kinds shown

- **U37. Search.** A search box above the event list finds every unit whose names, at any time, hold all the words typed ("education" finds HRD; "jal shakti" finds Water Resources). It shows:
  - the units found, each with its years ("Planning Commission (2004–2015)", "Defence (since 2004)");
  - the number of matches, "2 of 7": each shown change that involves a unit found, in time order, or the unit's first appearance if it has none;
  - ▲ / ▼ (and Enter / Shift+Enter) to go to the previous or next match, which moves the playhead there.

  While searching, the units found are lifted above a veil, and the event list shows only their changes.
- **U38. The kinds shown.** In the "Show ▾" menu of the Changes panel, a checkbox per kind of change (merged, absorbed, split, spun off, created, abolished, moved, renamed, size changes) and "In office", each with its count. A kind turned off is **not shown**, but it still happens, because the cells must stay true to the Rules:
  - it plays quietly and faster: no badge, caption, zoom, ring or sound; a renamed label changes without the scramble;
  - it leaves the event list, the scrubber's marks and the previous/next steps;
  - in the Story, a salient event of a hidden kind gets no pause;
  - a hidden change does not hold up a shown one on the same unit.

  "In office" turned off hides the three circles and their lines in the list.
- **U39. Quiet years pass quickly.** A year with no shown change takes 0.5 seconds in the Full run and 0.35 in the Story, instead of 1.8 and 1.05, so hiding kinds shortens the run.
- **U40.** The choice of kinds is remembered in the viewer's browser. The video uses its own fixed choice.

## 5. The video

| | |
|---|---|
| Size | 1080 × 1350 (4:5) |
| What it shows | The whole run, **15 August 1947 to the latest amendment** (the article's story), in the Story view (§3) |
| Two cuts | **X:** at 2× (2:04 with the cards; X's limit without Premium is 2:20). **LinkedIn:** at 1.5× (2:44). Same picture, same captions |
| Frame rate | 30 frames a second |
| Format | MP4, H.264 (yuv420p, CRF 20, fast start), about 45–55 MB |
| Captions | Burned into the picture, since both feeds autoplay muted; an `.srt` beside each file, timed to its speed |
| Sound | None for now. The event sounds (§7) can be added later, rendered from the timeline so they land on the frames |
| Not in the video | The event list, the controls, the hover and the cell card |

- **U16. The video layout** is the page itself with `?video=1`:
  - a black title band (150 px): "How India's ministries divided, fused and popped", and "1947 → 2026 · every change to the Allocation of Business Rules";
  - a square stage (1080 × 1080, the engine's stage 1000 × 1000), with the year larger (96 px), the In office strip enlarged, and the caption card 980 px wide with 30 px text; the amendment link is left out;
  - a grey band at the foot (114 px): "Size of a cell = the number of subjects the Allocation of Business Rules give it · Source: cabsec.gov.in · orgpedia.in";
  - the camera zooms in no more than 1.3× (not 1.75×, U23), so the whole map stays readable;
  - no CSS transitions: every frame is what `renderAt(t)` draws.
- **U17. Cards.** A title card (2.5 s): orgpedia's mark, the title, "1947 → 2026". An end card (3 s): orgpedia.in, what a cell is, and the source. The run holds on the 2026 map for its last seconds before the end card.

## 6. The look

- **U18. Professional, calm, trustworthy, modern.** orgpedia's page style (Tailwind's defaults): light grey page (`#f3f4f6`), white cards with grey-200 borders, the system sans-serif font, headings `#111827`, text `#333333`, and blue-600 (`#2563eb`) for buttons, links and the caption's edge.
- **U19. Sectors** colour the cells, in muted mid-tones. White labels pass 4.5:1 contrast on every one:

| Sector | Fill | Membrane |
|---|---|---|
| Economy & industry | `#3D5A80` | `#2F4663` |
| Infrastructure & energy | `#5B5788` | `#46436A` |
| Land, water & rural | `#4A7766` | `#395C4F` |
| Social & culture | `#9C6B3F` | `#795331` |
| Security & external | `#93525A` | `#723F46` |
| Science | `#3C7480` | `#2E5A63` |
| Centre of government | `#5A6472` | `#464E58` |

  Each unit's sector is kept in the corrections file and set by a person. A spin-off or a split takes its parent's sector unless the file says otherwise.
- **U20. A cell's area is its number of subjects:** radius = k·√subjects, with a smallest radius so that a unit of 0–2 subjects (the Ministry of Planning, NITI Aayog) is still a visible dot.
- **U21. The cells are soft:** a gooey blob with a darker membrane, a faint nucleus and a faint highlight. They breathe slightly and jostle in a loose physics field, clustered by sector.
- **U22. Labels** are the short name ("Ministry of" and "Department of" left off; "and" as "&"), kept in the corrections file where the data's name is long. A label sits inside its cell when it fits; a cell in focus that is too small gets its label beside it.
- **U23. Focus:** a veil fades the other cells and the camera eases in, zooming no more than 1.75× (1.3× in the video, U16).

## 7. The event animations

| Event | Animation | Sound |
|---|---|---|
| split | Mitosis: the cell stretches, pinches at the waist and snaps into two, each with its own nucleus | snap |
| spun off | Budding: a bump grows on the parent and pinches off | snap |
| merged | Two cells drift together, a bridge forms, they flow into one | squelch |
| absorbed | The big cell engulfs the small one, which fades inside it | squelch |
| moved | A droplet travels along a short bridge from one cell to the other; both resize | soft pop |
| born | Pops in from a speck with a springy overshoot and two rings | rising blip |
| ended | Trembles, then bursts into droplets | burst |
| renamed | The label scrambles into the new name; a ring pulses | chime |
| grew / shrank | A spring to the new size, with a jelly wobble | soft swell |

- **U24a. The safety net.** At every frame the stage holds the frame's units, whatever the events say: a cell whose unit is not in the frame fades out; a unit with no cell fades in; while an event on the unit is still playing, it is left to the event. A unit's absence, not its size, decides it: a unit with 0 subjects (the Ministry of Planning) stays, a dot. Checked by a test: with no event playing, the cells on stage are the frame's units, in both periods and both views.
- **U24.** At a re-issue (requirements R11: 1985, 2004), one caption first ("Re-issue", its date, and what it did, from `reissue_notes`), held for about 3 seconds in both views, then its structural changes; its size changes are plain resizes.
- **U24b. Before the Rules (requirements R12).** The run from the start begins in 1947. While the date is before 14 January 1961, the count under the year adds "sizes approximate". At 14 January 1961 one caption, "The Rules begin", says that sizes are counted from here, held like a re-issue's (U24). Before 26 January 1950 the first circle of the In office strip is the Governor-General (U25); there is no Cabinet Secretary before February 1950, so that circle is empty.

## 8. In office

- **U25.** Three small circles, top right: the **President**, the **Prime Minister** and the **Cabinet Secretary** in office on the frame's date. Each has a photo, the name and the title. The three in office today are shown in colour; those before them in greyscale, to match the palette. A photo is cropped near its top, where the face is, unless `people.json` gives it a `crop`. When the office-holder changes, the circle crossfades, and the change is listed in the event list (not as a cell event).
- **U26.** The office-holders are kept in their own file, `src/people.json`, not in `cells.json`, so that the AoB data stays the Rules alone. The names and dates come from the official lists (pmindia.gov.in, presidentofindia.gov.in, cabsec.gov.in), each named in the file:

```json
[{"office": "pm", "name": "Manmohan Singh", "from": "2004-05-22", "to": "2014-05-26", "image": "people/manmohan-singh.jpg"}]
```

- **U27.** Until a photo is given, the circle shows the person's initials. Photos are supplied by Mukund, from sources he has the right to use; the build does not fetch them. Each is resized to 200 px on its short side, the original kept in `src/people-originals/`; a photo whose face is small gets a `crop` (`{x, y, size}`, fractions of the photo). On 30 November 2026 photos of five Cabinet Secretaries were added (Prabhat Kumar, B. K. Chaturvedi, K. M. Chandrasekhar, Ajit Kumar Seth, Pradeep Kumar Sinha); with Rajiv Gauba and T. V. Somanathan, seven of 33 have one. T. R. Prasad, Kamal Pande and all before 1998 still show initials.

## 9. The data the UI reads

- **U28.** `cells-2004.json` (later `cells.json`), as in requirements §6.2, with these additions:
  - each unit's **kind** (ministry, department, or secretariat/office), from its First Schedule item, for the count under the year;
  - each unit's **sector** and **short name**, from the corrections file.
- **U29.** The corrections file (`cells-names.yml`) names units by their name as the data prints it, not by id, so one file serves the 2004 build and the whole run. It holds `sectors` (each sector's list of names), `short` (a label per long name), and `events`, keyed `"<series> <kind> <short name>"` (as in `events[].key`), each `keep`, `drop`, another kind, or `{salient: true, caption: …}`. A call that names no event is listed in the review (`unused_calls`); a unit with no sector too (`no_sector`).
- **U30.** A build step (`make timeline`) writes `ui/timeline.json` (from 1947, with `src/prologue.yml` in front of the Rules; the page cuts the terms from it, so `ui/timeline-2004.json` is no longer read): per year, its events in order, the frames' sizes, the salient flags and captions, and the in-office changes. The web page and the video both read it.
- **U31.** `people.json`, as in §8.

## 9a. Links to the documents

Every change on the page leads to the document that made it, and every cell to the Rules it stands for. Both pages open in a new tab, so the animation keeps its place. Nothing here is drawn before 1961: the cabinet lists have no pages.

- **U41. The amendment behind a change.** Under each change in the event list, a line: "Amendment #106 ↗ · change 3, 5". "Amendment #106" (the series) links to the amendment page; each "change n" to that change on it (`/amendment/106/#c3`, U48). A change is one of the change objects detected from the document (its op: insert, omit, replace, substitute_text, renumber); the ones listed are those whose target or result touches the event's units (a heading or a subject), found through their eIds in `changes.json`. If none does, only "Amendment #106". At a re-issue the line says "Re-issue #174". In the Story, the caption card of a change links to its amendment too ("Amendment #106 ↗"). The line names no ministry: the links to each ministry's history under every change were dropped (30 November 2026) as too long; a history is reached from the cell's card (U42), the follow chip (U66), the ministry index and the 404 page's search. The amendment pages' lists of changes dropped them too.
- **U41a. Before 1961, the Council of Ministers lists.** The five frames of 1947–1957 (U24b) are read from lists of the Council of Ministers that cabsec.gov.in publishes (15 August 1947, 26 January 1950, 6 May 1950, 13 May 1952, 18 April 1957; `order` in `src/prologue.yml`). `make timeline` gives each frame its `source` (the PDF's address and title, from `input/documents/council/items.json`). A change of those years has, in place of the amendment, "Council of Ministers list, 26 January 1950 ↗" in the event list, in its caption and on the ministry pages; "About the data" links all five; `changes.csv` gives each change its `source` (the amendment page, or the list). There are no pages or page images for them.
- **U41b. cabsec.gov.in's addresses.** In November 2026 cabsec.gov.in moved its documents from `/writereaddata/…` to `/report_document/…`. `input/src/discover.py` writes the new form and reads both; `input/src/onetime_report_document.py` checks a few documents of each collection at the new address (`check`, run where the site can be reached) and rewrites `file_url` in `input/documents/<collection>/items.json` and `downloads.json` for the collections that passed (`apply`). The site's links to the orders and the Rules come from those files.
- **U42. A cell leads to its ministry.** Clicking any cell pauses the animation and opens a small card by it: its name, its years and its subjects now, and three choices: **Follow it here** (U66), **Its history ↗** (its ministry page, §9b) and **Its subjects in the Rules ↗** (the Rules as they stood on that date, at its section of the Second Schedule: `/rules/106/#U004`). Before 1961 there is no Rules page, so that choice is left out. The hover says "Click: follow it, its history, its subjects".
- **U66. Following a ministry.** "Follow it here" turns the chart into that ministry's own run (U54) in place, within the run in hand: the whole run, or the Prime Minister's term chosen (U2), so "Culture under Manmohan Singh" can be watched. A chip above the stage says "Following Ministry of Culture · 6 changes here" (or "no change in this run"), with its history link and "✕ Stop following", which goes back to every ministry at the same date. Choosing another term keeps the ministry followed. The search results have a "Follow" button by each ministry found. The link names both: `#pm-manmohan-singh&follow=culture`. Beside the page's title, a link to all the ministries' histories.
- **U43. The amendment page: header.** "Amendment #106", the S.O. number, the date issued and the date in force, a link to the PDF on cabsec.gov.in, the previous and next amendment, and the Rules before and after it (links to U47). Under it, the count of its changes: the total, how many to the First Schedule and how many to the Second (and to the Order's rules, or not placed), and how many were applied.
- **U44. The amendment page: the pages and the changes.** For each page of the document, two panels side by side:
  - left, the page image, with each change's words boxed and numbered (from the word boxes in the extracted data);
  - right, the change objects on that page, in order: the number, the clause ("2(a)(i)"), the op, what it cites (schedule, entry), its new text, and what it did to the Rules (before → after, and whether it was applied, from `changes.json`).

  Hovering or clicking a change on either side marks it on the other. Each change has its anchor (`#c3`). On a phone the panels stack, the image first.
- **U45. How the document was read.** Under the pages, every edit made to get the data from this document, in order, each with who and when: the word edits (before → after), the edits to fields and relations, the inference rules applied to its changes (the rule, its status, its note), and its known issues. From the task's `conf/<file>.edits.yml`, the states' `decisions.yml` and `inferences.json`, and `known.yml`.
- **U46. Re-issues** (174, 1985; 271, 2004) are not amendments: their page has the header (U43) and the changes they made, says that it is a re-issue, and shows no page images.
- **U47. The Rules page.** `/rules/N/`, the Rules after amendment N (`/rules/0/`: the Rules of 1961 as made):
  - a header: "The Rules after amendment #N", the dates it was in force ("In force from 27 September 1973 to 9 November 1973", "… to today", "… replaced the same day"), the amendment that made it and the one that replaced it (links), the previous and next version, and a link on cabsec.gov.in to the consolidated Rules it was built from;
  - a note that the text is inferred, not official: worked out by applying the amendments (#k to #N), as read from the gazettes, to the consolidated Rules (or the Rules of 1961), so that where an amendment could not be placed it may differ from the real text;
  - the whole First Schedule, numbered as printed, each ministry, department and office linking to its section of the Second Schedule;
  - the whole Second Schedule, each unit's section with its numbered subjects. A section's anchor is the cell's id (`#U004`), which lasts through renames, so the same link works in every version; its eId works too. Each heading has a link mark to copy.

  No page images.
- **U48. The pages are written out.** `make site` writes each amendment page (`/amendment/<n>/`) and each Rules version (`/rules/<n>/`) as its own HTML file, with its text in the HTML (U58), so it can be found and shared; the page images are separate files (`pages/<file>/<page>.webp`). What needs script (the marks linking image and changes, U44) is added in the browser. The query links of U41–U42 are these paths: `/amendment/106/#c3`, `/rules/106/#U004`.
- **U49. The page images** are made from the PDFs by `make page-images` (pdftoppm, then WebP), about 1,400 pixels wide; the build does not fetch the PDFs.
- **U50. Size.** The site is hosted on Cloudflare Pages, which takes up to 20,000 files a site, none over 25 MiB, on its free plan. The site has about 2,900 files (about 330 MB), none over 1 MB: about 2,000 page images at 100–120 KB, the 387 Rules pages (each about 0.5 MB, with no styles or scripts repeated inline), and the amendment and ministry pages, previews and photos.

- **U51. One look.** Every page of the site (the chart, the amendment, Rules and ministry pages, the index) follows orgpedia's style (U18): its black header bar with the wordmark and the blue rule under it, the breadcrumb, the light grey page and white cards, the system font, the same colours for text, links and the sectors (U19). Dates are written "14 February 1969"; numbers as in the documents.

## 9b. Ministry pages

One page for each top-level unit (requirements R1), about 180, telling its story through its own changes. Departments inside a ministry have no page (later). Built by `make site` (`cells/ministry.py`): U52–U57a.

- **U52. Named by today's name.** A unit's page is named and addressed by its name today, or its last name if it was abolished: "Ministry of Education", `/ministry/education/`. Under the title, its earlier names with their years: "Human Resource Development 1985–2020 · Education and Social Welfare 1971–1985 · Education 1947–1971". Each earlier name has a small page that sends the reader on (`/ministry/human-resource-development/`), and every name is in the page's title and text, so a search by any of them finds it. One page per unit id, which lasts through renames (requirements §5).
- **U53. The family.** "Came from" and "Gave rise to": the units it took subjects from or gave them to, each linking to its page; for an abolished unit, "succeeded by" (Planning Commission → NITI Aayog), and back. Where a merger kept this unit's id because it brought the larger share, the page says so.
- **U54. Its own animation.** The chart itself, embedded in the page (`index.html?unit=U142`, the stage and controls only): from just before the unit began to its end (or today), every change of the government still happens, so the picture stays true, but only the unit's own changes play visibly, each structural one with its caption (Story); the others are muted, so the years without its changes pass quickly (U39). Only the unit and the units it dealt with keep their sector colours; every other cell is plain grey. The unit is held at the middle of the stage, its kin drawn in around it, and the camera stays with it. The other changes go by as fast as they can (a year without one of its changes takes 0.12 seconds), and a re-issue's caption shows only where it touched the unit. Clicking a cell opens its Rules (U42). It can be rendered as the unit's own video (§5).
- **U67. Its line.** A ministry carries on the units before it: its line, worked out from the changes (`cells/lineage.py`). From the unit, step back to the unit that fed it most when it was made: the unit split, or of a merger the units merged, and any unit absorbed into it the same day; of these, the one whose names share most words with the ministry comes first, then the one that brought the most subjects. A unit created from nothing, or spun off from another, begins a line of its own. The corrections file's `lines` sets a step by hand (`U109: U014`, Railways from 1986 carries on Railways 1957–1985) or cuts it (`stop`). The page shows "Its line" (Information Technology 1971–2001 → Communications & IT 2001–2016 → Electronics & IT since 2016), its title "since 2016 · its line since 1971"; its changes, family and animation (U54, U66) follow the whole line, the camera handing over from unit to unit. An earlier unit's page says where its line goes on.
- **U55. Size over time.** Shown by the cell itself in U54 (an earlier bar chart of subjects by year was dropped as dull).
- **U56. Its changes.** Every change of the unit, in time order: the date, the Prime Minister, what happened in words ("Takes 4 subjects from the Ministry of Labour and Employment"), the other units (links), and the amendment and its changes (U41). Each change shows the subjects it moved, by their text; not at a re-issue (174, 271), where every subject is reworded (R11). Each change links to the Rules after it, at this unit's section (U47).
- **U57. Its subjects.** The unit's subjects today (or when it ended), in full, in a list that opens and closes, linking to its section of the current Rules. The subjects at another date are a link to that version of the Rules, not repeated. Before 1961 there are no subjects, only names and changes; before 2004 the known gaps of the data are noted, as on the chart.
- **U57a. The index.** `/ministry/`: every unit, today's first and then the abolished ones, grouped by sector, each with its years and its number of changes.

## 9c. Publishing

- **U58. Text in the HTML.** Every page carries its content as HTML, not only as what the script draws: the chart page a short summary and the list of changes; a term page its summary card (U2a) and its changes; the amendment, Rules and ministry pages all their text. A reader without script, and a search engine, reads the same facts.
- **U59. A real address for each thing.** Besides the chart, `/pm/<term>/` for each Prime Minister's term (U2), `/ministry/<name>/`, `/amendment/<n>/` and `/rules/<n>/`, each a written page (U48) with its own title and description. The `#pm-…` links of U2 still work and lead to the same view.
- **U60. Previews.** Every page has Open Graph and Twitter card tags: title, description and a 1200 × 630 image (JPEG), rendered by `make images` in headless Chrome:
  - the chart: the government of 1947 and of today side by side ("17 ministries in 1947 → 53 in 2026");
  - each ministry: its own line (U67), the line's cells coloured and the rest grey, its name and years, cropped in around its cell (179 images, about 10 MB);
  - each term (U59), when its page is made: its summary card ("42 → 51 ministries");
  - the amendment and Rules pages share one image.
- **U60a. A description on every page** (`<meta name="description">`, about 150 characters), written by the build from the page's facts: "Ministry of Education: its history from 1947, its names, every change to its subjects and the amendments that made them."
- **U61. For search engines.** Written by `make site`:
  - `sitemap.xml`: every page (the chart, the ministry index and pages, the amendment and Rules pages), with its last change; the redirect pages of former names are left out;
  - `robots.txt`, pointing to the sitemap;
  - a canonical address on every page, on `https://ministry-evolution.orgpedia.in/`;
  - all written by `cells/publish.py` at the end of `make site`; a page's last change is kept between builds in `output/site-pages.json` (a hash of its HTML), and the pages changed are listed in `output/site-changed.txt` for IndexNow;
  - schema.org data in JSON-LD: `Dataset` on the chart (with the CSV files of U62 as its downloads, the licence, the sources and the dates covered), `Legislation` for the amendments and the Rules, `GovernmentOrganization` for the ministries, and `BreadcrumbList` on every page under the chart.
- **U61a. For AI tools.** `llms.txt` at the root: a short description of the site and the data, and links to the ministry index, the data files, "About the data" and how to cite. Cheap; the text in the pages (U58) and the sitemap do more.
- **U62. The data, to download.** Under `/data/`, CC BY 4.0, linked from "About the data" with "How to cite":
  - `ministries.csv`: one row per unit: id, today's name, kind, sector, from, to, its line;
  - `names.csv`: one row per name a unit had, with its dates;
  - `sizes.csv`: one row per unit and date: the number of subjects;
  - `changes.csv`: one row per change: date, kind, the units before and after, the amendment, the Prime Minister;
  - `timeline.json`, as the page reads it.

  A release can be archived for a DOI.
- **U63. Address: `ministry-evolution.orgpedia.in`, on Cloudflare Pages.** The name was chosen so it sits by ministry.orgpedia.in (the ministers' tenures) without being mistaken for it; `aob` means nothing to most readers, and `ministries` would be too close to `ministry`. The site is hosted on **Cloudflare Pages**, where orgpedia.in's DNS is (since 29 November 2026; GitHub Pages was tried first and is not used):
  - a Cloudflare Pages project connected to `orgpedia/site.cabsec-aob`, branch `main`, with no build command and the root as its output: every push deploys the site;
  - the custom domain is set in the project, which makes its DNS record (proxied) and its certificate; no `CNAME` file;
  - `make site` writes Cloudflare's `_redirects` (`/amend/*` → `/amendment/:splat`, 301) and `_headers` (longer caching for the page images, previews and photos, U72), and the repository's README;
  - `make deploy` commits and pushes the site repository; `make deploy-direct` uploads it with `wrangler` instead, without git (`CF_PROJECT`, the project's name, is `site-cabsec-aob` unless set);
  - GitHub holds only the repository (and runs its check, U79); GitHub Pages is not used. Every page names `https://ministry-evolution.orgpedia.in/` as its canonical address.

  The site is linked from orgpedia.in and ministry.orgpedia.in, and its ministry pages may later link to the ministers who held them.
- **U63a. Page addresses** are words, and are fixed before the site is indexed: `/ministry/<name>/`, `/amendment/<n>/` (renamed from `/amend/`), `/rules/<n>/`, `/pm/<term>/`.
- **U64. Fast and accessible.** Page images load as they come into view; each image has alt text naming the document and page; a viewer who asks for reduced motion gets the Full run without the jelly and the zooms. The rest is §9d.
- **U75. Microsoft Clarity** (project `zjomnmlpd1`) on every page: heatmaps, recordings and traffic, with its sources.
  - It loads only on `ministry-evolution.orgpedia.in`, and not in a frame, so local tests, the video and the chart embedded in a ministry page are not counted.
  - It loads on the visitor's first interaction (a click, tap, key, pointer move, wheel, or scrolling the page; not the Changes list scrolling itself), or after 10 seconds. Loaded at once, it took about 520 ms of the 590 ms blocking time in Lighthouse (30 November 2026), recording the page as the chart started, and set the third-party cookies that lowered Best practices. Tags and events sent before it loads wait in its queue. A visitor who leaves within 10 seconds without touching the page is not in Clarity; **Cloudflare Web Analytics** (the project's own cookie-free beacon, kept on) counts every visit, bounces included. Clarity's cookies are turned off in its settings.
  - Custom tags on the chart: the view (Story, Full), the term, the ministry followed.
  - Custom events: play, seek, a term chosen, follow, a cell's card opened, the links to an amendment, a Rules page and a history, a search, and a script error (with its message), so a broken page shows in the dashboard.
  - Masking in Clarity's settings stays at "Balanced" (the search box is masked). The About page's privacy line names no product (orgpedia.in's Disclaimer is left as it is): "This site uses a tool that records how its pages are used (pages visited, clicks and scrolling), to improve it; it does not collect names or what is typed."
- **U76. Search engines told.** orgpedia.in is verified in Google Search Console and Bing Webmaster Tools as a domain (a DNS TXT record, which covers every subdomain), and the sitemap is submitted to both. Bing also feeds Copilot and ChatGPT's search. On each update (U80), the build pings IndexNow (Bing, Yandex) with the pages changed (a key file at the root).
- **U77. Twitter and X cards.** `twitter:card` is `summary_large_image`, with the 1200 × 630 image of U60, its alt text (`twitter:image:alt`) and orgpedia's account as `twitter:site`. LinkedIn and WhatsApp read the Open Graph tags of U60. Checked in LinkedIn's Post Inspector, which also clears LinkedIn's cached preview.
- **U78. Where visitors come from.** Every link posted (the launch posts, the videos' text, orgpedia.in, ministry.orgpedia.in) carries `utm_source` (linkedin, x, orgpedia, ministry) and `utm_campaign` (launch), which Clarity reports. The video's end card shows the address.
- **U79a. A page for a missing address.** `404.html` at the root, which Cloudflare Pages serves for any address it does not have, in orgpedia's style, not the host's plain page:
  - It is served at any depth (`/ministry/no-such/`, `/rules/999/x`). Its links stay relative: a line of script at the top works out how deep the address is and sets the page's `<base>` to the site's root (`../../`).
  - It reads the address asked for and helps:
    - an old address it knows goes on by itself (`/amend/106/` → `/amendment/106/`, done first by Cloudflare's `_redirects`; a former ministry name → its page);
    - `/ministry/<words>/`: the ministries whose names, at any time, are closest to the words ("Did you mean Ministry of Education?");
    - `/amendment/<n>/` or `/rules/<n>/` past the last one: the latest, and the range there is;
    - otherwise: a search box over every ministry's names (as U37), and links to the chart, the ministry index, the latest Rules and the About page.
  - "Report this broken link": a GitHub issue with the address filled in.
  - It sends a "404" event with the address to the tracking tool (U75), so broken links coming from other sites show up; it tells search engines not to index it.
- **U79. Reliable.**
  - A favicon, an Apple touch icon and a small web manifest (orgpedia's mark).
  - "Data as of 26 November 2026 · amendment #386" under the chart and in "About the data", from the build.
  - No script from another site but Clarity's; the page works if it is blocked.
  - In the site repository, a GitHub Action on every push: the link check (every internal link and anchor) and Lighthouse on the four pages of U74, failing the push if a link breaks.
- **U82. An update, step by step.** Add the new PDF; run the data makefiles; then here: `make timeline`; `make images` (the poster and the previews; needs Playwright's Chrome); `make page-images`; `make site` (the pages, the data, the sitemap, the feed, the 404 page); `make linkcheck`; `make video` if the videos should end at the new amendment; `make deploy` (commit and push the site; Cloudflare Pages publishes it in a minute or two); once it is live, `make indexnow`. The GitHub Action checks every push.
- **U80. Updates.** The Rules are amended at no fixed interval. When a new document appears, its PDF is added and the makefiles are run again; that is an update. `feed.xml` (Atom): one entry per amendment added since the launch, with its changes and links, so followers and aggregators see each update; the sitemap's dates and "Data as of" change with it.
- **U81. An About page** (`/about/`): what the site is, the sources and how the data was read, the data and the updates feed, pictures for the press (the videos on request), how to report an error, and the privacy line. Linked from the footer of every page (the header stays slim, §4).
- **U65. Later:** a Hindi version (`/hi/…`, the data has the Hindi names), an embed of one term or one ministry for other sites, and the launch posts (a video per Prime Minister).

## 9d. Speed and accessibility

Chrome's Lighthouse check of the chart (25 November 2026, mobile, before the slim header): Performance 36, Accessibility 87, Best practices 100, SEO 91. Nearly all of Performance is one 10-second task at the start: the player simulates the whole run (about 14,000 steps) and keeps a snapshot every second before drawing anything (largest paint 7.8 s, blocking time 11.1 s); it does it again on a change of view or term.

- **U68. Faster physics; no snapshots made at build time.** The physics skips a pair of cells further apart than their reach before working out the distance: the same result to the last digit, 2.2 times faster (the whole Story run 0.75 s on a laptop, from 2 s). Snapshots made at build time were measured and dropped (26 November 2026): about 1.4 MB for the Story and 0.7 MB for the Full run as sent, which on mobile data takes about as long as simulating them.
- **U69. Simulating as it plays.** The player draws the first frame at once and simulates the run ahead in slices, keeping a snapshot every second: each frame, with what is left of about 35 ms after drawing it (12 ms when paused), and in the browser's idle time. A jump past what is simulated simulates up to it. On a phone-speed CPU (Lighthouse's 4× slowdown) the chart shows in about 0.3 s, plays at once, and can jump anywhere after about 20 s; the blocking time is about 0.9 s (it was 11 s), most of it the browser painting the soft cells.
- **U70. What is ready.** The scrubber shades, lighter than the played part, how far it can jump at once (as a video player shows what is loaded). The "working…" chip shows only if a seek takes more than half a second. No loading screen.
- **U71. The poster.** `make images` (`cells/images.py`, headless Chrome) saves the 1947 cells as they stand once popped in (t = 2.6 s, the cells only, without the year or the In office strip), `img/poster.webp` (1500 × 900, 27 KB) and `img/poster-750.webp` (750 × 450, 12 KB), chosen by the browser through `srcset` (a phone takes the small one). It sits in the stage, with its width and height, until the engine draws, then fades as the 1947 cells pop in over it; the live year and office-holders draw on top. Only the whole run shows it: a term, a ministry followed or a jump removes it.
- **U72. Small things.** The office-holders' photos resized to 200 px on the short side (1.1 MB in all to 262 KB, none over 12 KB); the originals are kept in `src/people-originals/`. Dates are formatted without `toLocaleDateString` (277 ms of the start on a slow phone). Nothing reads the page's layout while building it: the stage's and the scrubber's widths come from a ResizeObserver. The chart's SVG has its viewBox and every image its width and height (no layout shift). `engine.js` is not minified (15 KB to save). The "cache lifetime" warning came from the local test server; on Cloudflare, `_headers` keeps the page images a month and the previews and photos a week.
- **U73. Accessibility.**
  - Small text passes 4.5:1: the dates in the highlighted change and term, the faded terms (dashed, not transparent), the count under the year, grey text on the grey page of the document pages, the link marks. The big year is decorative (`aria-hidden`); a screen reader hears it with the count.
  - Every control has a name for a screen reader: the scrubber ("Timeline"), the speed, the kinds.
  - Tap targets at least 24 px: the amendment, change and history links in the Changes list and on the ministry pages, the footer's links, the Rules pages' "by" marks. (The boxes over a page image stay the size of the words they mark.)
  - The same checks on the amendment, Rules and ministry pages.
- **U74. The bar.** Lighthouse, mobile, on the chart, one amendment page, one Rules page and one ministry page: Performance at least 85, Accessibility at least 95, Best practices and SEO 100.
- **U58a. Text on the chart page.** Since the chart is drawn by script, the page carries a short summary in its HTML (in "About the data"): what it shows, 17 ministries in 1947 and 53 in 2026, the number of changes and amendments, and links to the ministry index and the data. It does not change the layout.

## 10. Technology

| Part | Technology |
|---|---|
| Data, timeline | Python, in this folder's build |
| Engine | Plain JavaScript (`ui/engine.js`), no build step: fixed-step physics, seeded randomness, the timeline clock, snapshots (U68) |
| Cells | SVG with a goo filter (blur and threshold) |
| Labels, captions, controls | SVG labels; HTML and CSS for captions and controls, in the video too (U16) |
| Video frames | Python and Playwright (`cells/video.py`) drive headless Chrome; the page exposes `renderAt(t)`, stepped 30 times a second at the cut's speed |
| Encoding | ffmpeg: frames (JPEG, piped) to MP4 |
| Sound | Web Audio on the page; none in the video yet |

- **U32.** `make video` renders both cuts and their `.srt` files from the site (`make site` first), with no hand steps: `output/video/ministries-1947-2026-x.mp4` (2×) and `…-linkedin.mp4` (1.5×), about 6–8 minutes each.

## 11. Checks before sharing

- **U33.** Every event in `cells-2004.json` appears in the event list and plays in the Full run.
- **U34.** At every year's end, each cell's size equals the frame's size.
- **U35.** The X cut is under 2:20; both cuts are 1080 × 1350, play on a phone with the sound off, and every caption stays on screen long enough to read (about 3 words a second).
- **U36.** No label overlaps another in the focus of a salient event.
- **U36a.** After the changes of §9c–9d: every internal link and anchor resolves (the link check), the JSON-LD passes Google's Rich Results test, and the previews show right in LinkedIn's Post Inspector and on X.

## 12. Later

- Event sounds in the video (§5).
- Remaining from §9c: term pages (`/pm/<term>/`, U59), a Hindi version, embeds (U65).

## 13. Open

- Review of the drafts in `cells-names.yml`: the sectors of the 77 units, the short names, and the 16 salient events and their captions.
- The Presidents' term dates in `src/people.json` (the official page gives names only).
- The photos for the "In office" circles (§8): `src/people.json` names each file (`ui/people/<name>.jpg`); a circle shows initials until its file is there.

## 14. Plan: speed, accessibility and publishing

Agreed 25 November 2026; carried out 26 November 2026 (each step ended with the link check: 1,036 pages, about 400,000 links, none broken).

1. **Addresses (U63a).** Done: `/amendment/<n>/`; the old `/amend/` pages removed, and the 404 page sends old links on.
2. **Speed (U68–U72).** Done, without build-time snapshots (U68): faster physics, simulating as it plays, the scrubber's shading, the poster, the photos, the layout reads.
3. **Accessibility (U73).** Done on the chart and the document pages (checked by a contrast and target script; no Lighthouse here).
4. **Text and descriptions (U58a, U60a).** Done: the chart's summary and "Data as of", filled in by the build; a description of about 150 characters on every page.
5. **Previews (U60, U77).** Done: `make images` writes the chart's, the documents' and 179 ministries' previews (10 MB); Open Graph and X card tags on every page, with `twitter:site` `@orgpedia_in` (`TWITTER` in `cells/site.py`).
6. **Data (U62).** Done: `data/` with four CSV files, how to cite.
7. **Search and AI (U61, U61a).** Done: `sitemap.xml` (956 pages), `robots.txt`, canonical addresses, JSON-LD (Dataset, Legislation, GovernmentOrganization, BreadcrumbList), `llms.txt`.
8. **Address (U63).** Done: the site is live on **Cloudflare Pages** at `ministry-evolution.orgpedia.in`, deployed from `orgpedia/site.cabsec-aob` (first pushed 30 November 2026); `_redirects`, `_headers`, the README and `make deploy`. GitHub Pages is not used. By Mukund: links from orgpedia.in and ministry.orgpedia.in.
9. **Tracking and reliability (U75–U82).** Done: Clarity's tags and events, the 404 page, icons and manifest, `feed.xml`, the About page, the IndexNow key and `make indexnow`, the GitHub Action (`.github/workflows/check.yml`). By Mukund: Search Console and Bing Webmaster Tools (the DNS TXT record), Clarity's masking setting. (The X account, `@orgpedia_in`, is set.)
10. **Check (U74, U36a).** Lighthouse to run again in Chrome on the four pages (and by the GitHub Action after the push); Rich Results test and LinkedIn's Post Inspector once the site is live; the videos rendered again (the count under the year is a little darker). Both repositories committed and pushed (30 November 2026).
