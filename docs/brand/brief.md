# Brand brief: Lector

Filled by /brand-create step 1. Field meanings: `brand-core/references/declaration.md`. Mark any value the user did not give as `assumed`.

## Narrative

Lector is a Claude Code plugin that reads Claude's replies out loud, with a local voice that runs on the user's Mac. It follows along in the transcript, with a moving cursor and a highlighted sentence. A lector was the person a cigar factory hired to read to the workers while they worked. It should feel calm, warm and a little literary, not techy or loud. It lives in a terminal, so the mark must read at very small sizes and work on a dark background. Colours should work in a dark terminal, with a cyan accent.

## Essence

- Essence: Lector reads Claude Code's replies aloud, in a natural local voice, so a developer can listen while the text is followed on screen.
- Tension: a developer who must read long replies has to keep their eyes on the screen; Lector lets them listen, and the cursor keeps their place when they look back.
- Tone evidence: calm: "calm"; warm: "warm"; literary: "a little literary" and the cigar-factory reader; quiet: "not techy or loud".

## Declaration

```text
name: Lector
concept: A friendly open book with a face, mouth wide open, reading aloud: the voice of the reader in your terminal.
audience: Developers who use Claude Code in a terminal, who see it first as a repo icon, a README header and a small row label.
tone: fun, cool, bold, human, a little literary
avoid: speaker and sound-wave icons, headphones, a microphone, a play triangle, plain or literal object icons (a bare page, a bare stand), tobacco imagery, robot or circuit styling, gradients, neon glow
archetype: none
metaphor: a chunky open book with a face and an open mouth reading aloud (shortlist: brief.md#shortlist, row 17)
wordmark-font: Bricolage Grotesque Version 1.001, licence OFL-1.1, read at ofl/bricolagegrotesque/OFL.txt in google/fonts on 2026-12-16
palette: cyan #5FD7FF mark; cream #FFE8B0 mark; coral #FF8A5B mark; ink #1D1F2B background; ink #1D1F2B mark; paper #F2EFE6 text
pair-cue: coral appears only as the tongue inside the dark mouth and never beside cyan, so a shape tells them apart; text colours never rely on coral
min-size: 16px
grid-unit: 8
tools: renderer resvg 0.51.0; optimiser none; text brdtext; hosted engine none
scope: B
story-status: assumed
jurisdiction: open source on GitHub, worldwide; legal notes cover the US only
positioning: for developers who read Claude Code replies in a terminal, Lector is a plugin that reads each reply aloud and follows along; unlike a separate text-to-speech app, it runs locally and highlights the sentence being read in the transcript
own-word: aloud
assets: the open-mouthed book face (a merged cyan cover with cream pages and a dark face); cyan #5FD7FF as the lead colour
category-colours: terminal green #33CC66 break: reads as a raw console, not a friendly voice; microphone red #E5484D break: tied to recording and alarm, not reading; neutral grey #8A8F98 break: the category default, and this brand is meant to be lively; speech blue #2F6FDB follow: the common blue for voice tools, in a lighter cyan-leaning shade
```

Assumed: audience, avoid, palette, min-size, grid-unit, jurisdiction, positioning and own-word (both asked on the page; the suggestions stand until answered).

## Shortlist

Clichés in this category: a loudspeaker with sound waves; headphones; a microphone or play triangle.

| # | One-liner | Literal or abstract | Score (0-12) | Chosen |
|---|---|---|---|---|
| 1 | A page of text lines with one line lit in the accent and a small cursor caret at its start | literal | 11 | yes (r1-a) |
| 2 | A slanted reading lectern with a short caret above it, the stand where a reader reads aloud | literal | 10 | yes (r1-b) |
| 3 | A cigar with one thin curl of smoke that bends into a text caret | literal | 9 | yes (r1-c) |
| 4 | An open book whose pages fan out into three sound arcs | literal | 6 | |
| 5 | A bookmark ribbon whose tail curves into one sound arc | literal | 7 | |
| 6 | A letter L built from a text caret, one bar and one short foot | abstract | 7 | |
| 7 | A quotation mark whose tail is a text caret | abstract | 7 | |
| 8 | A cigar band (a ring) with a small cursor notch in it | literal | 6 | |
| 9 | Concentric arcs radiating from a text caret, as a voice from a cursor | abstract | 5 | |
| 10 | A page corner folded into a right-pointing cursor | abstract | 6 | |
| 11 | A head in profile with the mouth open, the voice leaving as lines of text with one line lit | literal | 11 | yes (r2-a) |
| 12 | A bold figure in a flat cap holding an open book up to their face, eyes over the page: the factory reader | literal | 10 | yes (r2-b) |
| 13 | A chunky speech bubble shaped like an open book, its tail a text caret, shouting the page | abstract | 9 | yes (r2-c) |
| 14 | A mouth shouting a lit line of text, drawn as one big open "O" with a line coming out | abstract | 7 | |
| 15 | Cartoon head in profile, exaggerated features, mouth wide open, a coloured lit line of text leaving it (refine of r2-a, in colour) | literal | 10 | yes (r3-a) |
| 16 | A cartoon lector shouting, one fist up holding an open book, cyan-lit text bursting from the book | literal | 9 | yes (r3-b) |
| 17 | A mascot: a chunky open book with a face and an open mouth reading aloud | literal | 9 | yes (r3-c) |

Scoring (0-2 each: carries concept, distinct from clichés, 1-2 elements, survives 16 px; name test 0-4, counts double): #1 scores 2+2+2+2+3 = 11; #2 is 2+2+2+1+3 = 10; #3 is 2+2+1+1+3 = 9. Choice keeps three different ideas: text and cursor, a stand, the story of the cigar factory.

## Rounds

<!-- Filled at the checkpoint (/brand-create step 5), one entry per round after the first. The designers read it; the blind reviewer never does. -->

- r2: new context. Feedback: none of r1 works, they are too basic and literal; the user wants something fun and cool, such as a person reading or shouting. The tone changes from calm and quiet to fun, cool, bold and human. Builds on: none. Drawn: r2-a, r2-b, r2-c.
- r3: refine. Feedback: the user wants something colourful and cartoonish, not black and white. Builds on: r2-a (head), r2-b (character), r2-c (book). Colour is allowed in the concept: up to 4 flat colours, cyan #5FD7FF as the lead with warm tones beside it, on any background that works with the dark #1D1F2B. Each concept also needs a one-colour version (brd:CRF-01). Drawn: r3-a, r3-b, r3-c.

## Palette roles

| role | light | dark | ramp |
|---|---|---|---|
| brand | #067092 | #5FD7FF | cyan 600/300 |
| brand-2 | #D9582B | #FF8A5B | coral 600/400 |
| neutral | #5A6072 | #A9AEC0 | slate 600/300 |
| background | #F6F1E7 | #1D1F2B | paper 50/950 |
| text | #1D1F2B | #F2EFE6 | ink 950/50 |

## Rationale

- fun: a face with a wide open mouth, and one warm coral tongue as the single second hue, drawn in flat shapes with round corners.
- cool: cyan as the lead on an ink-dark ground, the colours of a dark terminal, with one strong lightness contrast between the cyan frame and the cream pages.
- bold: a heavy ExtraBold wordmark beside a mark with one thick merged cyan cover.
- human: eyes and an open mouth give the book a voice; the colours stay flat and warm.
- a little literary: Bricolage Grotesque is an editorial grotesque with a lively cut, and the mark is a book.
- palette: one brand hue (cyan) plus coral as `brand-2`, which carries the tongue (the voice) and nothing else; paper and ink neutrals tinted warm so the cream pages sit in the family. The cream is a page tone, not a role.
- type: Bricolage Grotesque only, ExtraBold, sentence case "Lector". An editorial grotesque with a lively cut matches the fun and literary tone words; no second family.

## Story

Lector is for developers who read Claude Code's replies in a terminal. Long replies keep their eyes on the screen, so Lector reads each one aloud in a local voice and follows along in the transcript.

The mark is a friendly open book with its mouth wide open, reading aloud. The name comes from the lector, the person a cigar factory hired to read to the workers while they worked. The book has one merged cyan cover, so its outline stays clear at small sizes, and it has a black one-colour version for places that allow only one.

Cyan leads on an ink-dark ground, the colours of a dark terminal, with a single coral tongue as the warm second hue. The name is set in Bricolage Grotesque ExtraBold, an editorial grotesque with a lively cut, to keep the tone fun, bold and a little literary.

## Waivers

<!-- Waives brd:<ID> for <file>: <reason>. Owner: <name>. Review by: <date>. -->
Waives brd:CAP-01 for mark.svg: four flat colours (cyan, cream, ink, coral) because the user asked for a colourful, cartoon mark in round 3. Owner: Josh Wright. Review by: 2027-06-16.
Waives brd:CAP-01 for mark-reversed.svg: four flat colours (cyan, cream, ink, coral) because the user asked for a colourful, cartoon mark in round 3. Owner: Josh Wright. Review by: 2027-06-16.
Waives brd:CAP-01 for lockup-horizontal.svg: the mark's four flat colours plus the wordmark colour, from the round 3 colour request. Owner: Josh Wright. Review by: 2027-06-16.
Waives brd:CAP-01 for lockup-horizontal-reversed.svg: the mark's four flat colours plus the wordmark colour, from the round 3 colour request. Owner: Josh Wright. Review by: 2027-06-16.
Waives brd:CAP-01 for lockup-stacked.svg: the mark's four flat colours plus the wordmark colour, from the round 3 colour request. Owner: Josh Wright. Review by: 2027-06-16.
Waives brd:CAP-01 for lockup-stacked-reversed.svg: the mark's four flat colours plus the wordmark colour, from the round 3 colour request. Owner: Josh Wright. Review by: 2027-06-16.
Waives brd:CAP-01 for lockup-horizontal-reversed-tile.svg: the mark's four flat colours plus the wordmark colour, from the round 3 colour request. Owner: Josh Wright. Review by: 2027-06-16.
