# Review

## Round r1 (blind reviewer, concept.svg files only)

Verdicts: A pass with findings. B fail. C pass with findings (name-test problem).

brdcheck: 0 MUST or SHOULD fails. brdrender ran with resvg; the reviewer read the 16 px, mono-inverted, mirror, rot90 and display renders.

### Name test (brd:CNC-03, renders alone)

- A: (1) a paragraph or ragged text block, (2) an "align left" or menu icon, (3) a page with a margin or bookmark bar. Points to the world of text and reading: yes.
- B: (1) a satellite dish, (2) a lectern or reading stand, (3) a ramp, slide or scale. Partly: the lectern reading is weak, the dish reading dominates.
- C: (1) a cigarette with smoke, (2) a pipe, (3) a cable or hose plugged in. No: not a reading mark.

### Per concept

- A: strongest at 16 px, every bar stays separate. Holds in one colour and reversed. rot90 turns it into a bar chart. Generic, close to the stock text-align icon (brd:CRF-04, brd:LGL-02). brd:CRF-01, brd:CRF-02: pass.
- B: fails brd:CRF-02 and brd:CAP-02 at 16 px: the detached caret and the notch merge into a smudge. brd:CRF-04: the parts do not hold together. Fix suggested: cut the caret and the notch and merge into one silhouette.
- C: the 16 px silhouette reads as a cigarette (brd:CNC-03 fail on meaning, brd:CRF-04). The smoke stroke thins to about 1 px at 16 px (brd:CAP-02, review). The detached filter block reads as a break.

### Legal (brd:LGL-02, warning only)

A resembles the common text-align and menu icons. C resembles a generic cigarette pictogram. Nothing here says a mark is clear or registrable. Run the searches in brand-core/references/legal.md before any use.

Note: the MUST failures on B were not sent back to the designer for the one edit round; they go to the checkpoint with the failures shown.

## Round r2 (blind reviewer, concept.svg files only)

Verdict: pass with findings for a, b and c. No MUST failures. brdcheck: 0 MUST and 0 SHOULD failures.

### Name test (brd:CNC-03, renders alone)

- a: (1) a person speaking or talking, (2) a Pac-Man-like head, (3) speech or voice. Match to the reading world: partly.
- b: (1) a sneaky character peeking over a wall or sign, (2) a cartoon spy or burglar in a cap, (3) a protester or kid with a placard. Match: no.
- c: (1) an open book, (2) a storybook with a speech tail, (3) a comic or reading app. Match: yes, clearest of the three, but generic.

### Should fix

- c, brd:CRF-04: lumpy top corners and lower page edge; the burst bars and tail bar are detached, so four or five loose parts.
- c, brd:CRF-02: collapses to a blob at 16 px; text lines and tail are gone. Fails first.
- b, brd:CRF-02: at 16 px a cap-and-face blob; reads as an illustration more than a mark.
- a, brd:CRF-02: at 16 px the bars and eye cut-out merge into noise; the head silhouette holds.

### 16 px and one colour

a survives as a head silhouette. b survives as a face blob. c fails first. All three hold in one colour and reversed (brd:CRF-01).

### Legal (brd:LGL-02, warning only)

a is close to common "talking head" icons, b to generic cartoon peeker or spy characters, c to common open-book and speech-bubble icons. Nothing is cleared. Run the searches in brand-core/references/legal.md.

Caveat: the reviewer saw the project folder name in the file path, so the name test may not be fully blind this round.

## Round r3 (blind reviewer, colour concept.svg files only, also judged on dark #1D1F2B)

Verdict: pass with findings. No MUST failures. All three use 4 flat colours (brd:CAP-01), allowed this round by the brief.

### Name test (brd:CNC-03, renders alone)

- a: (1) a talking head or parrot, (2) "Speak" or "Voice", (3) a text-to-speech or dictation app. Reads as speaking, not reading. Partly.
- b: (1) "Book club" or "Shout", (2) a kid with a cap raising a book in triumph, (3) a loud story app. Partly.
- c: (1) "Storybook" or "Bookie", (2) a friendly book mascot, (3) a kids' reader. Reads as book and reader at once. Yes.

### Should fix

- a, dark use (brd:CRF-01): eye and mouth are #1D1F2B, the terminal colour, so they vanish into holes; the mouth becomes a notch and the tongue floats. Fix: a lighter ink or an outline.
- b, dark use (brd:CRF-01): the cap is #1D1F2B and disappears on dark. Fix: another cap colour.
- a and b, brd:CRF-02: unreadable blobs at 16 px; only colour mass survives.
- c, brd:CRF-02: least bad at 16 px (cyan frame and cream block). Strongest on dark, because the cream page holds the dark ink.
- b, brd:CRF-04: too many parts (book, burst, arm, fist, head). a has about 8.
- b, brd:CRF-03: 4 near-angle segments, snap them.

### One colour

A threshold mono render drops a and b to fragments. c collapses to the face only, but stays fine. The reviewer judged concept.svg only, not mono.svg; the designers' own mono files passed their CRF-01 checks.

### Legal (brd:LGL-02, warning only)

c resembles generic cartoon book mascots. a's crest may suggest existing bird mascots. No search done; nothing is cleared.

## Final kit review (whole brand folder, exports checked)

Verdict: pass with findings. No MUST failures. brdcheck: 0 MUST and 0 SHOULD failures, 7 CAP-01 waivers (all in brief.md, owner and review date present). brd:CTR-06 pass: 10 SVGs byte-identical to their exports, 80 PNGs (8 sizes x 10 files), all RGBA, manifest lists 10 and marks only the tile opaque, zip holds 10 SVGs and 80 PNGs. brd:TYP-01, brd:PAL-08 and brd:EVD-03 (declared shape cue) pass. brdinuse: 23 of 23 pairs clear their floor.

Findings, fixed after the review:
- brd:EVD-02: the brand sheet labelled "paper" #F2EFE6 but computed ratios on #F6F1E7. Labels now name the light background #F6F1E7.
- The sheet and brief called the book "one merged shape". Only the cover is merged; pages, eyes, mouth and tongue are separate layers. Reworded.
- The brief's shortlist pointer said "line 17"; now "row 17".
- review.md held only the concept rounds; this section is the final verdict.

Open notes:
- brd:POS-05: the story is still a draft (story-status: assumed). The user must confirm it.
- brd:EVD-04: colour-blind distances were not read; that part is `review`.
- brd:TYP-03: the "ct" and "to" gaps are tight but open; the wordmark will clog below about 32 px.
- At 16 px in one colour the face can read loosely as glasses.
- Category colours, lockup minimum sizes and clear space are estimates.

Legal warnings (not legal advice; US-centred, other jurisdictions not researched)
- brd:LGL-01 present in brand-sheet.md. The mark and name are not cleared: run the USPTO word and image searches and a professional clearance search. The mark may not be protected by copyright because it was drafted with AI.
- brd:LGL-02: resembles generic cartoon book mascots, and in black the spine notch and eyes can read as glasses.
- Font: Bricolage Grotesque, OFL 1.1. No hosted generator was used.
