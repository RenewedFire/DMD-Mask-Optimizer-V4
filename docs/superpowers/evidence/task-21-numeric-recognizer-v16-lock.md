# Task 21 numeric recognizer v16 lock

This file locks the grouped numeric context recognizer as the accepted Task 21
implementation checkpoint.

It detects the three formerly unresolved examples that motivated this pass:
the enclosed `5,000,000` score, the isolated `1` before “MORE FOR COW”, and
the distorted `75` before “MILLION”. The rules are general geometric and
shape rules; those examples are tests and evidence, not hard-coded production
coordinates.

The accepted corpus replay assessed 10,301 unique frames in the existing 3,701
families. It added first proposals to 18 previously unresolved frames and
expanded 81 existing proposals, with no loss of earlier proposed pixels. The
26-sample regression and 34 focused tests passed. Seven letter-field
expansions found in the v15 trial were removed by requiring a complete
thousands-group separator pattern.

This is a proposal detector. It does not establish that unmatched frames are
static, prove unseen numeric values, validate family masks, or satisfy Task
22’s 64-mask selection. Those checks remain downstream by design.
