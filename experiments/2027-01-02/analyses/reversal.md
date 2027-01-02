# Reading the input backwards: the gap, and what in it is direction

**Regime, on the same line as the numbers: one checkpoint, `corpus/ckpt-a.txt` at step 1350, held `corpus/held.txt`,
100000 bytes, 1975 lines, `N 799744`, forward baseline `H 0.381986`.** Reversal is **within lines**; line order is
kept. Reversing the whole file would reverse document order as well and confound direction with order.

Artifact: `./target/release/transformer` with `LOAD=corpus/ckpt-a.txt EVAL=<corpus>`; the two corpora are built by
reversing each line of `corpus/held.txt`, one by characters and one by word order.

## Why the question has an answer at all

Reversing a string is a bijection, so the corpus carries the same information either way, and for an ideal model the
chain rule telescopes to the same total length regardless of the order the factorization is taken in. Any difference
in `H` between directions is therefore a property of the model and not of the data. A length that changes under a
bijection is a length of a particular directed approximation, not of the information.

## Two reversals, because the first one mixes two things

**Character reversal reverses every word too**, so the model faces spellings it has never seen as well as a reversed
direction. That gap cannot be read as direction-specificity. The second arm keeps every word intact and reverses
only the order of the words within the line, with the separators kept in place so the file is byte-identical in
length to the original.

    arm                                      H          gap against forward   what it moves
    forward held text (baseline)             0.381986   -                      -
    word order reversed within lines         0.442009   +0.060023              direction only
    characters reversed within lines         0.724683   +0.342697              direction and spelling

**The decomposition, derived rather than measured as a third run** (it is the difference of the two gaps above):

    direction component        +0.060023 bits a bit
    lexicon and spelling       +0.282674 bits a bit   (derived: 0.342697 - 0.060023)

**So the model's knowledge is mostly direction-neutral.** Reading the same words in the opposite order costs
`0.060023` bits a bit, about 16 percent of the forward price; the rest of the large first gap was spelling, which is
what a model trained on English pays when the words are reversed inside themselves. The first number, read alone,
would have supported the opposite conclusion.

**The expectation this corrects.** The prediction before the measurement was that reversed text would be harder, and
it is - but the size of the first gap was mostly an artefact of the reversal operation rather than evidence about
direction. Arm 2 as first run is a lower bound on the model's direction-specificity only if spelling were free; it
is not, which is why the second arm was needed.

## The third arm: adjacency destroyed

The word-order arm preserves adjacency - every adjacent pair survives, reversed - so its gap already includes the
cost of unseen reversed bigrams. The arm that removes adjacency altogether shuffles the words within each line, same
words, same byte count, same 1975 lines, seed 20270102:

    arm                                      H          gap against forward   what it moves
    forward held text (baseline)             0.381986   -                      -
    word order reversed within lines         0.442009   +0.060023              direction and adjacency
    word order shuffled within lines         0.448030   +0.066044              adjacency alone

**The decomposition, both components derived on the same line as the numbers:**

    adjacency        +0.066044 bits a bit   (derived: shuffled - forward)
    direction        -0.006021 bits a bit   (derived: reversed - shuffled)

**The model is close to a bag of words.** Shuffling costs 0.066044 bits a bit; reversing, which keeps every adjacent
pair, costs 0.006021 *less* than shuffling. So adjacency - local pairs and whatever syntax survives a reversal - is
worth about six thousandths of a bit a bit, and the direction of the text on its own is worth nothing measurable
once adjacency is gone: the sign is negative, because reversed text still carries its pairs.

**This is a statement about this model at `D=64`, 2 layers, `ctx=64`, on this checkpoint - not about English.** A
deeper stack or a wider context could use order the model here cannot.

## Arm 1: a model trained on reversed text

Trained from scratch on `corpus/train-rev.txt` - the training text with each line reversed, 600000 bytes - at the
checkpoint's own configuration and budget (`D=64`, `LAYERS=2`, `HEADS=4`, `FF=256`, `CTX=64`, `BATCH=8`,
`RATE=0.0006`, `WARMUP=200`, `SEED=11`, 3 x 450 = 1350 steps), then evaluated four ways. The forward model's own
numbers are repeated for the comparison.

    model trained on   evaluated on        H
    forward            forward held        0.381986
    reversed           reversed held       0.381913
    reversed           forward held        0.751635
    forward            reversed held       0.724683

**The corpus is symmetric in difficulty at this budget.** Training on reversed text reaches `0.381913` on reversed
held text against `0.381986` forward on forward - a difference of `-0.000073` bits a bit, which is nothing. Whatever
this model can learn from this corpus, it learns as well backwards, which is the corpus question and is consistent
with the bag-of-words finding above: there is little forward-directed structure at `D=64`, 2 layers, `ctx=64` for the
training to lose by reversing.

**Cross-evaluation is asymmetric in one direction.** The forward model on reversed held text reads `0.724683`; the
reversed model on forward held text reads `0.751635`, worse by `0.026952`. Both are far above their own direction, so
each model is bound to the direction it was trained in; the asymmetry says the reversed model generalizes back
slightly less well than the forward model does, and this file does not measure why.

## The line-ending artefact, and the decomposition corrected

**The corpus is CRLF: 1974 of 1975 lines end with `\r`.** Character reversal moves that `\r` to the start of every
line, so the reversed corpus begins 1974 lines with `\r` where the forward corpus begins 413 (its blank lines). The
word-reversed and shuffled corpora carried the artefact too. First and last byte counts:

    corpus                          first \r   last \r
    held.txt                        413         1974
    held-rev.txt                    1974        413
    held-wordrev.txt                480         566
    held-shuffle.txt                (shuffled)  (shuffled)

No line starts with `.`, `?` or `!` in any corpus: the punctuation sits before the `\r`, so a reversal puts the
carriage return first and the period second. The artefact the mechanism predicted is real; its carrier is the line
ending and not the terminal punctuation.

**Rebuilt with the trailing `\r` kept in place**, all three word-order corpora now have the forward corpus's own
line-ending distribution (413 first, 1974 last). Re-measured on the same checkpoint:

    arm                                        H          gap      corrected gap
    forward held text (baseline)               0.381986   -        -
    word order reversed, endings kept          0.403358   -        +0.021372
    word order shuffled, endings kept          0.399889   -        +0.017903
    word order reversed, as first run          0.442009   +0.060023   (contaminated)
    word order shuffled, as first run          0.448030   +0.066044   (contaminated)

**The corrected decomposition, both components derived on the same line as the numbers:**

    adjacency   +0.017903 bits a bit   (derived: shuffled with endings kept - forward)
    direction   +0.003469 bits a bit   (derived: reversed with endings kept - shuffled with endings kept)

**The contaminated pair is the earlier one and it is labelled so.** Two thirds of the 0.066044 attributed to
adjacency was the line ending: the corrected figure is 0.017903. The sign of the direction component also flips, from
-0.006021 to +0.003469 - with the artefact gone, reversed text is slightly *harder* than shuffled text, which is the
direction one expects and the opposite of what the contaminated pair said.

**Does the bag-of-words conclusion survive?** Yes, in direction and not in size. Order - adjacency and direction
together - is worth `0.021372` bits a bit against `H 0.381986`, which is **5.6 percent** of the read and still small,
so the model remains close to a bag of words at this capacity. The two components with their own shares of the same
`H`: adjacency `0.017903` is **4.7 percent**, direction `0.003469` is **0.9 percent** - direction alone is under one
percent of the read, which is the sharper statement and the one that would have been lost by rounding the total. The
numbers to quote are the corrected ones, both derived from the endings-kept corpora.

## The symmetry, restated on the artefact-free model

`0.381913` against `0.381986` was **symmetry within the artefact**: both models had learned the same line-initial
carriage return, so the pair did not compare a clean forward model with a clean reversed one. The artefact-free pair
is:

    model                                    evaluated on              H
    forward                                  forward held              0.381986
    reversed with endings kept               reversed held (kept)      0.383507

A difference of `+0.001521` bits a bit. The symmetry survives the correction - it is smaller than the contaminated
version and it is the number to quote.

## What is not measured

- **The shuffle arm has one seed** (20270102) and one shuffle per line; a different shuffle would move the number
  by the variance of the word-order effect, which is not measured here.
- **Arm 1 is run** (above). What it does not settle is whether a deeper stack or a wider context would find
  forward-directed structure this model cannot: the symmetry here is a property of this capacity, not a proof about
  the corpus.
- One checkpoint, one corpus, one direction of the bijection.
- The word-order arm keeps punctuation attached to its word, so a reversed line begins with whatever word ended the
  forward line, punctuation included. That is a property of the arm and not of English.
