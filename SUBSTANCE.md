# Substance

## What an expert learns
On a 144-transistor adder over 60 random approximate-mesh layouts, a netlist-ordered warm start lowers wire length by 6.6% at an equal 0.1 N^2 budget but ends 50.5% above a cold start at N^2, so most of what SA gains between 0.1 N^2 and N^2 is not coarse locality a 1D ordering can supply.

## Strongest objection
Our cold SA had not plateaued at N^2 on the 2-bit slice (3 N^2 was 8.6% lower), so our schedule is not the paper's. A 0.05 scale on T0 may also freeze the warm start too early; one scale was tested. A different schedule or scale could narrow the 50.5% gap, and the circuit is far smaller than the paper's 4,976-transistor Cir.2.

## Auditor verdict
Accept. The question is specific, the sealed primary is conclusive (95% CI 1.476 to 1.535, half-width 2.0% under the 3% floor, n = 60), a matched control at 0.1 N^2 is reported (0.934, 53 of 60), and a separate validator plus a bitwise clean rerun (720 of 720) back the numbers. The objection above is real and is stated on the site and in the email. One correction made at audit: the validator ran 14 checks, not 16 (claim C8); the site text still says 16 and must be fixed by stage 15.
