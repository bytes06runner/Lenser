# D-471 · Fixed-input readiness result

**BLOCKED** at paired · ValueError CPU/GPU parity

[Registration](../research/P6_D471_readiness.md) · [Raw probe](../../results/kaggle/p6_s3_d471_readiness/v1/results.json) · [Deployment and timing](../../results/p6/s3_d471_readiness_v1.json)

Registration `679cb144321cd35e1184140d80e90ac20bc6af35`
Private code root `90d6aa5b7be5760f6ef910ff297959d2146b0315`
Launcher SHA-256 `074cc2881f03f4526793377be5acdaadc3655b7b76d80fbc949dd3aac4cf3f52`
Probe SHA-256 `ef02ca203a0580e78050b0fbbfadde3118859607235e334f548ae2d2f5c09404`

## Numerical evidence

Verified 22 projected files and 15 pinned dependency versions. All 14 exact cross-device checks passed. 4 floating-point comparisons failed.

Independent logit-level reference checks passed on each device. Exact inputs, initialization, masks and choices matched. Counts below are per tensor. Entries can overlap across rows.

| Quantity | Outside limit | Compared | Maximum absolute difference |
|---|---:|---:|---:|
| `aux_grad_difference` | 0 | 1 | 1.7695129e-08 |
| `aux_grad_disagreements` | 0 | 1 | 0 |
| `aux_grad_paired` | 0 | 487009 | 8.8475645e-09 |
| `aux_grad_paired_same_rival` | 0 | 1 | 0 |
| `aux_grad_swapped` | 0 | 487009 | 8.1490725e-09 |
| `aux_grad_swapped_same_rival` | 0 | 1 | 0 |
| `choice_paired` | 0 | 16 | 0 |
| `choice_rival` | 0 | 16 | 0 |
| `choice_swapped` | 0 | 16 | 0 |
| `disk` | 0 | 1 | 0 |
| `exp_avg` | 11 | 487009 | 4.2037573e-07 |
| `exp_avg_sq` | 0 | 487009 | 1.628564e-10 |
| `gradients` | 308 | 487009 | 4.2039901e-06 |
| `grid` | 0 | 560 | 0 |
| `initial` | 0 | 487009 | 0 |
| `inputs` | 0 | 100352 | 0 |
| `logit_gradient` | 0 | 100352 | 9.3132257e-10 |
| `logits` | 0 | 100352 | 5.2154064e-08 |
| `loss_paired` | 0 | 1 | 0 |
| `loss_rival` | 0 | 1 | 2.9802322e-08 |
| `loss_swapped` | 0 | 1 | 2.9802322e-08 |
| `outside` | 0 | 4480 | 0 |
| `pixels` | 0 | 50176 | 0 |
| `samples` | 0 | 8960 | 3.7252903e-08 |
| `step` | 0 | 30 | 0 |
| `target` | 0 | 16 | 0 |
| `total` | 0 | 1 | 0 |
| `truth` | 0 | 32 | 0 |
| `update` | 638 | 487009 | 2.7911738e-06 |
| `weights` | 185 | 487009 | 2.7911738e-06 |

| Device | Reference tensors passed | Auxiliary gradient difference norm | Transfer s | Cold step s |
|---|---:|---:|---:|---:|
| cpu | 13 | 0.00967404898 | 0.006194 | 1.897656 |
| cuda | 13 | 0.00967406668 | 0.002317 | 8.447464 |

## Time and resources

Submission to first RUNNING poll 3.481 s. Submission to first COMPLETE poll 110.347 s. First RUNNING poll 3.92 s after issuance. Launcher start 9.10 s. First COMPLETE poll 110.78 s. Polls give observation times only.

Allocated 2 × Tesla T4, active 1. CPU threads 1. Launcher 84.188 s, setup through install 36.522 s, probe after imports 22.215 s, CPU process 12.835 s. Peak Torch allocation 182625280 B, peak RSS 1985228 KiB, largest sampled scratch 706859275 B.

Projection microbenchmark, seconds · plain [0.283334110999931, 0.2997509130000253], protected [0.30424807100007456, 0.2021755140000323]. Ratio of sums 0.8685. Opposite orders, repeated artificial block. No full protected fit or warm throughput estimate.

Conservative reservation 0.50 T4-hours and 0.25 CPU wall hours. Original envelope after reservation 4.50 T4-hours and 9.75 CPU wall hours. This is budget accounting only. It grants no allocation or authorization.
