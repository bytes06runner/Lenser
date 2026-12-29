"""D-471 deterministic study arithmetic only. No generator, detector or data access."""
from fractions import Fraction
from itertools import accumulate
from math import ceil, comb
from pathlib import Path

import yaml

PLAN = Path(__file__).resolve().parents[1] / 'configs/p6_s3_d471_proposal_v1.yaml'


def inclusive(n, p):
    """Binomial lower and upper inclusive tail numerators, common denominator b**n."""
    if not 0 < p < 1 or n < 1:
        raise ValueError('need positive n and interior probability')
    a, b = p.numerator, p.denominator
    terms = [comb(n, j) * a**j * (b-a)**(n-j) for j in range(n+1)]
    return list(accumulate(terms)), list(accumulate(reversed(terms)))[::-1], b**n


def boundary(n, p, risk):
    lower, upper, scale = inclusive(n, p)
    allowed = risk * scale
    # Reject p >= p0 at low counts. Reject p <= p0 at high counts.
    lo = max((j for j, x in enumerate(lower) if x <= allowed), default=-1)
    hi = min((j for j, x in enumerate(upper) if x <= allowed), default=n+1)
    return lo, hi


def design(spec):
    d, s, m = spec['decision'], spec['sources'], spec['learning']
    b, limits = spec['baseline'], spec['limits']
    if (spec['status'] != 'PROPOSED_ONLY' or spec['holdout'] != 'sealed'
            or spec['input_data'] or spec['prior_access'] != 'forbidden'
            or spec['real_groups_credited'] != 0 or limits['authorized'] is not False):
        raise ValueError('design only')
    if (b['score'] != 'guarded' or b['null_vector'] != 'initial' or b['fit_sampling'] != 2
            or b['commit'] != '58ca0b74697175cff9cfa9be11a67e76a2bf31fb'):
        raise ValueError('changed Guarded baseline')
    a = len(m['methods'])
    arms = a + len(b['banks'])
    if (m['methods'] != ['disk', 'rival', 'swapped', 'paired'] or m['candidate'] != 'paired'
            or b['banks'] != ['both_fine', 'small_fine'] or s['training_sources_per_block'] != 2
            or s['other_sources_per_block'] != 1
            or s['training_blocks'] % m['blocks_per_update'] or d['max_failures'] != 0):
        raise ValueError('changed comparison')
    # Two calibration tails and one alarm per arm. Two absolute floors.
    # Two discordant-cell tails per comparison for two gains and three lift checks.
    tails = 3*arms + 2 + 4*(arms-1) + 2*(a-1)
    eps = Fraction(d['tail'])
    spend = tails*eps
    if not 0 < spend <= Fraction(d['family_error']) <= Fraction(1, 20):
        raise ValueError('family risk')
    n, c = s['evaluation_groups'], s['calibration_groups']
    p = Fraction(d['armwise_false_alarm_cap'])
    i, j = boundary(c, p, eps)
    if i < 0 or j > c or i+1 >= j:
        raise ValueError('no finite rank bracket')
    alarm = boundary(n, p, eps)[0]
    floor = boundary(n, Fraction(d['absolute_recovery_floor']), eps)[1]
    lift = boundary(n, Fraction(d['lift_probability_floor']), eps)[1]
    if alarm < 0 or max(floor, lift) > n:
        raise ValueError('unattainable single-count gate')
    images = c + 2*n
    steps = m['epochs'] * (s['training_blocks']//m['blocks_per_update'])
    nodes = (1+(len(b['radii_arcsec'])-1)*b['subdivision'])*b['angles']*b['subdivision']
    return dict(tails=tails, spend=float(spend), n=n, c=c, strict=i+1, loose=j, alarm=alarm,
                floor=floor, lift=lift, gain=ceil(n*Fraction(d['min_observed_gain'])),
                train=s['training_sources_per_block']*s['training_blocks'], images=images, steps=steps,
                nodes=nodes, arms=arms, trials=images*nodes*2, learned_steps=steps*a,
                fits=images+2*s['fixture_groups'])


def report():
    v = design(yaml.safe_load(PLAN.read_text()))
    return """# D-471 · Proposed operating rules

[Protocol](../research/P6_D471.md) · [Parameters](../../configs/p6_s3_d471_proposal_v1.yaml) · [Arithmetic](../../scripts/s3_d471_design.py)

Design arithmetic only. No measurements, draws, forecasts or power guarantee.

| Quantity | Prospective requirement |
|---|---:|
| Arms in the decision | {arms} |
| One-sided tails, total risk at most | {tails}, {spend:.3f} |
| Calibration controls, descending H and L ranks | {c}, {strict} and {loose} |
| Evaluation pairs | {n} |
| Maximum smooth alarms per arm at H | {alarm} |
| Minimum paired-arm located hits at H | {floor} |
| Minimum paired-arm positive target lifts | {lift} |
| Minimum net wins per rival per primary outcome | {gain} |
| Training pairs | {train} |
| Steps per fit, total learned steps | {steps}, {learned_steps} |
| Calibration and evaluation exposures | {images} |
| Guarded noisy fits including fixture pairs, before parity repeats | {fits} |
| Fine positions per map | {nodes} |
| Guarded mass-position scores outside fixtures | {trials} |

Counts alone cannot pass the screen. Apply the paired lower bounds, transfer safeguards,
execution checks and stop rules. An alarm means the whole image exceeds the cutoff.
""".format(**v)


if __name__ == '__main__':
    print(report(), end='')
