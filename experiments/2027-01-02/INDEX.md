# experiments/2027-01-02 -- domain transfer in bits: N -> Z, mod n -> mod 2n

Everything that produced a number on 2 January 2027, in one archive. Companion documents:

- `LAWS_2027-01-02-v2.md` -- **current**. Nineteen numbered items rewritten after a prior-art check
  into 10 laws, 2 prior-art records that keep their measurements, and 6 deletions.
- `LAWS_2027-01-02.md` -- v1, superseded. Kept as the record of what was circulated first.

- `analyses/nonlinearity.md` -- **added after v2, and not a law.** What the parts of the model that cost no bits
  are carrying: five ablation arms, the linearity radius, and the preimage table. One checkpoint, `ckpt-a.txt` at
  step 1350, one corpus; the ranking is a property of that model. Artifacts: `src/bin/nonlinear.rs`,
  `src/bin/linearity.rs`.

- `analyses/gain.md` -- **added after v2, and not a law.** How far a perturbation grows through the stack, per
  block and end to end, for the baseline, the norm-off arm and the two arms that do not touch the norm. It records
  a falsified mechanism: the norm is not a contraction, it is the source of the amplification. Artifact:
  `src/bin/gain.rs`.

- `analyses/battery.md` and `battery.py` -- **the compressor battery, wired to this tree's coders.** Seven sources
  with provable floors, four coders, 28 cells. Each coder carries a class - null, order-0, dictionary - with the
  reason beside it, and the expectation follows from the design rather than from what it passed, so the battery runs
  clean at 7 sources, 4 coders, 0 failures and its step is in CI. The two numbers worth keeping: LZ77 expands i.i.d.
  bits by 3.8 percent, and an order-0 code sits at 0.504 against a floor of 0.00133 on the 96-byte period, which is
  why `J` is a length relative to a named coder. Provenance: `src/bin/coder.rs` and `battery.py` entered at
  `3ca6e4a`, whose message does not mention them. Artifacts: `src/bin/coder.rs`, `results/battery.json`.

- `analyses/reversal.md` -- **added after v2, and not a law.** Reading the input backwards, within lines. Character
  reversal costs +0.342697 bits a bit and word-order reversal +0.060023, so the decomposition is direction 0.060023
  and lexicon and spelling 0.282674 (derived). A third arm shuffles the words within each line and destroys
  adjacency: shuffled +0.066044, reversed +0.060023, so adjacency is worth 0.066044 and direction -0.006021, both
  derived. The model is close to a bag of words at D=64, 2 layers, ctx=64. Arm 1 is run: a model trained on reversed
  text at the same budget reaches H 0.381913 on reversed held text against 0.381986 forward on forward, so the corpus
  is symmetric in difficulty at this capacity. **Corrected after the line-ending artefact was found**: the corpus is
  CRLF and reversal moved the `\r` to the line start, so the first decomposition was contaminated. With the endings
  kept, adjacency is +0.017903 and direction +0.003469 (both derived), and the artefact-free symmetry is 0.383507
  against 0.381986. The bag-of-words conclusion survives in direction, not in size.

- `analyses/search-order.md`, `alpha.py` and `results/alpha.json` -- **does structure buy the exponent?** The
  description length of the answer is invariant under search order (12 of 12 domains, same program, the shortest
  exact one), the structured order has no power law (slope 0.082, R-squared 0.033), and the blind order's exponent is
  the space's own cost distribution (derived slope 0.532 from the counts against a measured 0.625). Two ratio bases
  kept apart and labelled: position 93x at H=10 and 32144x at H=31; cumulative count 30x at cost 10 and 27389x at
  cost 31. The large gains are recognition of seeded rules; on genuinely new programs the range is 2 to 45, median 4.
  Harness on the same line as the numbers: 2^17 programs, one-bit state machines over (a,b), one cost model, twelve
  domains; the prefix-codeword space was not built.

This file maps each artifact to the law entries it supports and the command that reproduces its
numbers.

Every number here is priced by a local implementation, using the cost convention of LAWS.md line 1:
**J counts a program's description length in bits, plus its runtime in bits at the stated per-step
rate.** No number is a measurement of a physical system, a pretrained model, or a corpus. Every
script states its primitive set (alphabet, element price, monomial token) in its module docstring,
because in this family the primitive set decides the answer. That rule is R1 of the laws document.

## Status legend

- **MEASURED** -- the stored JSON is the record of an exhaustive or bit-exact computation that a
  script in this archive regenerates.
- **DERIVED** -- read off an enumerated set that a script produces; the derivation is stated in the
  script or the README section.
- **STATED** -- a claim or a cost model with no measurement behind it. Never presented as a run.

## Reproduction

All scripts run with `python3` from this directory (numpy only). Determinism is per seed, and
bit-exact only if the same `log_every` is used, since that sets early-stop granularity: stage `a`,
seed 0, re-runs to H = 3.7519665383e-05 against the stored value.

    python3 run.py a && python3 run.py t && python3 run.py s     # learner, all stages
    python3 classify.py                                           # C.jsonl
    python3 grammar.py                                            # G.json
    python3 loop.py && python3 analyse.py                         # L.json
    python3 prior.py                                              # P.json (precursor of loop.py)
    python3 stream.py                                             # S_stream.json
    python3 orders.py                                             # O.json, S_stream.json
    python3 unrolled.py                                           # U.json
    python3 mixed.py                                              # M.json
    python3 arith.py                                              # prints the F_7 identity table
    python3 arith_a7.py                                           # A7.json, exits nonzero on mismatch
    python3 factor.py                                             # validates the divisor on x^3+y^3
    python3 func_cost.py                                          # func_cost.json, exits nonzero on mismatch
    python3 norm.py ; python3 nodes.py ; python3 energy.py        # print-only, no result file

The two scripts marked "exits nonzero on mismatch" re-derive their stored JSON and compare it
against the file already in `results/`, so a re-run is a reproducibility check, not a fresh
measurement.

## Artifacts, by law (v2 numbering)

| Artifact | Produces | Supports | Status |
|---|---|---|---|
| `rnn.py`, `run.py` (stages a/t) | `results/A.jsonl`, `results/T.jsonl`, `models/A*.npy` | L9 (transfer: same rule 0 params, new parameter free, new rule graded; threshold measured), L10 (transfer appears only as a small edit, in this regime) | MEASURED |
| `run.py` (stage s) | `results/S.jsonl` (48 records) | the steps-versus-J grid: J flat in steps across 1..8 inner steps | MEASURED |
| `summarize.py` | reads `A.jsonl` | per-seed spread for the absolute J values | DERIVED |
| `train2.py`, `dl.py`, `tasks.py`, `pilot.py` | -- | trainer, data and domain definitions imported by the above; `pilot.py` is the pre-run sanity check | STATED |
| `classify.py` | `results/C.jsonl` | L12 (prior-art record: refined MDL already fixes the arbitrary-code problem; our measurement is the 3.8-bit re-encoding against 3.4-bit identity transfer) | MEASURED |
| `grammar.py` | `results/G.json` | L11 (rule level and network level are different measurements); exhaustive over 131,072 one-bit-state programs | MEASURED |
| `loop.py`, `analyse.py` | `results/L.json` | L13 (prior-art record: break-even as a mixture-code question; the numbers are the two-part approximation) | MEASURED |
| `prior.py` | `results/P.json` | precursor of `loop.py`; superseded, kept for the record | MEASURED |
| `stream.py` | `results/S_stream.json` | L14 (recognition dominates, near transfer small, unrelated zero) | MEASURED |
| `orders.py` | `results/O.json` | L14, L15 (similarity-first is the usable order here; variable count is not) | MEASURED |
| `unrolled.py` | `results/U.json` | L7-L8 (word factorization as a run-length code; 8-kind alphabet, k=8, MITM joined on s4) | MEASURED |
| `mixed.py` | `results/M.json` | L7-L8 (folded against unrolled in one space; 13 domains, every program held-out exact) | MEASURED |
| `arith.py` | prints the identity table | L3, and the group-theoretic count in L6 (linear factors of x^k+y^k = \|{t : t^k = -1}\|); the deleted L4's counts stand as arithmetic | MEASURED |
| `arith_a7.py` | `results/A7.json` | L3 (identity cheaper expanded under all four cost languages), L6 (the 1,0,3,0,1,0 column) | MEASURED |
| `factor.py` | validates on x^3+y^3, imports for the next line | L6 (multilinear ANF; F_2/F_4 counts identical) | MEASURED |
| `func_cost.py` | `results/func_cost.json` | L6, and corrections item 4 (the factor-count key is not a code: 8 distinct descriptions for 256 functions, largest class 96, mean 3.7 bits < 8) | MEASURED |
| `norm.py` | prints | L3 (the norm primitive: 21.04 against 12.26), cost-model constants | MEASURED |
| `nodes.py` | prints | L3 (tree-node count: 38.05 against 51.89) | MEASURED |
| `energy.py` | prints | L3 (energy: 9.42 against 11.01, 11.42 or 15.42 depending on factored form and constant convention) | MEASURED |
| `results/*.jsonl` | -- | the raw per-seed, per-domain records; means in `README.md` are computed from these | MEASURED |
| `cache/dom_*.json` (57), `cache/*.json` | -- | enumerated per-domain program sets behind the variables-versus-bits comparison and the three search orders | MEASURED |
| `models/A*.npy` (30 files) | -- | trained weights for stage A, seeds 0-5, so a transfer run need not retrain | MEASURED |
| `README.md` | -- | the narrative: every section names its script and result file | -- |
| `LAWS_2027-01-02-v2.md` (archive root) | -- | the current laws document, for merge into `LAWS.md` | -- |
| `LAWS_2027-01-02.md` (archive root) | -- | v1, superseded, kept as the record | -- |

Deleted in v2, so nothing here maps to them: L1's inequality (now definition D1), L2, L4, L5, L17,
L19 (now reporting rule R1). Artifacts that used to support them are mapped above to whatever
survives: `nodes.py` and `energy.py` to L3, `func_cost.py` to L6 and corrections item 4, `arith.py`
and `arith_a7.py` to L3 and L6.

## Not in this archive

- **`seeds.py`, `prune.py`, `prune2.py`** do not exist in this workspace. They belong to the
  sibling work on the H(V) functional form, not to this transfer experiment. Nothing here needs them.
- **`figs/`** is empty; no figure was produced today.
- **L16 (rotation costs bits in the exponent)** and **L18 (units are free in Z[omega]; the house
  governs bit growth in general)** have no artifact, by design. They are STATED with their scope
  restricted, and are not measurements.
- **`results/U_synth.json`** (the five synthetic sequences in the unrolled space: p1 carry,
  p2 carry/borrow, p4 two-two, p8 last differs, p8 irregular) was produced by an inline command
  driving `unrolled.search_factored` and `unrolled.mitm`, not by a saved script. The JSON is the
  record; the search functions it used are all in `unrolled.py`, and the `true_seq` field of each
  record states the target sequence the search was asked to find. Treat it as MEASURED but not
  re-derivable by a single command from this archive alone.

## Corrections recorded today, which supersede numbers circulated earlier

1. A sign error in the code-length computation, caught before it was reported.
2. The polynomial divisor in `factor.py` dropped the constant term of the linear form, so factors
   like (a+1) were never found. Corrected factor counts: 217 / 33 / 4 became 198 / 48 / 8; per-domain
   mean 6.89 became 6.95 bits; the F_2 key saving 607 became 606 bits. Every number in the archive
   is post-fix. The pre-fix figures are wrong and appear only in this note.
3. "Fine-tuning never gains more than 11 bits" was wrong for multiplication, where fine-tuning gains
   575.3 bits. See L10.
4. The factor-count key is not a code: 8 descriptions cannot name 256 functions. See the deletion of
   L5 and `func_cost.py`.
5. No meet-in-the-middle search was ever run in the arithmetic space: `join_count` enumerates the
   projective zeros of x^k + y^k directly. The only MITM run today is in `unrolled.py`, joined on the
   middle state s4. See the deletion of L4.
6. The arithmetic factor counts for k >= 4 are counts of factors found by linear division, not
   irreducible counts: x^6+y^6 = (x^2+y^2)(x^4-x^2y^2+y^4) over F_7 and neither factor has a linear
   factor, so the recorded count of 1 for k = 6 understates a true count of at least 2. At degree
   <= 3, where L6's counts live, linear division is exhaustive.
7. The energy figure for x^3+y^3: 11.42 prices the complete split over F_7 (14^3), 11.01 prices the
   identity as written (14*147). Both exceed the expanded 9.42, so the verdict is unchanged. See L3.
