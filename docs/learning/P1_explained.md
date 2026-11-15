# P1 explained: checking nobody has already written our paper

## What we did and why

Before building anything, we checked whether our idea already exists. If it did, months
of work would produce a paper a reviewer rejects in one line ("see X et al.").

Think of it as checking a patent database before building an invention. We did not just
"google it": every search is a script with a dated config, so a reviewer can re-run it and
see exactly what we saw.

| Step | What it did | Analogy |
|---|---|---|
| `scripts/lit_search.py` | Ran keyword queries against arXiv (the free preprint server where most physics and ML papers appear) and saved every hit with its abstract | Searching a library catalogue and photocopying every index card |
| `configs/p1_screening.yaml` | Sorted the hits into *closest*, *related*, *foundation*, *method*, or off-topic | Sorting the cards into piles |
| `scripts/fulltext_scan.py` | Downloaded the closest PDFs and counted words like "calibration", "abstention", "out-of-distribution" | Flicking through the books looking for highlighted words |
| `scripts/upstream_scan.py` | Did the same for every code folder in the DeepLense GitHub repository | Reading the lab notebooks of the group we build on |
| `scripts/make_bib.py` + `verify_bib.py --online` | Built the reference list from arXiv's own records, then asked arXiv and Crossref to confirm each title and first author | Checking each book's ISBN before citing it |
| `scripts/p1_report.py` | Wrote every count into one auto-generated page | A receipt you cannot edit by hand |
| `tests/test_p1_docs.py` | Fails if a quote in our documents is not word-for-word in the stored text of the paper it is credited to (it can still miss a quote written without double quotes) | A teacher checking every quotation against the book |

**What we found.** Each piece of our idea exists somewhere, but not together:
- people built the dark-matter classifiers and one group drew a calibration plot, on clean data only;
- people showed accuracy drops when the simulation changes, and that domain adaptation wins it back;
- for a *different* task (estimating lens size, a number rather than a class), people showed
  domain adaptation also repairs the uncertainty;
- nobody we found measured confidence and "I don't know" behaviour for the dark-matter
  classes, step by step as images get more realistic.

So the gap is open but narrow. Our paper must cite those works and describe itself as a
careful measurement, not as a first or a new method.

**Calibration vs coverage.** For a classifier, *calibration* asks: of all images where it
said 80%, were 80% right? For a model that outputs a range for a number (a posterior),
*coverage* asks: does the true value fall inside the 68% range 68% of the time? Same idea,
different output type. That is why the regression papers count as "related" but not "done".

## 5 questions you should be able to answer

1. Why did we turn the literature search into scripts with saved results instead of just reading papers?
2. Prasha et al. 2025 shows a reliability diagram for a DeepLense classifier. Why does that not mean our idea is taken?
3. What is the difference between what Agarwal et al. 2024 and Swierc et al. 2024 showed and what we want to test?
4. A keyword scan found zero matches of "abstention" in a paper. What can and can't you conclude?
5. Why is the word "first" banned from our paper even though we found no paper doing exactly our study?

---

<details>
<summary>Answers (try first)</summary>

1. So the search is reproducible and auditable: anyone can re-run the dated queries, see every hit and every screening decision, and check our counts. It also lets the test suite verify that every quote is real and every reference resolves, which protects against invented or mis-remembered citations.
2. Their calibration plot is on clean, in-distribution test data for one model, and their paper lists domain shift as not addressed. Our question is how calibration and abstention change under controlled shifts and whether fixes restore them. They are the closest prior work and must be cited, but they did not measure under shift.
3. They showed that domain adaptation repairs the uncertainty of a *regression* output (Einstein radius, lens parameters) under one shift (adding survey-like noise). We test *classification* of dark-matter type, under several kinds of shift separately and combined, with several fixes, and we add abstention (risk-coverage).
4. Only that the word did not appear in the extracted text. The paper might describe the idea with other words, or in a figure or table that did not extract. A zero is a reason to look less hard, not proof of absence; that is why the closest papers were also read.
5. Our search has limits (arXiv plus a few web searches, no NASA ADS, keyword-based, done on one date), and new preprints appear every week. Claiming "first" needs a verified novelty check at submission time and evidence a reviewer cannot dispute; CLAUDE.md rule 6 forbids it otherwise. "We are not aware of prior work that…, as of <date>" is honest; "first" is a bet.

</details>
