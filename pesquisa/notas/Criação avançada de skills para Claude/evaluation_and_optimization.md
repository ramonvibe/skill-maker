# Evaluating and iteratively optimizing Claude skills (as of 30 Nov 2026)

**Source conventions**
- **[local]** = installed skill-creator, read-only, at `~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/`. Files are dated 2026-11-23, which is a sync date, not necessarily a release date. Line numbers refer to this copy.
- **[own calc]** = computed for these notes, with the assumptions stated. These are planning figures, not published results. Unless noted: two-sided α = 0.05, 80% power, and 95% Wilson intervals for proportions.
- arXiv numbers were read in the paper's own text (extracted from the PDF), in the relevant sections rather than cover to cover. "No CI found" means a keyword search of the text found none. It does not prove there is none.
- Anthropic blog posts, the OpenAI post and the NVIDIA page were read through a page-extraction tool. Check the wording before quoting them at length. The agentskills.io guides and the `plugin-evals` page came back as full text.
- **[secondary]** = original not read.
- No model-based evals were run. The local CLI is 2.1.333, and only `--help` was used. The detector replay below used a scratch copy with `subprocess.Popen` replaced, so `claude` was never launched.

## 1. How should trigger behavior be evaluated, and what are the limits of 20 queries × 3 runs?

### Takeaway
Use 20 × 3 as a development smoke test, not as evidence of reliability: even 10/10 independent positive queries only supports a recall of 72–100%. Skill-creator's "test" set picks the winner, so it is a **validation** set. Its detector also counts only the first tool call, does not record which competitor was chosen, and scores crashes as "did not trigger". Confirm the final description on new queries in a realistic skill catalog, recording every skill invoked.

### Cited Findings

**Official procedure**
- agentskills.io recommends about 20 queries (8–10 positive, 8–10 negative), 3 runs each as "a reasonable starting point", a 0.5 trigger-rate threshold, a ~60/40 stratified train/validation split that stays fixed, and about five iterations. Pick the best iteration by validation pass rate, then run 5–10 **fresh** queries as an honest check. Only train failures should guide edits, and adding keywords from failed queries is overfitting — [agentskills.io](https://agentskills.io/skill-creation/optimizing-descriptions)
- Good negatives are near-misses that share vocabulary but need something else. Good positives are ones where the link to the skill isn't obvious. Simple one-step requests may not trigger even a perfectly matching skill, because the agent can handle them alone — [agentskills.io](https://agentskills.io/skill-creation/optimizing-descriptions)
- Anthropic advises testing both when a behavior should and shouldn't occur, because one-sided evals lead to one-sided optimization — [Anthropic, 9 Jan 2026](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- OpenAI suggests 10–20 prompts to start, covering explicit, implicit, contextual and negative-control cases, then adding real failures — [OpenAI](https://developers.openai.com/blog/eval-skills.md) (the 22 Jan 2026 date is [secondary], from a search result)

**Catalog effects**
- When the skill listing exceeds its budget (1% of the context window by default), Claude Code drops descriptions, starting with the least-used skills. All names stay. Combined `description` + `when_to_use` text is also capped at 1,536 characters — [Claude Code skills docs](https://code.claude.com/docs/en/skills.md). This differs from the 1,024-character limit on the `description` field in the spec — [agentskills.io](https://agentskills.io/skill-creation/optimizing-descriptions)
- Skill-Use (79 skills, 177 tasks, 8 models) measures Trigger, Compliance and Boundary separately. Opus 4.7/4.8 trigger rates were 0.966/0.940 in Claude Code and 0.836/0.881 in Codex. Even when the skill triggered, the highest compliance score was 0.638. Scores and rankings depend on the harness — [arXiv 2608.04828](https://arxiv.org/abs/2608.04828)
  - Each Skill-Use task has one *relevant* skill, so its Trigger score is closer to recall than to precision. A keyword search found no near-miss or distractor arm and no repeated-run design.
- [secondary] A practitioner study reports 0 near-miss triggers in 972 runs, and says a session-start hook raised pooled firing from 15% to 62% — [Towards Data Science](https://towardsdatascience.com/a-session-start-hook-raised-claude-code-skill-firing-from-15-to-62/). The page returned 403, so these figures come from search summaries only and the method is unverified. Don't use them as a benchmark.

**Skill-creator's trigger detector: preliminary reading CONFIRMED, with additions [local]**

| Claim | Verdict | Code |
|---|---|---|
| The first tool call decides the result | **Confirmed.** Text or thinking can come first. A first tool other than `Skill`/`Read` returns `False` immediately. If it is `Skill`/`Read`, the result depends only on that call's input. A message that ends with no tool call is also `False`. The non-streaming fallback also returns at the first `tool_use` | `scripts/run_eval.py:133-154`, `157-168` |
| Doesn't report which competitor was chosen | **Confirmed.** The function returns only a `bool`. The output holds trigger counts and rates, not skill names | `run_eval.py:42`, `235-242` |
| Tests the real skill | **No.** It writes a temporary `.claude/commands/<name>-skill-<uuid>.md` containing the description and a stub body, and only that UUID name counts | `run_eval.py:51-68`, `147`, `152` |
| Runs are isolated | **No.** `claude -p` runs in the project root. Up to 10 workers (the default) create differently named copies of the same description there. Copies whose runs overlap can see each other, and choosing a sibling copy or the installed skill counts as a miss | `run_eval.py:53-68`, `85-91`, `198-211`, `264` |
| Errors are kept separate | **No.** Stderr is discarded. The 30 s default timeout, an empty or crashed run, and worker exceptions all become `False`. That lowers measured recall but makes **negative queries pass** | `run_eval.py:88`, `101-114`, `178`, `221-225`, `265` |

- Offline replay of synthetic events through the real function (scratch copy; no model call):

| Event sequence | Result |
|---|---|
| `Skill(target)`; or text, then `Skill(target)` | True |
| `Bash`, `ToolSearch` or `Read(input file)`, then `Skill(target)` | **False** |
| `Skill(competitor)`, then `Skill(target)` | **False** |
| Sibling copy with the same description; or the real installed skill name | **False** |
| No output | **False** |

  Source: [local] `scripts/run_eval.py:35-181`. The replay shows how the code handles each sequence. It doesn't show how often these sequences occur, or that the live CLI emits events in exactly this form.

**Skill-creator's optimization loop [local]**
- Test scores are hidden from the model that rewrites descriptions (`scripts/run_loop.py:193-208`), but the winner is the description with the highest `test_passed` (`216-219`). On a tie, Python's `max` keeps the earliest. This makes "test" a validation set, and the score reported for the winner is the same one used to pick it (`219`).
- The loop stops when every *train* query passes or after 5 iterations by default (`177-187`, `251`). Defaults are 3 runs, a 0.5 threshold, a 0.4 holdout and seed 42 (`24`, `252-254`).
- Each class's test count is rounded down (`37-38`). Running the split function gave 12 train/8 test for 10+10 queries, but 14/6 (33% test) for 9+9.
- Precision, recall and accuracy are printed only with `--verbose`. They aren't saved or used to pick the winner, and precision is reported as 100% when nothing triggers (`153-175`). Selection uses the number of queries passed.

**Trigger checks in `claude plugin eval`**
- A `tool_used: Skill` grader with `input_match` passes if that skill is invoked **at least once anywhere in the run**, which avoids the first-call problem. In a two-arm run it is an indicator, not part of the score, unless every grader would be excluded. A "must not invoke" check needs `min: 0`, `max: 0` and `arm: both` to be scored — [plugin-evals docs](https://code.claude.com/docs/en/plugin-evals.md)
- Each run loads **only the plugin being tested**. Personal and project skills, other plugins, memory and CLAUDE.md are absent — [plugin-evals docs](https://code.claude.com/docs/en/plugin-evals.md)

### Inferences

**Uncertainty at 20 × 3 [own calc]**
- If queries are the sample, report query-level intervals:

| Observed | 95% Wilson interval |
|---|---|
| 3/3 runs of one query | 44–100% |
| 7/8 | 53–98% |
| 8/8 (skill-creator's whole "test" set) | 68–100% |
| 10/10 | 72–100% |
| 18/20 | 70–97% |
| 30/30 (only if the units are independent) | 89–100% |
| 60/60 (only if the units are independent) | 94–100% |

- Repeated runs of one query are correlated. For 10 queries × 3 runs, effective n = 30/(1 + 2ρ): 30 at ρ = 0, 15 at ρ = 0.5, 10 at ρ = 1. These ρ values are illustrative. **Don't treat 30 runs as 30 independent prompts.**
- Passing 2 of 3 runs is a weak test of one query. With independent runs, a query that truly triggers 50% of the time passes 50% of the time. At 70% it passes 78%, and at 80% it passes 90%. Pass/fail also hides the difference between 2/3 and 3/3, so keep the raw rate.
- **Winner's curse:** take five equally good candidates, each with a true 75% chance per query, tested on 8 independent queries. The best observed score averages 91%, and there is a 41% chance that at least one gets 8/8 (10% for one candidate). This assumes independent candidates. Real candidates share queries, so the exact size of the effect will differ.
- **Zero false triggers:** the one-sided 95% upper bound is 26% for 0/10 independent negatives, 9.5% for 0/30 and 4.9% for 0/60. Showing a rate below 1% takes about 299 independent negatives with no failures.
- **Precision depends on how common relevant requests are.** With 90% recall and a 5% false-positive rate, precision is 95% in a 50/50 set, 67% when 10% of requests are relevant and 27% when 2% are. Report **recall and false-positive rate** first, then project precision to your real mix.
- **Same budget, better coverage:** for a population estimate, 30 distinct queries × 1 run usually beats 10 × 3, as long as the added queries are realistic. Use repeats to find unstable queries. Don't add repeats only to borderline queries and then pool them into the main estimate.

**Recommended protocol**
1. Write the routing boundary first: target, sibling skill, or no skill. Label ambiguous prompts "either" or leave them out of the main score. Have someone else check the labels if possible.
2. Group paraphrases and prompts from the same source into families, and **split by family** so paraphrases can't leak across splits. Cover explicit, implicit, contextual, typo-heavy, multi-step and long-context prompts, plus near-misses, sibling-skill prompts and cases where no skill is needed.
3. Use three sets: **train** (read failures), **validation** (choose the candidate) and **sealed held-out** (run once for the final candidate). If held-out results lead to another edit, that set becomes development data and you need a new one.
4. Test two environments: (a) isolated, for diagnosis; and (b) the **real catalog**, with the actual competitors, descriptions and listing budget. `plugin eval` covers only (a) by default. Competitors bundled in a *test-only* plugin can approximate (b), but their names and budget may differ from real use. For full fidelity, use a custom harness.
5. For each run, save the prompt ID and family, expected skill(s), first skill, **all** skills in order, turn of first invocation, completion status or error, model, CLI version, catalog hash, tokens and latency. Keep **errors separate** from "did not trigger", fix or rerun them under a rule set in advance, and report how many there were. Classify each valid run as target only, target plus an extra skill, wrong skill only, or none. Build a confusion matrix of expected vs chosen skill.
6. Report query-level macro recall and false-positive rate, raw counts, run-level variation, and intervals that resample **query families** (cluster bootstrap). With few families, or at 0% or 100%, the bootstrap can be misleadingly narrow, so use one prespecified result per family and an exact or Wilson interval. Compare versions on the same queries.

| Level | Queries × runs | Agent runs | What it supports |
|---|---|---|---|
| Smoke test | 6–10 × 1 | 6–10 | Finds wiring problems and obvious misses |
| Solo development | 20 (12 train/8 validation) × 3 | 60 per candidate; ≤300 for 5 | Choosing a direction |
| Solo release | 20 **fresh** (10+/10−) × 3, old vs new | 120 | Catches large failures. 10/10 still means 72–100% |
| Stronger release | 60 fresh (30+/30−) × 1, old vs new, plus a separate repeat study | 120 + repeats | 0/30 false positives gives an upper bound of about 9.5% |
| Benchmark | ≥100 independent positive and ≥100 negative families, several models/catalogs | ≥200 per configuration and version | 90/100 gives 83–95%; 0/100 gives an upper bound of about 3% |

- Skill-creator's default loop makes up to 300 trigger calls (20 × 3 × 5) plus up to 4 rewrite calls. Any over-length rewrite adds one more call ([local] `run_loop.py:79-208`, `improve_description.py`) [own calc].
- **Working around the detector without changing the installed skill:** use a purpose-built harness that parses the whole trace, or `plugin eval` for isolated checks. Setting `--num-workers 1` avoids overlapping clones *within one evaluator process*. It doesn't fix the first-call rule, error handling, stub skill or competition from the installed skill.
- **Stop** when the prespecified recall and false-positive targets are met on validation, after 2 candidates in a row with no useful gain, or after 5 candidates. Then run the held-out set once. These are practical defaults, not published thresholds.

### Gaps
- No primary study was found that estimates ρ, the false-negative rate of skill-creator's detector, or how often clones collide. Measuring these needs live runs, which were out of bounds.
- No rigorous benchmark was found that combines near-misses, several competing Claude skills and false-positive intervals. This was not an exhaustive search.

## 2. How should outcome evals be designed?

### Takeaway
Run the same tasks in fresh environments and compare the candidate with **no skill**, the **previous version** and, when making a causal claim about content, a **length-matched irrelevant skill**. The main result should include every run where the skill was *available*, whether or not it triggered. Filtering to triggered runs can create an effect that doesn't exist. Grade outcomes in code first, then use calibrated judges and blind human comparison for what code can't check.

### Cited Findings
- Anthropic recommends starting with 20–50 simple tasks drawn from real failures, isolating trials from a clean environment, combining code, model and human graders, reading transcripts, and usually grading the result rather than a fixed path. Capability evals start with low pass rates. Regression suites should stay near 100%. Saturated evals hide improvements — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Smaller starting points: Anthropic's authoring guide says to build at least **three** scenarios *before* writing much documentation, measure a no-skill baseline, and test with Haiku, Sonnet and Opus — [Claude docs](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices). agentskills.io starts with 2–3 cases and expands later — [agentskills.io](https://agentskills.io/skill-creation/evaluating-skills). These starter sizes help with iteration; they are not power calculations.
- agentskills.io recommends clean contexts, a no-skill baseline (or a snapshot of the old version for updates), scripts for mechanical checks, evidence for every PASS, human review, and recording tokens and time. Replace assertions that always pass in both arms, and investigate any that always fail in both — [agentskills.io](https://agentskills.io/skill-creation/evaluating-skills)
- Claude Code docs separate two questions: is the skill invoked when it should be, and is the output right when it is? They recommend fresh sessions with the skill on and off, because context left over from authoring hides gaps in the written instructions — [Claude Code skills docs](https://code.claude.com/docs/en/skills.md)

**Why a placebo arm matters**
- SkillsBench reports that curated skills raised pass rates from 33.9% to 50.5% (+16.6 pp), but says more context could explain part of the gain. It calls for random or irrelevant length-matched text and retrieval-only documentation as baselines — [arXiv 2602.12670](https://arxiv.org/abs/2602.12670)
- A component study of LLM-generated data-science skills (56 tasks, 9 model configurations) used a task-irrelevant control, token-matched to within 1%. Pass rates were 68.3% with no skill, 67.5% with the full skill and 66.9% with the control. Full − control was **+0.6 pp (95% CI −2.2 to +3.4; p = 0.775)**. Control − no skill was −1.4 pp (−3.4 to +0.6; p = 0.311). Cells used a 2-of-3 majority vote — [arXiv 2607.07504](https://arxiv.org/abs/2607.07504)
  - Limits: the skills were LLM-written, broad, and added to prompts rather than selected through native discovery. A non-significant difference isn't proof of equivalence, and this doesn't show that expert-written skills don't help.
- SkillCenter compared baseline, 3 retrieved skills and 3 length-matched irrelevant skills. Retrieval never beat the placebo. For Claude Haiku 4.5 (n = 1,979), pass rates were 87% baseline, 83% retrieved (p < 0.001 vs baseline) and 84% placebo. On separate tasks built around conventions that can't be guessed, baseline, placebo and keyword retrieval all scored 0%, while the needed skill scored 72–100% — [arXiv 2607.07676](https://arxiv.org/abs/2607.07676)
  - Those tasks were deliberately built to need the skill. They show what is possible when knowledge is missing, not the typical gain.

**Don't filter to runs that triggered**
- A critical review shows that pairing by task does **not** remove selection bias when you filter on a trigger in the treated run. In its example the skill has no effect, but conditioning on the trigger with independent controls produces an apparent +0.50 effect. It advises reporting trigger strata as diagnostics, along with how runs are paired, variation between runs and each arm's budget — [arXiv 2609.33153](https://arxiv.org/abs/2609.33153)
- Counting "regressed" tasks from a few runs is also biased. If both arms have a true 50% pass rate and 3 independent runs, the treated arm scores lower on 22/64 = **34%** of tasks by chance. More tasks make that figure more stable but don't remove the bias — [arXiv 2609.33153](https://arxiv.org/abs/2609.33153)

**Environment effects**
- On Terminal-Bench 2.0, resource configuration alone moved scores by 6 pp (p < 0.01) between the most- and least-resourced setups. Anthropic says leaderboard gaps below 3 pp deserve skepticism until configurations are documented and matched — [Anthropic, 5 Feb 2026](https://www.anthropic.com/engineering/infrastructure-noise). This is a warning about leaderboards, not a universal significance threshold for skills.

**What the installed skill-creator does [local]**
- The with-skill subagent is **given the skill path**, and the baseline is not (`SKILL.md:187-202`). This measures how well a supplied skill works, not whether Claude would select it. Triggering needs its own test.
- `scripts/aggregate_benchmark.py:271-315` pools runs within each arm, then reports mean ± SD and the difference in means. It does not compute paired per-task differences, intervals or tests. Tasks with more runs carry more weight, and a missing `pass_rate` becomes 0 (`222`).

### Inferences

**Which comparisons to run**

| Arm | Question it answers | When |
|---|---|---|
| A. No skill | Is it worth having at all? | New skills, new models, retirement |
| B. Previous version | Is the edit better? | Every release of an existing skill |
| C. Candidate, native discovery | What will users get? | **Main deployment result** |
| D. Length-matched irrelevant skill | Is it the content or just extra text? | When claiming the content works |
| E. Candidate explicitly invoked | Is the body useful once loaded? | Diagnosis, beside C |
| F. Plain documentation, same facts | Does the skill format add value? | Research |

- **Design the placebo around the question.** For a *content* test, deliver the candidate and placebo the same way, so both bodies load. Match rendered token count, structure, files and load point. A placebo with an irrelevant *description* usually won't trigger, so it doesn't control for body length. Giving it the target's description with an irrelevant body controls for body length but tests a mislabeled skill. Use it only in a sandbox, and say so. Remove useful hints and contradictory instructions from the placebo.
- **Main analysis:** C − B or C − A over *all assigned tasks* (similar to intention-to-treat). Report trigger rate, compliance and success among triggered runs separately, as diagnostics.
- **Isolation:** use a new session, workspace and HOME or container for each trial. Pin the model, effort, CLI, tools, permissions, dependencies, catalog, limits and prompt. Randomize or interleave arms to reduce time-of-day and rate-limit effects. Keep answer keys, graders, old outputs and authoring chats where neither agent nor optimizer can read them. A subagent has a fresh conversation, but shared files can still leak.
- **Grader order:** (1) state-based checks in code, such as tests, schemas, calculations, rendering and safety rules; (2) a narrow binary LLM rubric for each remaining criterion; (3) blind pairwise human review. Test graders on known-good, known-bad, empty and "looks right but is wrong" outputs. Don't score only "followed the skill", because the no-skill arm loses by construction.
- **Review transcripts:** read all of them in a small pilot. At scale, read all critical failures and arm disagreements, plus a **random** sample of passes. Tag each problem as routing, missing knowledge, ignored instruction, bad instruction, tool or environment, grader, or ambiguous task. Look for answer leakage and harmful shortcuts. Use transcripts to diagnose problems; don't change grades after seeing which arm produced them.
- **Failures:** separate agent failures, including exceeding a fixed budget (normally outcome failures), from infrastructure errors. Fix the retry rule in advance, apply it equally to all arms and report every exclusion. Don't drop slow or failed runs only from the candidate arm.
- **Cost and speed:** report success, total tokens (including cache use, subagents and retries), dollars or quota, median and p90 latency, turns, tool calls and human review time. With 10–20 runs, p90 is only descriptive. Cost per success = total cost ÷ successes. It is undefined with no successes, so keep total cost beside it. Fixed-budget and open-budget results answer different questions.
- **Example release rule (set your own margins first):** no critical safety failures; a positive paired effect whose interval excludes 0 if you claim improvement, or a lower bound above −5 pp if you claim "no worse"; and cost within the agreed cap. Otherwise the result is **inconclusive**, which is different from "no effect". Zero critical failures in a small sample doesn't show they are rare.

| Level | Design | Main agent runs | Appropriate claim |
|---|---|---|---|
| Debug | 3 tasks × 1 × 2 arms | 6 | Finds obvious problems |
| Solo iteration | 10 tasks × 3 × 2 | 60 | Finds very large effects |
| Solo release | 20–30 fresh tasks × 3 × 2 | 120–180 | Finds large effects (see section 3) |
| Content attribution | 30 tasks × 3 × 3 (candidate, placebo, no skill) | 270 | Exploratory unless the expected effect is large |
| Rigorous | 100+ independent tasks × 3–5 × 2–4 arms, repeated per model | 600–2,000+ per model | Moderate effects, based on a pilot power analysis |

- On a tight budget, spend runs on new, realistic tasks and deterministic checks before adding arms. Run the placebo arm only once the candidate beats no skill.

### Gaps
- No well-powered, independent placebo study of expert-written, **natively discovered** Claude skills was found.
- No universal quality, cost or latency margin exists. It depends on how costly failure is and how often the skill is used.

## 3. Which statistics and sample sizes suit small, stochastic evals?

### Takeaway
Treat the **task** as the main unit, pair versions by task, and report the effect with an interval. Repeats reduce within-task noise but don't replace new tasks. In the planning example below, 20 tasks × 3 runs per arm detects only about a 23-point gain, and a 15-point gain needs about 49 tasks × 3. Very small suites can catch bugs but can't confirm modest improvements.

### Cited Findings
- "Adding Error Bars to Evals" recommends standard errors, clustering related questions, **paired question-level differences** and power analysis. Its planning formula is n = (z₁₋α/₂ + z₁₋β)² × (ω² + σ²A/K_A + σ²B/K_B) / δ², where ω² is the variance of the true per-question difference, σ² is within-question variance and K is the number of samples per question — [arXiv 2411.00640](https://arxiv.org/abs/2411.00640)
- With ω² = 1/9 and no sampling noise, detecting 3 pp takes about **969** independent questions. In another example with 198 questions, going from K = 1 to 10 lowers the minimum detectable effect from 13.2% to 7.5% — [arXiv 2411.00640](https://arxiv.org/abs/2411.00640). Recalculating gave 968.998, and 13.27% and 7.57%. The small differences in the second example look like truncation. The paper calls these inputs fictional but reasonable.
- pass@k is the chance of **at least one** success in k tries, and pass^k is the chance that **all k** succeed. With a 75% success rate per trial, pass^3 is about 42% — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- SkillsBench uses 3 trials per task and condition, and its appendix describes binomial Wald intervals for rates — [arXiv 2602.12670](https://arxiv.org/abs/2602.12670). Wald intervals can behave poorly near 0% or 100%, and treating repeats as independent ignores task structure (methodological note, not a claim from that paper).

### Inferences

**Minimum detectable effect [own calc]:** Miller formula, equal K per arm, ω² = 0.04 (the true per-task effect has an SD of 20 pp), σ² = 0.15 per run in *each* arm (p(1−p) = 0.15 at p ≈ 0.18 or 0.82), independent tasks. Replace these invented inputs with pilot estimates, and stress-test them, because pilot variances are noisy too.

| Tasks × runs per arm | Total runs, 2 arms | Detectable difference |
|---|---|---|
| 10 × 3 | 60 | 33 pp |
| 20 × 3 | 120 | 23 pp |
| 60 × 1 | 120 | 21 pp |
| 30 × 3 | 180 | 19 pp |
| 30 × 5 | 300 | 16 pp |
| 50 × 3 | 300 | 15 pp |
| 100 × 3 | 600 | 10.5 pp |

| Target gain | Tasks at K=1 | K=3 | K=5 | K=10 |
|---|---|---|---|---|
| 20 pp | 67 | **28** | 20 | 14 |
| 15 pp | 119 | **49** | 35 | 25 |
| 10 pp | 267 | **110** | 79 | 55 |
| 5 pp | 1,068 | **440** | 314 | 220 |

- Worked example for 15 pp at K = 3: (1.960 + 0.842)² × (0.04 + 0.15/3 + 0.15/3) / 0.15² = 7.849 × 0.14 / 0.0225 = 48.8, so **49 tasks**, or 294 runs across both arms. With ω² = 0.01 or 0.09, the answer is 39 or 67 tasks.
- The formula uses a normal approximation, so rows with about 20–30 tasks or fewer are rough. Simulate them instead of trusting the rounding. Clustered tasks need more.
- 60 × 1 and 20 × 3 cost the same, and 60 × 1 gives a slightly smaller detectable effect (21 vs 23 pp) and wider coverage. 20 × 3 can measure task-level flakiness, which 60 × 1 can't. If each new task costs a lot to write, a few repeats may be worth it.

**One prespecified binary result per task and arm (McNemar planning, normal approximation) [own calc]**

| Candidate-only wins / baseline-only wins | Net gain | Tasks needed |
|---|---|---|
| 35% / 5% | 30 pp | 33 |
| 25% / 5% | 20 pp | 57 |
| 20% / 5% | 15 pp | 85 |
| 25% / 10% | 15 pp | 120 |
| 15% / 5% | 10 pp | 155 |
| 20% / 10% | 10 pp | 234 |

- Two designs with the same net gain can need different sample sizes, because the number needed depends on how often the arms disagree. With one result per task, an exact two-sided McNemar/sign test needs at least **6** disagreements, all in one direction, to reach p < 0.05 (p = 0.031; with 5, p = 0.0625). Don't run McNemar on all task × run rows as if they were independent.
- For comparison, an *unpaired* test of 60% vs 75% with independent binary observations needs 152 per arm.

**How to analyze the results**
1. Compute dᵢ = mean(candidate runs on task i) − mean(baseline runs on task i). Report the mean dᵢ, so each task counts equally unless you set usage weights in advance.
2. Get a 95% interval from a paired bootstrap over tasks, or over families if tasks are related. Keep all of a task's runs together, and resample runs within tasks if you also model run-level sampling. Bootstrapping 3–10 tasks doesn't create missing information. With very small samples, show every task, use a prespecified exact test for single paired binary results, or a paired randomization test if its exchangeability assumption fits, and label the result exploratory. For larger mixed designs, consider a mixed-effects or hierarchical model. Check its assumptions and run a sensitivity analysis.
3. Report raw counts, the per-task distribution, the effect, the interval, all candidates tried, errors and exclusions. A paired interval is more useful than checking whether two separate intervals overlap.
4. Choose one main metric, and one main comparison or a correction for several. Treat subgroups as exploratory. Five independent looks at α = 0.05 give a 22.6% chance of at least one false alarm (1 − 0.95⁵) [own calc]. Repeated looks at the *same growing dataset* are correlated, so that exact figure doesn't apply, but checking without correction still inflates errors. Use a fixed sample size or a sequential design set up in advance.

**Reliability: pass@k vs pass^k [own calc]**
- If trials within a task are independent with a 75% success rate, pass@3 = 98.4% and pass^3 = 42.2%. At k = 10 they are about 100% and 5.6%. Use pass@k only if users really get k tries **and** a reliable way to pick the good result. Use pass^k when every attempt must work. Always report pass@1 too.
- Compute this per task, then average. If half the tasks always pass and half pass 50% of the time, the pooled rate is 75%. Raising that to the third power gives 42%, but the average per-task pass^3 is **56%**.
- With n ≥ k independent trials and s successes, the unbiased estimate of pass^k for one task is C(s,k)/C(n,k). For 4/5 at k = 3 that is 4/10 = 40%, while the plug-in estimate 0.8³ is 51%. With n = k = 3 it can only be 0 or 1 for each task, so it is very noisy. Average it across tasks, and resample **tasks** for the interval. Three trials can't show that one task is reliable.

**"No worse" and retirement need more data [own calc]:** with the same variance and K = 3, if the true difference is zero:
- A one-sided non-inferiority test (α = 0.05, 80% power) needs about **87 tasks** for a 10 pp margin or **347** for 5 pp.
- A ±10 pp TOST equivalence test needs about **120 tasks**.
- "p > 0.05" doesn't show that two versions are equivalent.

**Stopping rules:** set the sample size, minimum useful gain, budget and decision rule in advance. During development, stop after 5 candidates, after 2 in a row without a useful validation gain, when the budget runs out, or when the remaining failures come from the tasks or graders. At confirmation, ship, reject or call the result inconclusive. To add data, use a sequential plan made in advance or a new confirmatory test. The limits of 5 and 2 are practical choices, not statistical guarantees.

### Gaps
- No general ω², σ² or intra-task correlation values were found for Claude skills. Run a pilot that resembles the real tasks and check sensitivity. Don't use the pilot's observed effect as the expected effect.
- These figures don't cover judge error, changing models or tasks that don't represent real use. A narrow interval can still be precise about the wrong thing.

## 4. How reliable are LLM judges, and how should creative work be evaluated?

### Takeaway
LLM judges help with narrow, calibrated criteria, but they can't replace running a skill to see whether it works. In one study, an unguided judge choosing between skills from their **text** was right 46.4% of the time, and only 15.8% on the pairs with the biggest performance gaps. For creative work, use code for hard constraints, then **blind pairwise review by the target audience or experts**. Use LLMs for triage, not as the final judge of taste or fun.

### Cited Findings

**Reading a skill doesn't reveal whether it works**
- On 151 pairs of model-generated skills, an unguided GPT-5.4 judge picked the better-performing skill 46.4% of the time, or **15.8%** when the gap was ≥5 pp. A validated 3-part rubric (failure mechanisms, actionable specificity, high-risk action blacklist) raised overall accuracy to 73.8%. Used to guide skill generation, it averaged +1.55 pp and helped in all 9 cells, while a generic plausibility rubric averaged −0.59 pp — [arXiv 2605.23899](https://arxiv.org/abs/2605.23899)
  - The rubric came from high-gap pairs and was then tested on the **same 151 pairs**, so 73.8% may be optimistic. The downstream results are separate evidence, but these skills were placed in the system prompt, so native triggering wasn't tested.

**Known judge biases**
- **MT-Bench (2023 models):** GPT-4 agreed with humans 85% of the time and humans agreed with each other 81%, both excluding ties. In a hard test with similar answers, GPT-4's choice stayed the same in only 65.0% of cases when the order was swapped. A padded, repetitive-list answer fooled GPT-4 in 8.7% of cases and GPT-3.5 and Claude-v1 in 91.3%. Reference-guided grading cut math-grading failures from 70% to 15%. The authors couldn't determine whether self-enhancement bias was present — [arXiv 2306.05685](https://arxiv.org/abs/2306.05685). These figures are for old models, not current Claude.
- **Position:** a study of 15 judges and more than 150,000 evaluation instances found that position bias isn't random. It varies by judge and task and depends strongly on the quality gap. Prompt component length had only a weak effect **on position bias** — [arXiv 2406.07791](https://arxiv.org/abs/2406.07791). That finding is not about verbosity bias.
- **Self-preference:** in the models tested, GPT-4 recognized its own text with 73.5% accuracy. When models were fine-tuned, self-recognition and self-preference rose together linearly — [arXiv 2404.13076](https://arxiv.org/abs/2404.13076)
- **Biased scores:** the raw pass rate from an imperfect judge is biased. Lee et al. correct it using sensitivity and specificity from human-labeled examples and include calibration uncertainty in the interval — [arXiv 2511.21140](https://arxiv.org/abs/2511.21140)
- Anthropic recommends calibrating LLM judges against human experts and offering an "Unknown" option — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- In `claude plugin eval`, an `llm` grader passes when at least 2 of 3 votes pass. The docs warn that judge variation increases with longer text, recommend code checks for long files, and suggest suspecting the judge if the skill fires but Δ is negative — [plugin-evals docs](https://code.claude.com/docs/en/plugin-evals.md). Repeated votes reduce random variation but not a bias all the votes share.
- Skill-creator's blind comparator hides which skill produced each output, but it writes its rubric **after reading both outputs** (`agents/comparator.md:20-58`) and is told to be decisive because "ties should be rare" (`85`). A keyword search of that file found no instruction to swap the order — [local]. A custom caller could still randomize or swap A/B.

**Creative work, design and games**
- A 2026 study of WritingPrompts stories compared blind human and LLM ratings across 11 dimensions. Judges systematically preferred AI-written stories. The strongest judge-human correlation was only τb = 0.31 (Elaboration). Creativity reached 0.23 and Surprise 0.01 (p = 0.867) — [arXiv 2608.23705](https://arxiv.org/abs/2608.23705)
- AesEval-Bench tested whether vision-language models can judge graphic design. The best non-reasoning model on aesthetic judgment, GPT-5, reached 72.5% accuracy, and reasoning models did no better — [arXiv 2603.01083](https://arxiv.org/abs/2603.01083). These are curated tasks, not real client or player preferences.
- In GameUIAgent, the same VLM judge had only "fair" repeatability by the paper's guideline (ICC = 0.555, 49 designs × 3 runs). Agreement **between** VLMs was near zero (ICC = 0.021, Krippendorff's α = −0.088, 20 designs). Scores fell in a narrow range, and there was no human expert study — [arXiv 2603.14724](https://arxiv.org/abs/2603.14724). Repeatability doesn't mean a judge is right.
- On VideoGameQA-Bench, the best vision-language models reached up to 82.8% on image glitch detection and 78.1% on video. Visual regression and precise glitch timing were hard, and useful bug reports covered up to 50% of real-world glitches — [arXiv 2505.15952](https://arxiv.org/abs/2505.15952). This measures bug finding, **not fun, balance or art quality**.

### Inferences

**Calibrate and control the judge**
1. Freeze a rubric with one observable criterion per question, PASS/FAIL/UNKNOWN examples and required evidence. Give the judge references or code results where useful. Treat the outputs as untrusted text, because they may contain instructions aimed at the judge.
2. Have humans label real and borderline outputs without seeing which arm they came from. Include enough known passes **and** failures from each arm, task type and failure type. Use development labels to write the rubric and **separate** labels to measure it. Report the confusion matrix, sensitivity, specificity, Unknown rate and human agreement. Raw agreement can look high when nearly everything passes. Even 18/20 correct on one class means 70–97%, and 90/100 means 83–95% [own calc].
3. For pairwise judging, use both A/B and B/A order. Count a win only if both agree, and report disagreements as ties or unresolved. Allow ties. Remove names, paths, logs and other clues, but don't rewrite content in ways that change quality. Style can still reveal the source.
4. Control length without cutting useful work: set the same output budget in advance, score completeness separately from concision, and add pairs where only verbosity changes. Check whether length predicts verdicts on those pairs. Don't regress away length if the skill is meant to change it.
5. Use a different model family from the generator if possible, or at least a second judge, and send disagreements to humans. Different families can still share biases. Version the judge, prompt and rubric. Recalibrate after any change, and re-grade saved outputs to separate judge drift from agent drift.
6. With known sensitivity (Se) and specificity (Sp), corrected pass rate = (observed + Sp − 1)/(Se + Sp − 1). For Se = 0.9 and Sp = 0.7, observed 80% becomes 83.3%, and observed 60% becomes 50% [own calc]. Use an interval that includes calibration error. The correction becomes unstable when Se + Sp is close to 1. Judge error can differ by arm, for example if the skill changes length or style. If so, calibrate **each arm separately** or use human labels. A single correction can distort the comparison. Independent calibration of each arm doesn't replace a paired analysis of the final difference.

**Creative and game skills: a practical protocol**
- **Hard checks:** does it build, run, load assets, finish and reload saves? Check frame-time budget, softlocks, collisions, resolution, accessibility, palette or file limits, and rights or provenance. Use automated playthroughs for bugs and regressions, but don't use bot completion as a measure of fun.
- **Brief:** set the audience, genre, references, constraints and priorities before looking at outputs. Score brief fit, originality, coherence, readability or usability, emotional effect and craft separately. Don't let a polished screenshot hide poor gameplay.
- **Outputs:** use the same briefs, assets, engine, time, budget and number of attempts for each arm. Use the first result, or choose the best of k by the **same blind procedure** in both arms and count the selection cost. Save every attempt. Don't handpick favorites.
- **Blind comparison:** randomize the order and let reviewers choose A, B or tie, plus confidence, reason and any unacceptable defect. For interactive work, people must **play** it. Balance the order, allow rest and account for learning between versions. If trying one version spoils the other, use different players for each version and plan for a larger unpaired study.
- **Who reviews:** use experts for craft and target players for enjoyment, clarity and difficulty. For games, record completion, deaths or retries, time to understand, quitting and places players get confused, plus a short interview. Define "good" for each metric in advance, because longer play can mean either fun or frustration.
- **Solo developer:** hide the source and shuffle 10–20 pairs. If possible, wait a day and repeat a few to check your own consistency. Use this to guide development. It measures *your* preference, not the market's. Before release, add target users.
- **How many comparisons [own calc]:** these are for an exact two-sided sign test on independent briefs, with one decisive result each:

| True candidate preference | Decisive pairs for 80% power |
|---|---|
| 60% | 210 |
| 65% | 97 |
| 70% | 54 |
| 75% | 35 |
| 80% | 23 |

- Winning 15/20 gives p = 0.041, while 14/20 gives p = 0.115. This test leaves out ties, so report them and plan for extra pairs. Decide in advance how ties count. For broad claims, sample **both briefs and reviewers**. Ten reviewers rating one pair aren't ten independent tests of the skill. Use a crossed mixed-effects model for larger studies.
- Keep variety as a goal. Compare outputs across many briefs to catch a house style, and use human review of whole sets as well as any similarity metric. Higher average preference can come with more repetition.

### Gaps
- No controlled study was found showing that a Claude skill improves game fun, balance or art quality, and no validated LLM judge for those goals. The protocol above is inferred from adjacent evidence.
- The GameUIAgent authors themselves say how their VLM scores relate to professional judgment is unestablished. Don't use VLM scores as a release gate without local calibration.
- The older judge-bias numbers don't give a current error rate for Claude judges.

## 5. Which automated creation or optimization methods have evidence, and what safeguards matter?

### Takeaway
The best-supported pattern is **reflect on real runs → make small edits → accept only gains on validation → audit for leaks → confirm on sealed tests**. SkillOpt, SkillEvolver, SkillBoost and Skill∞ report promising results on skills. GEPA and ACE mainly support the underlying prompt and context methods. Most of the evidence comes from the methods' own authors, often without intervals for the main comparison, and depends heavily on model, harness and task. One-shot skill generation is much less reliable.

### Cited Findings

| Method | What it does | Main reported result | Limits |
|---|---|---|---|
| **Experience distillation** — [2605.23899](https://arxiv.org/abs/2605.23899) | Extracts patterns from runs, then merges them into a skill. 1:1 train/test split, 3 evaluation runs, 5 domains | 75% of extractor-target-domain cells improved and **25% got worse**. Pools with only failures were consistently worst | Skill injected into the system prompt. The best success/failure mix depended on domain. The strongest task model wasn't necessarily the best skill writer |
| **GEPA** — [2507.19457v2](https://arxiv.org/abs/2507.19457) (ICLR 2026) | Reflects on runs, tests changes on minibatches and keeps a Pareto set of candidates | On 6 tasks, beat GRPO by 6% on average (up to 20%) with up to 35× fewer rollouts. Beat MIPROv2 by more than 10% | Optimizes prompts in compound AI systems, not native skill triggering or multi-file skills. Its final pick uses D_pareto, so it needs separate test data |
| **ACE** — [2510.04618v3](https://arxiv.org/abs/2510.04618) (ICLR 2026) | Separate generator, reflector and curator roles. Adds small structured updates instead of rewriting everything | +10.6% on agent tasks and +8.6% on finance vs strong baselines | Evolving context isn't a native skill. Without reliable feedback, ACE can get **worse**. Long context also has a cost |
| **SkillOpt** — [2605.23904v2](https://arxiv.org/abs/2605.23904) | Limits edit size, accepts only strict validation gains, remembers rejected edits and makes slower epoch-level updates | Best or tied in all 52 cells. GPT-5.5 gained 19.1 points over no skill in Claude Code (an average). Final skills were 379–1,995 tokens (median about 920) after only 1–4 accepted edits | Needs reliable automatic scoring and optimization runs. Keyword search found no CI. The authors credit the gate, but the ablation passages read **don't isolate removing it** |
| **SkillEvolver** — [2605.10500](https://arxiv.org/abs/2605.10500) | Uses a meta-skill to deploy candidates to fresh agents and revise them, with a separate auditor | On 83 SkillsBench tasks with Opus 4.6 in Claude Code: 56.8%, vs 43.6% for curated skills and 29.9% with no skill | One main model/harness setup. Training variants can differ from validation tasks. Keyword search found no CI |
| **SkillBoost** — [2607.26643v4](https://arxiv.org/abs/2607.26643) (24 Nov 2026) | Locates faults, tries varied fixes and accepts gains only within a regression limit | Beat SkillOpt in all 20 model-benchmark pairs tested (mean +8.97 points; paired t-test p = 1.92×10⁻⁵) | The 20 pairs share models and benchmarks, so they aren't fully independent. The test measures consistency across settings, **not per-question uncertainty**. It is a very recent preprint |
| **Skill∞** — [2610.35434v1](https://arxiv.org/abs/2610.35434) | Optimizes task skills **and its own meta-skill**, using native discovery, independent review and a limited search budget | On 83 SkillsBench tasks with Codex + GPT-6 Luna: 60.7%, vs 56.4% human-curated, 54.5% SkillEvolver, 48.0% SkillCreator and 45.5% no skill | Not tested with Claude in the results read. Needs reliable automatic verifiers, and nothing forces the meta agent to follow its procedure. Keyword search found no CI |

**A closer look at Skill∞**
- Without self-improvement it scored 55.9%, so the reported ablation gain is 4.8 pp. This is about **one transferred meta-skill**. It does not show unlimited recursive improvement — [arXiv 2610.35434](https://arxiv.org/abs/2610.35434)
- The SkillCreator baseline (48.0%) was a version of Anthropic's skill-creator adapted to run **without human interaction** — [arXiv 2610.35434](https://arxiv.org/abs/2610.35434). It doesn't measure skill-creator's normal human-in-the-loop process.
- Optimizing one task skill used about **8.7M input and 66k output tokens** on average, with at most 4 candidates. Improving the meta-skill cost about as much as 11 task-skill optimizations — [arXiv 2610.35434](https://arxiv.org/abs/2610.35434). Without cache and pricing details, this can't be converted reliably into Claude costs or quota.
- On tasks the no-skill agent already solved (Category A, baseline ≥80%), Skill∞ scored 90.9% vs 95.2% with no skill. On tasks neither the no-skill agent nor curated skills solved (Category D), it reached 30.5% — [arXiv 2610.35434](https://arxiv.org/abs/2610.35434). The groups were defined using the baseline results, so regression to the mean may explain part of both patterns. The Category A drop is a warning sign, not proof of harm.
- Skill∞ and SkillEvolver report different orderings for SkillEvolver and curated skills (54.5% vs 56.4%, and 56.8% vs 43.6%) — [Skill∞](https://arxiv.org/abs/2610.35434); [SkillEvolver](https://arxiv.org/abs/2605.10500). The models and harnesses differ, so this doesn't refute either paper, but it does limit how far their rankings generalize.

**Failure modes**
- **One-shot generation:** in SkillsBench, self-generated skills scored **8.1–11.5 pp below no skill** on all three harness configurations tested. That comparison has caveats, including different reasoning effort for the Claude Code runs — [arXiv 2602.12670](https://arxiv.org/abs/2602.12670)
- **Answer leakage:** SkillsBench's clearest self-generated win (1.0 vs 0.0 for the curated skill, in Claude Code) came from a skill written inside the graded sandbox. It listed the exact faulty components and every test ID the verifier checked. The authors call it an answer key, not reusable knowledge — [arXiv 2602.12670](https://arxiv.org/abs/2602.12670)
- **Confident errors:** another generated skill hard-coded the wrong unit conversion, making results wrong by a factor of 1,000. The authors also note that this task's verifier was later patched, so don't treat its score as clean evidence — [arXiv 2602.12670](https://arxiv.org/abs/2602.12670)
- **Context collapse:** in an ACE case study of full rewrites, the context shrank from 18,282 to 122 tokens in one step. Accuracy fell from 66.7 to 57.1, below the 63.7 no-context baseline — [arXiv 2510.04618](https://arxiv.org/abs/2510.04618)
- **Overfitting, where sources disagree:** SkillOpt says validation checkpoints track test performance and its gate tends to choose skills that generalize — [SkillOpt](https://arxiv.org/abs/2605.23904). SkillBoost reports that SkillOpt and Trace2Skill show consistently large negative test-minus-train gaps — [SkillBoost](https://arxiv.org/abs/2607.26643). The setups differ, and SkillBoost is a competing method. A train-test gap also isn't a measure of validation-set overfitting. A validation gate is useful but doesn't replace a sealed test.
- **Skills that are never used:** SkillEvolver checks for "silent bypass", where a plausible skill is never invoked — [arXiv 2605.10500](https://arxiv.org/abs/2605.10500). Skill∞'s reviewer rejects candidates that don't activate, aren't usable or make no real change — [arXiv 2610.35434](https://arxiv.org/abs/2610.35434)
- **Growing libraries:** across 34k real-world skills, benefits shrank as retrieval became more realistic, approaching the no-skill baseline in the hardest settings. Query-specific refinement helped when the initial skills were relevant and good enough — [arXiv 2604.04323](https://arxiv.org/abs/2604.04323). In SkillCenter, keyword-retrieved skills never beat a length-matched placebo on general tasks — [arXiv 2607.07676](https://arxiv.org/abs/2607.07676). More skills don't guarantee better results.

### Inferences
- **How strong is the evidence?** It supports *careful iteration using real outcomes*. It is weaker for one-shot generation, and limited for recursive self-improvement or libraries that keep improving over the long term. Published gains aren't forecasts for a particular Claude skill.
- **Skill∞'s 4.3 pp lead over curated skills:** a rough unpaired calculation, treating all 83 × 5 = 415 trials per arm as independent, gives a 95% interval of **−2.4 to +11.0 pp** (SE 3.42 pp) [own calc]. Because the tasks are shared, this isn't the right analysis and **can't prove or disprove significance**. With per-task results, a paired task-level interval could be narrower or wider. The published summary isn't enough to calculate it.
- **ACE and SkillOpt teach complementary lessons:** make small, traceable edits instead of full rewrites, but don't assume a bigger skill is better. For skills, keep SKILL.md short, put details in linked references, test removals as well as additions, and reject unexplained shrinkage or growth. This hybrid approach is an inference, not a tested combined method.

**Recommended optimization loop**
1. **Freeze and separate:** version the starting skill, tasks, graders, model, harness, catalog and budget. Split related tasks by family into train, validation and sealed test. Keep validation answers and all sealed-test material away from authoring agents. Enforce this with file permissions or a separate evaluator, not just instructions. Check old logs, caches and fixtures too.
2. **Establish the baseline:** measure no skill and the current skill. If the baseline already meets the target, stop unless cost or preference compliance still needs work.
3. **Diagnose:** review both successes and failures from train. Give each proposed lesson supporting run IDs, the conditions where it applies, a counterexample or boundary, and how it was checked. Don't save a rule based on one unexplained failure. Deterministic safety requirements are an exception, but verify them separately.
4. **Edit:** test 1–2 hypotheses per candidate, starting with about 1–4 local add, replace or **delete** edits. Say what should improve and what might regress. Keep rejected edits and their scores so they aren't repeated. The 1–4 limit is a practical default; SkillOpt's 1–4 refers to **all edits accepted over a full optimization**, not edits per candidate.
5. **Audit in a fresh context:** look for copied prompts, names, constants, answers or grader details; unsupported claims; hidden dependencies; unused files; contradictions; unsafe actions; and bloat. Search for exact matches and test changed names, values and file layouts. An LLM audit can miss leaks, so enforce access boundaries too.
6. **Gate:** compare the candidate and current version on train to catch obvious failures, then on validation. Require a real gain, no critical failures, no unacceptable regression in protected groups and an acceptable cost. A strict numerical gain on a tiny noisy validation set isn't proof: use repeats and a minimum useful gain, or label the candidate provisional. Keep the current version on a tie unless the goal is simplification and **non-inferiority** has been shown.
7. **Confirm once:** freeze the code and choice, then compare with the current version and no skill on the sealed test. Add a placebo if claiming the *content* caused the gain. Keep any sealed failure in the report. Any fix starts a new cycle with a new sealed set.
8. **Release gradually:** version changes, keep rollback simple, monitor real failures and review costs. Get consent before using user data, remove sensitive content, check lessons before reuse, and don't let one user's data leak into a shared skill. Never let production feedback update the live skill automatically.

| Risk | Safeguard |
|---|---|
| Overfitting | Family-level splits, limited candidates, fresh or rotating tests, variation tests |
| Answer leakage | Separate evaluator, restricted files, fresh workspaces, leak scans, audits |
| Context collapse or bloat | Small diffs, size and section checks, rollback, deletion tests |
| Regressions | Protected task groups, paired deltas, repeats, critical-failure gates, staged rollout |
| Learning from bad feedback | Verified outcomes, saved evidence, human review when feedback is subjective |
| Reward hacking | Read-only graders outside the optimization loop, independent checks, transcript review |
| Library clutter | Add only after reuse on new tasks; deduplicate, test routing conflicts, retire unused skills |

- **Library rule:** before adding a skill, require at least two independent real use cases (a practical default, not a statistical threshold), a clear routing boundary, gains on fresh tasks, acceptable effects on sibling-skill routing, provenance, an owner, dependencies and a review date. Prefer improving or merging an existing skill when the boundaries overlap. Keep the original evidence, so consolidation doesn't repeatedly summarize earlier summaries.
- **Budget:** start with reflective manual edits and 3–5 candidates. With 20 development tasks × 3 runs, each candidate takes 60 runs. Five take 300, and including a baseline brings it to 360, before grading and the sealed test. Reuse a baseline only if the environment and timing still match. Automated optimization makes more sense for **frequent, automatically graded** tasks. For rare or subjective ones, human-led iteration is usually the better first step.
- **When not to use recursive self-improvement:** if there's no reliable verifier, few independent tasks, safety depends on subjective judgment, or total cost exceeds the likely benefit. If you use it, keep the graders, data splits, permissions, budget limits and release gate outside what the optimizer can edit.

### Gaps
- No independent replication was found comparing GEPA, ACE, SkillOpt, SkillBoost, SkillEvolver and Skill∞ on the same current Claude model, native catalog and budget.
- The papers read don't establish long-term learning, safe continuous updates or creative-skill optimization. Trace2Skill and EvoSkill were seen only as comparisons in other papers; their original papers weren't read.
- Skill∞ separates skills from its scoring system, and its templates mention training and validation sets. The passages read weren't enough to audit its data boundaries. The paper says its code "will be released", and its release wasn't checked.

## 6. What can current tools do, and how should skills be regression-tested and retired?

### Takeaway
Use skill-creator for interactive iteration and `claude plugin eval` for repeatable, isolated outcome checks. Neither fully tests natural triggering against a realistic catalog **and** provides paired statistics, so add an external analysis and catalog test for high-stakes decisions. When models change, test **old and new models both with and without the skill**. Retire a skill only when it no longer adds useful value *and* nothing important depends on it, not because a small test was non-significant.

### Cited Findings

**Anthropic's skill-creator**
- The 3 Mar 2026 update added evals, benchmarks (pass rate, time and tokens), parallel clean-context runs, blind comparison and description tuning. Anthropic reports better triggering on 5 of 6 public document-creation skills — [Anthropic](https://claude.com/blog/improving-skill-creator-test-measure-and-refine-agent-skills). The extracted text gave no sample size, effect size or interval, so treat this as a vendor claim.
- The installed copy supports human review, no-skill or old-version baselines, an LLM grader, a benchmark summary and an optional blind comparison (`SKILL.md:162-350`) — [local]. See sections 1, 2 and 4 for its trigger, statistical and comparator limits.
- **Documentation conflict:** Claude Code docs say skill-creator uses `evals/evals.json`, that neither tool reads the other's case files, and that the formats aren't interchangeable — [plugin-evals](https://code.claude.com/docs/en/plugin-evals.md); [skills](https://code.claude.com/docs/en/skills.md). The installed copy instead writes new cases in **the layout `claude plugin eval` reads**, and still runs older `evals.json` cases itself (`SKILL.md:158-160`, `references/schemas.md:9`, `71`) — [local]. The most likely explanation is that versions differ. Check the installed copy. The CLI still doesn't read `evals.json`. Sharing a *case layout* doesn't make scores comparable, because the runs, graders and tool permissions differ.
- **Other official differences:** the authoring guide still says there is no built-in way to run its example evals — [Claude docs](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) — although `claude plugin eval` now provides a built-in runner with a different format — [plugin-evals](https://code.claude.com/docs/en/plugin-evals.md). It also says to write descriptions in the third person — [Claude docs](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) — while agentskills.io recommends imperative wording such as "Use this skill when…" — [agentskills.io](https://agentskills.io/skill-creation/optimizing-descriptions). Test wording instead of treating either style as proven best.

**`claude plugin eval`** (requires v2.1.269+; the local CLI is 2.1.333) — all from the [plugin-evals docs](https://code.claude.com/docs/en/plugin-evals.md) unless noted
- **Setup:** it needs a plugin, or a skills-directory plugin. Each run starts a fresh `claude -p` session in a temporary workspace, HOME and configuration, with only that plugin loaded. Managed policy can still apply. Tools that need permission must be granted, shell access needs an OS sandbox, and setup scripts need `--scaffold`. MCP servers can be mocked. This isolation is **not a security boundary against the plugin's own code**.
- **Scoring:** the default is 3 runs per arm (1–50 allowed), plus a no-plugin arm when a plugin resolves, with exceptions such as some resumed conversations. A run's score is the weighted share of graders passed. Case scores average their runs. Δ is the with-plugin score minus the no-plugin score. Partial credit can make a score differ from the *rate at which every requirement passes*, so also check "Perfect runs".
- **Graders:** `regex`, `tool_used`, `tool_order` and `file_exists` need no judge call. `llm` uses 2-of-3 voting. `baseline` compares a run with a saved reference transcript. **Custom-code graders aren't supported.** The docs' workaround is to have the agent run the test and write the result to a file, then check both the file and the command. That evidence comes from the agent, so for strict independence run a trusted test outside the agent afterward.
- **What judges can see:** an `llm` grader on `trace` sees only the first 12 and last 12 messages. Image files can be shown to the judge, but it refuses PDF or PPTX files unless they are first converted. `file_exists` ignores files that were only edited.
- **CI:** JSON output, thresholds and exit codes are supported. The default threshold is 1.0. **Δ never changes the exit code**, so a worse plugin can pass if it still meets the threshold. Pin the agent and judge models. `--max-cost-usd` uses estimated list price, not subscription quota, and runs already in progress can exceed it. Exclude partial results and runs with skipped graders from trends.
- **Errors:** a run that ends on an API error scores 0 without grading and makes the command exit non-zero. If a baseline run is affected in a two-arm comparison, the no-plugin score and Δ are omitted. Some other abnormal runs, including timeouts, may still be graded. Check `error`, `aborted` and `partial` fields before analysis.
- **Quota:** agent and judge calls use the normal plan or API account. Local `--help` says the judge defaults to Haiku, while the web docs say it uses the background-task model. Set `--judge-model` explicitly. Reports may be published as private artifacts on supported accounts. Use `--no-publish` to keep them local. Runs started by a Claude Code session already stay local by default.
- **What it doesn't provide:** the docs describe no confidence intervals, significance or power analysis, and no built-in live old-version arm. The `baseline` grader isn't a paired old-version test. Absence from the docs doesn't prove that no undocumented feature exists.

**Alternatives**
- **OpenAI Codex pattern:** `codex exec --json` records a JSONL trace for deterministic checks of commands, files and tokens. `--output-schema` can structure a second, read-only grading pass — [OpenAI](https://developers.openai.com/blog/eval-skills.md). This is a useful design, but it tests Codex. Results don't transfer automatically to Claude Code.
- **NVIDIA SkillEvaluator Tier 3:** compares the same cases with and without a skill, reports "Skill Lift", checks activation, allows repeated attempts and can test routing and skill interactions. It warns that a completed command alone doesn't prove the skill helped — [NVIDIA docs](https://docs.nvidia.com/skills/skillevaluator/tier3-live-evaluation.md). The page read shows OpenCode and Codex, not Claude Code, and doesn't mention intervals. Linked pages weren't reviewed, so it may support more.
- **Harbor:** Skill∞ and SkillEvolver both used it to run containerized agent trials — [Skill∞](https://arxiv.org/abs/2610.35434); [SkillEvolver](https://arxiv.org/abs/2605.10500). It's a candidate for rigorous custom evals, but its docs, current Claude support and statistics weren't reviewed.

**Changing models and retiring skills**
- Anthropic distinguishes **capability-uplift** skills, which newer models may make unnecessary, from **encoded-preference** skills, whose value depends on matching a real workflow. If the base model passes **without** the skill, its techniques may now be built in, so the skill may no longer be needed. Run evals again when models change — [Anthropic](https://claude.com/blog/improving-skill-creator-test-measure-and-refine-agent-skills)
- Skill benefit depends on the target model: the same skill text helped some models and harmed others — [arXiv 2605.23899](https://arxiv.org/abs/2605.23899). The harness also affects skill use — [arXiv 2608.04828](https://arxiv.org/abs/2608.04828)
- `/skill-doctor` (v2.1.252+) shows each skill's context cost and use and flags listed skills that have never been invoked. `skillOverrides` can turn off a personal or project skill, but doesn't affect plugin skills — [Claude Code skills docs](https://code.claude.com/docs/en/skills.md). Usage alone can't tell whether a rarely used safety skill is valuable.

### Inferences

| Need | Best starting tool | What's still missing |
|---|---|---|
| Draft, inspect and improve with a person | Skill-creator | Independent tests and statistics |
| Optimize a description | Skill-creator, as a rough screen | Full-trace detection, competitor logging, error handling, fresh tests |
| Repeatable isolated outcomes or CI | `claude plugin eval` | Real catalog, live old-version arm, Δ gate, paired intervals |
| Natural routing in the real catalog | Custom full-trace harness | Needs its own setup and validation |
| Large benchmark | Containerized custom harness plus external statistics | More engineering and quota |

- **`plugin eval` cost [own calc]:** 10 cases × 3 runs × 2 arms = **60 agent runs**. If one `llm` grader scores every run, add up to 60 × 3 = **180 judge calls**. Agent mocks add more. A single-arm check with deterministic graders costs 30 agent runs and no judge calls. Four model/skill cells on 20 tasks × 3 runs cost **240 agent runs**.
- **To compare old and new versions:** make isolated, versioned copies and run the same cases and settings on each, ideally interleaved or randomized by a wrapper. Join the JSON results by case and analyze paired differences. Don't compare two versions' Δs if their no-skill arms were run at different times without checking that those baselines match. The cleanest result is **new-version score minus old-version score** under matched conditions. Saving one `baseline` transcript doesn't replace this.
- **Add a separate CI check** that reads the JSON and rejects partial runs, unexpected errors, critical failures, excessive cost or a paired old-vs-new regression beyond the set margin. Keep an absolute quality floor too. A tiny smoke suite should block only clear deterministic failures. Use a larger scheduled suite for statistical gates. If infrastructure fails, report **invalid/rerun**, not a pass or quality regression.

**When the model, harness or CLI changes**
1. Freeze the skill, tasks, graders and environment. Run four cells: **{old model, new model} × {no skill, skill}**. If the old model is gone, use archived outputs only as descriptive context, because a fresh controlled comparison isn't possible.
2. Report three answers: the skill's effect on the old model, its effect on the new model, and the **change in its effect** (new effect − old effect). Pair the four cells by task. Estimating this change is usually noisier than estimating either single effect, so power it separately. Compare the new model + skill with the old model + skill too, because the user experience may improve even if the skill's *effect* shrinks.
3. Recheck triggering, competitors and listing budget in the real catalog. Don't change the judge at the same time. If you must, re-grade saved outputs with both judges and recalibrate.
4. Run a small smoke suite on every skill edit. Run the release suite for meaningful changes, and the four-cell suite when a default model or major harness changes. On a tight budget, add a scheduled check for high-use skills (quarterly is a practical default, not an Anthropic rule). Pin versions for comparisons, but also test the version users actually have. If possible, change one layer at a time (model, CLI, skill or judge), so you know what caused a difference.
5. Keep fixed regression cases for known failures, and rotate fresh cases to detect overfitting. When a capability case becomes saturated, move it into the regression suite and add harder, realistic cases. Don't delete hard failures just to keep the suite green.

**Keep, simplify, limit or retire?**

| Evidence | Action |
|---|---|
| Useful paired gain and acceptable cost | Keep |
| Gain is real, but tokens, latency or false triggers are too high | Simplify, narrow or make invocation manual, then retest |
| Helps on some models but not others | Limit support to tested models or maintain versions, if worth the effort |
| Base model is adequate, and the interval rules out any *worthwhile* skill benefit | Consider retirement after critical-case and stakeholder checks |
| Rarely invoked | Check discovery, seasonality and importance first. Non-use alone isn't failure |
| Obsolete, unsafe or unmaintainable | Disable promptly if risky, then replace or archive. Don't wait for statistical significance |
| Interval includes both useful gain and no gain | Inconclusive: collect more data, or make an explicit cost/risk decision |

- For retirement, compare no skill with the skill using a margin set in advance. If higher scores are better and the largest loss you'd accept is 5 pp, retirement requires the **lower confidence bound for (no skill − skill) to be above −5 pp**, plus checks of critical cases. Under section 3's assumptions, that takes about **347 tasks × 3 runs per arm** (2,082 runs across both arms). With a 10 pp margin, it takes about 87 tasks (522 runs) [own calc]. Solo developers can still retire a skill based on cost, maintenance or risk, but should call that a **judgment call**, not proof of equivalence.
- **Preference skills:** passing generic task tests without the skill isn't enough. Check whether outputs follow the team's *current* rules, and confirm the owner still wants them. If a rule must always hold, use a hook or other deterministic enforcement instead of relying on the skill.
- **Safe rollout:** (1) test with the skill disabled in an isolated setup; (2) check dependent workflows, critical cases and sibling routing; (3) archive a versioned copy; (4) disable it for a limited trial with a rollback trigger; (5) remove it only if results stay acceptable. This is a proposed process. Nothing was disabled or changed during this research.

**Common mistakes checklist**
- Treating query repeats as independent prompts, or calling the selection set "held-out".
- Testing only easy negatives, only one skill, or a catalog unlike the user's.
- Counting crashes as correct negatives, or dropping failed runs unevenly.
- Measuring only runs where the skill triggered.
- Comparing separate averages instead of paired tasks, or claiming "no difference" because p > 0.05.
- Stopping when the result looks good, or reporting only the best of many candidates.
- Giving the with-skill arm more time, tools, attempts or context than the baseline.
- Letting the agent or optimizer see answer keys or sealed tests.
- Judging by how well a skill reads, using one uncalibrated judge, or changing the judge partway through.
- Calling a screenshot score proof of good gameplay, or letting one person's taste stand for all players.
- Rewriting the whole skill after each failure, or adding rules without testing deletions.
- Generalizing from one model/harness, or keeping a skill after its benefit is gone.

### Gaps
- No official Anthropic sample size, confidence threshold, retirement margin or required retest schedule was found. The figures and schedules above are explicit planning choices.
- The live performance of skill-creator and `plugin eval` wasn't measured, by design. Documented behavior may differ across later CLI versions.
- Promptfoo, Inspect and Harbor weren't reviewed in enough depth to recommend one over another. This isn't a complete tool survey.
