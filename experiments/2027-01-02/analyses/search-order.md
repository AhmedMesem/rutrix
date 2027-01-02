# Does structure buy the exponent? A measurement that turns out to measure the encoding

2027-01-02. One space, one program family, twelve domains, four search orders. The result is that the
description length of the answer does not move, the structured order has no power law, and the blind
order's apparent exponent is the space's own cost distribution. Regime on the same line as every
number: 131,072 programs (2^17), one-bit state machines over (a,b) with cost
`cost_anf(f) + cost_anf(g) + 1`, twelve domains, one cost model.

**The claim under test.** A search visits about `2^(alpha * H)` states to reach the first exact
solution of description length H. Blind enumeration by description length has alpha = 1, because a
free code has about 2^H programs shorter than H. If a structured order buys the exponent, its alpha
should be well below 1.

**Harness.** `alpha.py`, over the 12 domains of `loop.py`, four orders on the same space: `fixed`
(lexicographic, no length ordering), `costlex` (by cost, the blind-by-length order), `costsim` (cost
then similarity, `loop.py`'s cost order), `sim` (similarity first, the prior order `analyse.py`
prices). States visited is the 1-based rank of the first exact program in the order; H is that
program's cost in bits.

## Finding 1. The description length of the answer is invariant under search order

All four orders found the same program in 12 of 12 domains, and in 12 of 12 it was the shortest exact
program in the space. So H is identical across orders and the comparison is like for like; the claim
that the description length of the answer never moves is confirmed exactly, not approximately.
Status: MEASURED (`results/alpha.json`, `program_agreement`: 0 of 12 domains differ for every pair of
orders; `found_min` true in every row).

## Finding 2. The structured order has no power law

Least squares of log2(states) on H, n = 12:

| order | slope | R² | through-origin | mean alpha | range |
|---|---|---|---|---|---|
| fixed | 0.581 | 0.645 | 0.574 | 0.576 | 0.148 - 0.859 |
| costlex | 0.625 | 0.955 | 0.546 | 0.521 | 0.346 - 0.592 |
| costsim | 0.633 | 0.951 | 0.517 | 0.482 | 0.158 - 0.550 |
| sim | 0.082 | 0.033 | 0.175 | 0.195 | 0.000 - 0.419 |

For the structured order (`sim`) the fit is meaningless: R² = 0.033. Its cost is set by category, not
by length: seed domains 1 to 5 states, the one repeat domain 6 states, the five shape domains 25 to
1494. The honest statement is that structure removes the dependence on H rather than reducing its
coefficient. It must not be written as "buys the exponent". Status: MEASURED; the slope for `sim` is
reported with its R² precisely so that it is not quoted as an exponent.

## Finding 3. Gains on genuinely new programs are a factor of 2 to 45

Excluding the six seed domains and the one repeat domain, where the answer was already in hand, the
prior order visits fewer states than blind-by-length by: or8 4x, nand8 2x, sub8 45x, nor8 9x, xnor8
4x. Range 2 to 45, median 4. The largest figures in the raw table, 9,434x on add8 and 11,135x on
sub9, are recognition of the three seeded rules and are not evidence of structure. Status: MEASURED.

## Finding 4. The blind baseline does not exist in this space

The space is a parameterization of 131,072 triples (f, g, s0) under a cost function, not a set of
prefix codewords, so the number of programs at each cost is set by the encoding. Counts:

| cost | programs at that cost | cumulative | log2(cumulative) | 2^cost | 2^cost / cumulative |
|---|---|---|---|---|---|
| 10 | 32 | 34 | 5.09 | 1,024 | 30 |
| 13 | 240 | 274 | 8.10 | 8,192 | 30 |
| 16 | 1,120 | 1,394 | 10.45 | 65,536 | 47 |
| 19 | 3,640 | 5,034 | 12.30 | 524,288 | 104 |
| 22 | 8,736 | 13,770 | 13.75 | 4,194,304 | 305 |
| 25 | 16,016 | 29,786 | 14.86 | 33,554,432 | 1,127 |
| 28 | 22,880 | 52,666 | 15.68 | 268,435,456 | 5,097 |
| 31 | 25,740 | 78,406 | 16.26 | 2,147,483,648 | 27,389 |
| 34 | 22,880 | 101,286 | 16.63 | 17,179,869,184 | 169,617 |
| 40 | 8,736 | 126,038 | 16.94 | 1,099,511,627,776 | 8,723,652 |
| 55 | 2 | 131,072 | 17.00 | 36,028,797,018,963,968 | 274,877,906,944 |

Two ratios on two bases, labelled so that neither is quoted for the other:

- **position basis** (2^H / states visited): 93x at H = 10, 32,144x at H = 31.
- **cumulative-count basis** (2^cost / number of programs at cost <= that cost): 30x at cost 10,
  27,389x at cost 31.

The decisive number, derived from this table alone: log2 of the cumulative count rises from 5.09 at
cost 10 to 16.26 at cost 31, a slope of **0.532**. The measured blind order gave slope 0.625,
through-origin 0.546, mean per-domain alpha 0.521. The blind order's exponent is the space's own cost
distribution, to within the noise of a 12-point fit. Status: counts MEASURED, the 0.532 slope DERIVED
from the counts.

## The transferable lesson

A measured exponent in a space whose parameterization already reuses structure is measuring the
encoding, so a search claim needs a space where a free code is the baseline. This is the same shape as
the other encoding decisions that decided answers in this tree: the primitive set in the arithmetic
space, the factor-count key, the gzip V proxy. Here the encoding gave the blind order half the
exponent for free, which is why alpha = 1 was unavailable and why no doubling test was run in this
harness.

## Limitations

One space (2^17 programs), one program family, one cost model, twelve domains, and two parameters
fitted to twelve points. No wall-clock was measured, so the wall-clock half of the original claim is
untested here; states visited is the only quantity reported. A genuinely exponential baseline needs a
space of prefix codewords, which was not built.
