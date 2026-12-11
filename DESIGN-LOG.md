# DESIGN-LOG: World Cities

Run: DADA Full, lean cost, Adaptive mode (a public data site; approachability matters). Run type Full: the repo had data only, no site.

## Traversal Plan
- Tooling: no graph tool used (Mermaid text only); panel run with sub-agents, one per seat, verdicts filed to a panel directory; measurement by Playwright and `check_floor.py`; `pick_panel.py` and the ledger scripts were not run (the dada repository is not the working copy here).
- Seed (labels not verified against `anchor-graph.md`; see Skipped): not recorded in this log. The Frontier was kept informally.
- Pages (multi-page): Home (splash), Browse (data browser), Atlas, Names, About, 404.
- Palette source: city lamps seen from orbit on the night side (HPS sodium, mercury/LED blue, low-pressure orange, metal halide, magenta fluorescent, cool white). One hue per continent. Night ground #0a0e1a: contrast 6.3 to 10.7, min pairwise dE76 33.8. Paper twins on #f4efe3: 4.6 to 6.4, min dE 35.1. Zones: night hero and Names, paper Browse/About, per-continent wash on Atlas. Continent always also written as text.
- Signature figure: treemap, tile area = listed cities, one dot = 40 cities, computed at build time. Separate tall version for phones.

## Decision Records (condensed)
- M1 (BREAK): Landing is the data itself as a treemap with topic tiles (Browse 34,267; Atlas 244; Names ×10; About CC BY) beside it, not a headline. Rejected: a hero of six cards; a single-country chart. Cost: 205 KB index.html (two inline SVGs).
- M2 (KEEP): Browser state lives in the URL hash, so a tile or chip deep-links (`browse#country=India`).
- M3 (BREAK): no coordinates in the data, so no map; the treemap is the honest spatial form.

## Panel R1 (WHOLE, lean: Haiku-class seats, three seats: Krug, Debord, Mace)
| Critic | Verdict | Findings |
| Krug | OBJECT | F1 "Splash" label; F2 inert small tiles on phone; F3 Region disabled without reason; F4 legend wording |
| Debord | OBJECT | F1 "The world, lit." overclaims; F2 entries not a census; F3 Oceania sliver; F4 continents are editorial; F5 dots redundant |
| Mace | OBJECT | F1 small phone tiles unreachable; F2 label size; F3 dots announced; F4 244 tab stops; F5 live region / focus |

#### Resolutions, round R1
| Mace: phone tiles unreachable | ADAPT: key links to Atlas on desktop; on phone the Atlas tile sits below the figure (link hidden to keep the first screen) |
| Mace: label size 9-10px | OVERRULE (premise refuted: measured no text under 12px at 360/390/430, check_floor tiny.n=0) |
| Mace: dots announced | ADAPT: dots in aria-hidden group |
| Mace: 244 tab stops | ADAPT: tiles under 50px tabindex=-1 |
| Mace: aria-live / focus | OVERRULE live region (premise refuted: #sum has aria-live=polite); ADAPT focus moves to first new row |
| Krug: nav label "Splash" | ADAPT: renamed Home |
| Krug: small tiles inert on phone | OVERRULE (premise partly refuted: tiles under 50px cannot meet 44px targets; chips above cover every continent; the key sentence says select a country) |
| Krug: Region disabled, no reason | ADAPT: label reads "Region (choose a country first)" |
| Krug: legend wording | ADAPT: one plain sentence |
| Debord: "The world, lit." | ADAPT: headline now "Drawn from the list." |
| Debord: entries not population | ADAPT: key says "Area = listed cities, not population" |
| Debord: Oceania sliver | DEFERRED: chip carries name and count; an outside callout is open |
| Debord: continents editorial | ADAPT: About page says editorial choice |
| Debord: dots redundant | OVERRULE: dots make tiny countries countable and carry the lamp metaphor; legend says what they are |

## Measurements (after the last edit)
- First screen: treemap bottom edge y=640 (fold 800) at 1280x800; at 375x812 treemap bottom 596, topic tiles bottom 796 (fold 812). No sideways scroll. No console errors.
- Mobile Floor: `check_floor.py --web site` 12/12 at 360, 390, 430.
- `_src/check.py`: Shadw/Vercel files, figures against the CSV, links, palette: ok.

## Frontier / Open
- Oceania callout (DEFERRED). Keyboard and screen-reader behaviour untested (Mace asked for it). Fixes after R1 were measured, not re-judged. S2/S3 not shown: no second WHOLE round after the fixes. No OS dark theme. Phone touch behaviour of the browser was measured, not hand-tested on a phone.

## Double loop
The panel judged claims better than layout; adding a Cairo measurement seat would have caught the 42px tile earlier than the floor script did. Amendment: seat Cairo at R0 for any data landing.
