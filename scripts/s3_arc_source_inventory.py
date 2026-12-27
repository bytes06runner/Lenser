"""D-434. Audit prior use of packed source IDs from fixed development metadata."""
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PIN = 'da84ba09b444fabbd5496a11e0e2a3111cec066a'


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(name):
    path = 'results/p6/'+name+'.json'
    raw = subprocess.check_output(['git','show',PIN+':'+path],cwd=ROOT)
    doc = json.loads(raw)
    check(doc['provenance']['git_dirty'] is False, 'dirty producer '+name)
    if name=='s3_sources_val_v1':
        check(doc['provenance']['config']['limit'] is None, 'truncated pack')
    return doc['results']


def unique(values):
    values = list(values)
    check(all(type(g) is int and g >= 0 for g in values), "Invalid galaxy ID")
    check(len(set(values)) == len(values), "Duplicate within a cohort")
    return set(values)

def row_ids(d):
    return unique(r["galaxy"] for r in d["rows"])


def roster(d):
    check(d["complete"] is True, "Incomplete development archive")
    return [(r["galaxy"], r["scene"], rec["site"])
            for r in d["rows"] for rec in r["records"]]


def report():
    val = read("s3_sources_val_v1")
    train = read("s3_sources_train_v1")
    packed = unique(val["ident"])
    training = unique(train["ident"])
    check(val["buckets"] == [7] and train["buckets"] == list(range(7))
          and len(packed) == val["n_packed"] and len(training) == train["n_packed"]
          and packed.isdisjoint(training), "Unexpected source registry")
    catalogue = val["n_pool"]
    history = set()
    print('# D-434 · Prior use of the development source pool\n')
    print('Counts from tracked development and training metadata at', PIN+'.')
    print('Calibration, smoke checks and repeated views count as prior use. '
          'Registry membership indicates dataset inclusion. No pixels, unseen sources or holdout data were inspected.\n')
    print('```text')

    def exclude(label, group):
        check(group <= packed and history.isdisjoint(group), "Check cohort " + label)
        history.update(group)
        print(label, len(group))

    for name in ("s3_joint_cosmos_v1", "s3_grid_v1", "s3_grid_update_v1"):
        a, b = read(name)["truth"]
        group = unique(r["galaxy"] for r in a)
        check(group == unique(r["galaxy"] for r in b), "Mismatched paired views")
        exclude(name, group)

    positive = read("s3_positive_v1")
    exclude("Positive calibration", unique(r["cosmos"]["scene"]["galaxy"]
                                           for r in positive["cal"]))
    pos = unique(r["cosmos"]["scene"]["galaxy"] for r in positive["rows"])
    check(pos == unique(r["cosmos_twin"]["scene"]["galaxy"] for r in positive["rows"])
          == row_ids(read("s3_contrast_noise_v1")), "Unexpected twin or noise roster")
    exclude("Positive evaluation including repeats", pos)

    search = read("s3_arc_search_v1")
    smoke = unique(search["omitted"])
    exclude("Smoke", smoke)
    for name in ("s3_sensitivity_v1", "s3_local_variance_v1", "s3_position_repeat_v1",
                 "s3_conjugate_v1", "s3_arc_basis_v1", "s3_refined_v1"):
        d = read(name)
        check(unique(d["omitted"]) == smoke, "Smoke IDs changed")
        exclude(name, row_ids(d))
    print("Earlier location and smoke total", len(history))
    exclude("D-242 calibration and evaluation", row_ids(search))

    parts = [read("s3_arc_choice_v1_" + str(i)) for i in range(4)]
    chosen = parts[0]["chosen"]  # [image index, galaxy] pairs
    choice = unique(g for _, g in chosen)
    n = len(parts[0]["rows"])
    for i, d in enumerate(parts):
        expected = chosen[:n] if i == 0 else chosen[n+i-1::3]
        check([[r["id"][-1], r["galaxy"]] for r in d["rows"]] == expected,
              "D-262 calibration or interleaved evaluation mismatch")
    exclude("D-262 calibration and evaluation", choice)
    retired = set()
    for i in range(4):
        d = read("s3_arc_detail_v1_" + str(i))
        prior = read("s3_arc_lens_pool_v1_" + str(i))
        check(roster(d) == roster(prior) and len(roster(d)) == len(d["rows"]),
              "D-433 roster differs from D-429")
        retired.update(r["galaxy"] for r in d["rows"])
    check(retired and retired <= choice - row_ids(parts[0]),
          "Unexpected D-433 roster")
    print("D-433 already excluded", len(retired))
    remaining = packed - history
    print("Bucket 7 catalogue / packed / outside pack", catalogue, len(packed),
          catalogue - len(packed))
    print("Location exclusions / catalogue upper bound / packed residual",
          len(history), catalogue - len(history), len(remaining))

    teacher = read("s3_teacher_recheck_v1")
    other = set()
    for key in ("validation_replay", "fit", "score"):
        ids = unique(teacher[key]["cosmos_ids"])
        check(ids <= packed and ids.isdisjoint(other), "Unexpected teacher split")
        print("Teacher overlap with packed residual", key, len(ids & remaining))
        other.update(ids)
    for name in ("s3_compare_development_v1", "s3_compare_development_v2",
                 "s3_bank_development_v1"):
        ids = unique(read(name)["scene_cosmos_ids"])
        check(ids <= packed, "Unexpected comparison cohort")
        print(name, "overlap / incremental exclusions", len(ids & remaining),
              len((ids & remaining) - other))
        other.update(ids)
    screened = remaining - other
    print("After teacher and comparison exclusions", len(screened))

    sets = read("stage2_data_k1_real_v1")["sets"]
    k1 = set()
    validation = set()
    for key in ("k1_F4_train", "k1_R4a_train", "k1_F4_val", "k1_R4a_val"):
        ids = unique(sets[key]["galaxies"])
        print(key, "overlap with packed residual", len(remaining & ids))
        if key.endswith("_train"):
            k1.update(ids)
        else:
            validation.update(ids)
    print("After K1 training alone on packed residual", len(remaining - k1))
    print("After all named exclusions", len(screened - k1 - validation))

    print('```')
    print('\nThe catalogue residual is an upper bound. The original unlimited '
          'packing code skips a source when its twin preparation raises a ValueError. '
          'Entries outside the pack are not a reserve of eligible galaxies. '
          'The location exclusions use the D-265 inventory. Other later exposures '
          'or aliases could only reduce the pool. Absence from a list does not '
          'establish independence. See the [audit](../audits/P6_arc_correspondence_review.md).')


if __name__=="__main__":
    report()
