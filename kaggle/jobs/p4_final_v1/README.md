# P4 final-model training (pre-registration §2 and §10 step 5; D-076, D-080, D-081)

Run ONLY after the `prereg-v1` tag exists (every launcher refuses otherwise). Fifteen training runs
(3 models x 5 seeds) split into four GPU sessions that each fit Kaggle's 12-hour limit (estimate in
`results/p4/gpu_estimate_v1.json`), plus one CPU session that assembles the results file.

| Folder | Kernel | Accelerator | Chunks |
|---|---|---|---|
| `p4_final_v1_s1_resnet18` | lenser-p4-final-v1-s1-resnet18 | T4 GPU | resnet18 seeds 0-4 |
| `p4_final_v1_s2_resnet18_pt` | lenser-p4-final-v1-s2-resnet18-pt | T4 GPU | resnet18_pt seeds 0-4 |
| `p4_final_v1_s3_vit_a` | lenser-p4-final-v1-s3-vit-a | T4 GPU | vit_tiny seeds 0-2 |
| `p4_final_v1_s4_vit_b` | lenser-p4-final-v1-s4-vit-b | T4 GPU | vit_tiny seeds 3-4 |
| `p4_final_v1_assemble` | lenser-p4-final-v1-assemble | CPU | none; restores all 15 and writes results.json |

## Order

1. The render probe (`kaggle/jobs/p4_render_probe_v1`, D-080) must have matched in the Kaggle environment. If it
   needed pins, put the SAME `PIP_PINS` in all five launchers.
2. After the tag: commit, then set the SAME `PINNED_COMMIT` in all five launchers, commit, push.
3. Refresh the code bundle WITH the tag: `git bundle create <dir>/lenser.bundle main prereg-v1`, then
   `uvx --with six kaggle datasets version -p <dir> -m "main at <sha> + prereg-v1"`.
4. Push s1 and s2 together (`--accelerator NvidiaTeslaT4`; Kaggle allows two GPU sessions), then s3 and s4.
5. When all four are COMPLETE (not timed out: a timed-out kernel cannot be attached, D-075), push the assembly
   job (CPU, no accelerator flag). It re-renders the data, checks the hashes, restores the 15 chunks and writes
   `p4_final_models_v1/results.json`.
6. Pull, commit the results file, write `models/FROZEN_MANIFEST.json` from the model files' SHA-256 in it, commit,
   tag `models-frozen-v1` on a later commit, push the tag.

If a session times out, re-run it with its partial output zipped into a private dataset and attached (D-069).
