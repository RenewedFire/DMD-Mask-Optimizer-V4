# Example: empty observed dynamic set

Family `002af414cd5702b7d234b74a0e5bcc6b535810dbc79363218fdddc0921eddc69`
has:

- status: `observed-only`;
- one observed frame;
- `required_ignore`: empty;
- `must_compare`: all 4,096 pixels.

The frame is shown in [the rendered reference image](family-002af414-reference.png).
It visibly contains a score-like numeric display, but the family has only one
observed version. Therefore the program observed no *within-family variation*;
it did not prove that the numbers are static or that the frame needs no mask.

The current corpus contains 2,669 families with an empty `required_ignore`
set, and none of them has more than one observed frame. This is why the current
implementation cannot provide a multi-frame example that is confidently
mask-free. A true mask-free classification would require either repeated
matching frames, explicit static-region evidence, or a conservative inference
rule that can identify dynamic roles without seeing their values change.
