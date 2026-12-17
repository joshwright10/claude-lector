# Lector: brand sheet

First-draft identity made with brand-studio on 2026-12-16. A strong draft, not a professional identity; review it with a designer before wide use.

## Story

Draft note: the story is a draft until the user confirms it (`story-status: assumed`).

Lector is for developers who read Claude Code's replies in a terminal. Long replies keep their eyes on the screen, so Lector reads each one aloud in a local voice and follows along in the transcript.

The mark is a friendly open book with its mouth wide open, reading aloud. The name comes from the lector, the person a cigar factory hired to read to the workers while they worked. The book has one merged cyan cover, so its outline stays clear at small sizes, and it has a black one-colour version for places that allow only one.

Cyan leads on an ink-dark ground, the colours of a dark terminal, with a single coral tongue as the warm second hue. The name is set in Bricolage Grotesque ExtraBold, an editorial grotesque with a lively cut, to keep the tone fun, bold and a little literary.

## Concept

A friendly open book with a face, mouth wide open, reading aloud: the voice of the reader in your terminal. The cover is one merged cyan shape, with the cream pages, eyes, mouth and tongue as separate layers on top, so nothing is loose at small sizes; the open mouth and the tongue give it a voice.

## Positioning

- Statement: for developers who read Claude Code replies in a terminal, Lector is a plugin that reads each reply aloud and follows along; unlike a separate text-to-speech app, it runs locally and highlights the sentence being read in the transcript (brd:POS-01)
- Word to own: aloud
- Distinctive assets: the open-mouthed book face (a merged cyan cover with cream pages and a dark face); cyan #5FD7FF as the lead colour; keep them unchanged in every file and every use (brd:POS-03)
- Category colours (brd:PAL-07): terminal green #33CC66, break (reads as a raw console, not a friendly voice); microphone red #E5484D, break (tied to recording and alarm, not reading); neutral grey #8A8F98, break (the category default, and this brand is meant to be lively); speech blue #2F6FDB, follow (the common blue for voice tools, in a lighter cyan-leaning shade). Assumed, not checked against competitors.

## Files

| File | Use |
|---|---|
| `mark.svg` | Master, flat colours |
| `mark-mono.svg` | One colour |
| `mark-reversed.svg` | On dark backgrounds |
| `wordmark.svg` | Outlined name |
| `lockup-horizontal.svg` | Mark and name side by side |
| `lockup-stacked.svg` | Mark above name |
| `*-reversed.svg` | Wordmark and lockups for dark backgrounds |
| `lockup-horizontal-reversed-tile.svg` | Preview of the reversed lockup on the dark ink background |

## Downloads (brd:CTR-06)

- Everything in one file: `exports/lector-brand-assets.zip`
- Vector: `exports/svg/` (one SVG per file above)
- Raster: `exports/png/`, each file at 16, 32, 48, 64, 128, 256, 512 and 1024 px
- Applications: `applications.html` shows the kit in a phone app, a browser tab, an app icon, a web page, a dark card, a slide and a flyer, with every colour pair measured (23 of 23 clear their floor)
- Transparency: every PNG has a transparent background, so it sits on any colour; only tiles (`*-tile*`) carry their own background. Use the reversed files on dark backgrounds.

## Palette

| Name | Hex | Role | Contrast against background (brd:EVD-02) |
|---|---|---|---|
| cyan | #5FD7FF | mark | 9.86:1 on ink, 1.47:1 on light background #F6F1E7 |
| cream | #FFE8B0 | mark (pages) | 13.58:1 on ink, 1.07:1 on light background #F6F1E7 |
| coral | #FF8A5B | mark (tongue) | 7.04:1 on ink, 2.06:1 on light background #F6F1E7 |
| ink | #1D1F2B | background, mark (eyes and mouth), text on light | 14.54:1 on light background #F6F1E7 |
| paper | #F2EFE6 | text on dark | 14.23:1 on ink (#F6F1E7 is the light background in the roles table) |

The cream pages and the cyan frame have very low contrast against a light page. The full-colour mark is made for dark grounds; on light ones use a dark tile or the mono file (see Misuse).

### Palette roles

| Role | Light | Dark | Ramp | Contrast on background, light / dark (brd:EVD-02) |
|---|---|---|---|---|
| brand | #067092 | #5FD7FF | cyan 600/300 | 4.99 / 9.86 |
| brand-2 | #D9582B | #FF8A5B | coral 600/400 | 3.47 / 7.04 |
| neutral | #5A6072 | #A9AEC0 | slate 600/300 | 5.57 / 7.41 |
| background | #F6F1E7 | #1D1F2B | paper 50/950 | n/a |
| text | #1D1F2B | #F2EFE6 | ink 950/50 | 14.54 / 14.23 |

Light backgrounds are #F6F1E7 and dark ones #1D1F2B. Ratios are my own calculation with the WCAG formula. `brand-2` on light is 3.47:1, below 4.5:1, so use it for large shapes only, never for small text.

Colour-blind check (brd:EVD-03, brd:EVD-04): pairs that must be told apart.

| Pair | Contrast between them | Deutan | Protan | Tritan (review) |
|---|---|---|---|---|
| brand and brand-2, light | 1.44:1 | not reported by the script | not reported by the script | not run |
| brand and brand-2, dark | 1.40:1 | not reported by the script | not reported by the script | not run |

The two are close in lightness, so a cue tells them apart: coral appears only as the tongue inside the dark mouth and never beside cyan, so a shape tells them apart (brd:EVD-03, pass by the declared cue). The script reported no brd:EVD-04 failure; I did not read its distances, so treat the colour-blind result as `review`.

Why this palette: one brand hue (cyan) plus coral as `brand-2`, which carries the tongue (the voice) and nothing else; paper and ink neutrals tinted warm so the cream pages sit in the family. The cream is a page tone, not a role.

## Typography

Bricolage Grotesque Version 1.001, SIL OFL 1.1, licence read at `ofl/bricolagegrotesque/OFL.txt` in google/fonts on 2026-12-16. The wordmark is outlined; the font is not needed to display it.

- Families: one, Bricolage Grotesque ExtraBold (weight 800), sentence case "Lector" (brd:TYP-05)
- Text sizes: none stated (brd:TYP-06)
- Why this type: an editorial grotesque with a lively cut matches the fun and literary tone words; no second family. Bold: a heavy ExtraBold wordmark beside a thick mark with one merged cover.

## Clear space and minimum size

- Clear space: the height of one eye (48 units of the 256 mark grid, about a fifth of the mark's height) on every side.
- Minimum size: mark 16 px (the book, eyes and mouth stay readable; the shine dots and tongue blur); horizontal lockup 96 px wide; stacked lockup 64 px wide. The lockup sizes are my estimate from the renders, not a tested limit.

## Misuse

- Do not stretch, rotate, recolour outside the palette, add effects or outline the mark.
- Do not set the name in live text in place of the wordmark.
- Do not place the full-colour mark on a light background: its cyan frame is 1.47:1 and the cream pages 1.07:1 against the light background #F6F1E7. Use `mark-mono.svg`, or put the mark on a dark tile.
- Do not use the full-colour mark on a mid-tone background that fails the contrast table.

## Evidence

Checks run: brdcheck 0.1.0, brdrender 0.1.0 with resvg 0.51.0, brdtext 0.1.0 with fontTools and uharfbuzz, brdinuse 0.1.0. Judgment only for: the colour-blind distances (not read), the clear-space and lockup minimum sizes, and the category colours. Latest review: `review.md`, verdict below in that file.

## Legal notes (brd:LGL-01)

Warnings only, not legal advice. These notes cover the United States only; other jurisdictions were not researched. Sources and recheck dates: `brand-core/references/legal.md` in the brand-studio plugin.

- **Copyright.** This identity was drafted with an AI model. In the US, the Copyright Office's view is that prompts alone do not make a person the author of the output; human selection, arrangement and changes may be protectable. The mark as drawn may not be protected by copyright. (US Copyright Office report on copyrightability, January 2025, and the Supreme Court's refusal to hear Thaler v. Perlmutter, March 2026; checked 2026-11-18, recheck 2027-03-01.)
- **Trademark.** Nobody has checked whether this mark or name is clear to use or register. That is your job before you rely on it: search the USPTO trademark records, including its image search (a beta), and get a professional clearance search before filing. (USPTO image search beta, April 2026; checked 2026-11-18, recheck 2027-04-01.)
- **Fonts.** Bricolage Grotesque, OFL 1.1. OFL fonts may be used in logos; check the family's own licence file. (OFL FAQ 1.1-update8; checked 2026-11-18, recheck 2027-05-01.)
- **Generators.** No hosted image or vector generator was used.
- **Resemblance.** The mark resembles generic cartoon book mascots, and in black the spine notch and eyes can read loosely as glasses. Earlier rounds resembled text-align icons, talking-head icons and a cigarette pictogram; those were not chosen. Run the searches above (brd:LGL-02).

## Provenance (brd:LGL-04)

- Narrative and brief: written by the user (the narrative) and the assistant (the brief), 2026-12-16
- Chosen concept: r3-c, picked by the user on 2026-12-16, after 3 rounds
- Human changes after the pick: the user chose the direction in feedback (round 2: "fun and cool, like a person reading, or shouting"; round 3: colourful and cartoonish). Wordmark font, palette roles and lockups were chosen by the assistant. No hand edits to the mark by the user.
