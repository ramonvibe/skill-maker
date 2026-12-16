# Empirical evidence: what makes agent skills help, do nothing, or harm (as of 30 Nov 2026)

*How to read these notes.* "pp" = percentage points. Unless marked otherwise, figures come from the full text or tables of the arXiv version linked. I did not read every appendix of every paper. **[ABSTRACT]** = only the abstract/introduction was read. **[SNIPPET]** = seen only in a search result. **[DERIVED]** = my arithmetic from published numbers, not a claim by the authors. Almost everything here is an unreviewed preprint. The exception I confirmed is 2605.20023 (workshop poster). "Curated" means human-curated skills matched to the task. It does not mean an average marketplace skill.

## 1. How much do curated skills help across benchmarks, models, harnesses and domains, and when do they hurt?

### Takeaway
Matched, curated skills give large average gains on SkillsBench (+16.6 pp). Public skills on repository coding tasks average about zero (+0.34 points), and force-injected web-development skills are slightly negative. A November 2026 audit (2611.33943) is essential context. It traces part of the SkillsBench lift to grading requirements that appear only in the skills, and it finds **no statistically significant task-level harm**, though its tests have low power. SkillsBench's explanations of *why* skills hurt are therefore hypotheses, not established causes.

### Cited Findings

**SkillsBench v4 (14 Jun 2026): the main positive result**
- Design: 87 tasks, 8 domains, 18 model–harness configurations, a target of 3 trials per cell, 9,396 trajectories, deterministic verifiers. Task prompts do not name the skills. Mean pass rate 33.9% → 50.5% (**+16.6 pp**, normalised gain 25.5%). All 18 configurations improved, from +4.1 to +25.7 pp — [SkillsBench v4](https://arxiv.org/abs/2602.12670v4)
- Commercial interest and method: the lead affiliation and the evaluation framework are both BenchFlow. Tasks with "no measurable separation between conditions" were **rejected** as low-signal — [SkillsBench v4, §3 and affiliations](https://arxiv.org/abs/2602.12670v4)
- By domain: natural science +28.8, media +24.1, cybersecurity +18.9, industrial +15.7, finance +14.2, office +12.6, **software engineering +11.6**, maths/OR +9.7. Domain samples are 5–16 tasks — [SkillsBench v4, Table 3](https://arxiv.org/abs/2602.12670v4)
- 13 of 87 tasks have negative deltas, the worst at −7.4 pp. The authors audited selected trajectories and describe three patterns: (A) a heavy pipeline crowds out a simple solution; (B) the skill displaces a stronger native strategy; (C) the skill points to a solver the agent cannot debug. They suggest applicability limits and a lightweight fallback, but **did not test those fixes** — [SkillsBench v4, §5.1.3, §6, App. F.3](https://arxiv.org/abs/2602.12670v4)
- Confidence intervals are binomial (Wald) over result files. The authors say gains may partly reflect "more context" and ask for length-matched baselines — [SkillsBench v4, §6.1, App. G](https://arxiv.org/abs/2602.12670v4)

**What changed from v1 to v4** (v1: [2602.12670v1](https://arxiv.org/abs/2602.12670v1); v4: [2602.12670v4](https://arxiv.org/abs/2602.12670v4)). I did not inspect v2 or v3. The task set, models and possibly the bucket definitions changed, so this is not a like-for-like trend.

| Result | v1 (13 Feb 2026) | v4 (14 Jun 2026) |
|---|---|---|
| Evaluated scope | 84 tasks, 7 configurations | 87 tasks, 18 configurations |
| Mean lift | +16.2 pp | +16.6 pp |
| Software engineering lift | +4.5 | +11.6 |
| Tasks with a negative delta | 16/84 (worst −39.3) | 13/87 (worst −7.4) |
| 1 skill / 2–3 / 4+ | +17.8 / +18.6 / +5.9 | +18.0 / +19.0 / +10.1 |
| Compact / standard / detailed / comprehensive | +17.1 / +10.1 / +18.8 / **−2.9** | +19.0 / +21.5 / +14.5 / **+0.7** |
| Self-generated skills | −1.3 on average (generated just before solving) | −8.1 to −11.5 in 3 configurations (separate session using `skill-creator`) |

v1's "healthcare +51.9" and "manufacturing +41.9" domains are gone from v4's 8-domain taxonomy. Both are still widely cited.

**Independent audit and reanalysis of SkillsBench (2611.33943v1, 25 Nov 2026)**
- It covers 7,554 public trials and 1,421 paired cells, across 83 of the 87 tasks and 28 configurations. This frozen snapshot is **not** v4's exact final subset. Average lift is 18.7 pp, weighting cells equally — [Audit v1](https://arxiv.org/abs/2611.33943v1)
- **Three tasks rely on grading requirements or definitions that are in the skill but not the prompt**: `earthquake-plate-calculation` (map projection), `protein-expression-analysis` (cached spreadsheet values) and `flood-risk-analysis` (threshold convention). Two were confirmed with controlled grader runs and one by source inspection. Their mean lift is **+74.6 pp**; removing them lowers the overall lift from 18.7 to 16.1 pp. The authors say this is descriptive and allege no intentional leakage — [Audit v1, §III, Table II](https://arxiv.org/abs/2611.33943v1)
- **With permutation tests at a 10% false discovery rate, 26 of 83 tasks show significant gains and 0 show significant losses.** Among the 17 tasks with negative lift, the smallest uncorrected two-sided p is 0.15. Pure run noise with no skill effect would produce about 328 negative cells; 169 were observed. A loss is arithmetically impossible in 58% of cells because the baseline is 0. Of 13 tasks negative overall and present in both exports, 8 change sign between exports — [Audit v1, §IV](https://arxiv.org/abs/2611.33943v1)
- This does not prove skills are harmless. The authors stress low power. Cells chosen for apparent losses still averaged −9.9 pp [−16.8, −2.7] on held-out trials, but the data cannot separate skill-caused harm from other within-condition interference — [Audit v1, §IV.D](https://arxiv.org/abs/2611.33943v1)
- **"Only load the skill if the baseline is weak" can be a statistical illusion.** Replaying logged runs shows a 2–3 pp gain for the main gates. Shuffled labels, which remove any skill effect, show *larger* gains (4.5–6.5 pp). Held-out gain for the baseline cutoff is +0.12 pp [−0.67, +0.93] — [Audit v1, Table V](https://arxiv.org/abs/2611.33943v1)
- "No skill" is not always clean. In a sample of OpenHands runs, 155 of 184 with-skill prompts listed 48 built-in skills, and so did 4 of 6 no-skill prompts — [Audit v1, §III.D](https://arxiv.org/abs/2611.33943v1)

**Near-zero or negative results**
- **SWE-Skills-Bench v2 (27 Oct 2026)**: 98 public skills with 10 requirements each, 4 configurations and 3,920 pairs, with one run per condition. Pass ratio 76.59% → 76.93% (**+0.34 points**; every configuration moves by less than 1). **92 skills show no significant effect, 4 help, 2 harm.** 69.2% of pairs have identical results. Best: `viper-configuration`, 59.61 → 77.30. Worst: `asyncio-patterns`, −16.96 — [SWE-Skills-Bench v2](https://arxiv.org/abs/2603.15401v2)
- **v2 replaces v1's figures.** v1 covered 49 skills and about 565 tasks: +1.2% on average, 39/49 with zero gain, 7 that helped (up to +30%) and 3 that harmed (up to −10%). v1 called itself preliminary ([v1 abstract](https://arxiv.org/abs/2603.15401v1) **[ABSTRACT]**). Later papers still cite "39 of 49".
- Mechanism (trace evidence, not an ablation): for one skill, agents copied a template's file location over the path stated in the task, and one requirement fell from 100 to 12.5. Of 118 pairs that lost 50 points or more, the assisted run's deliverable was missing or misplaced in 39 (33%); this never happened to the unassisted run. `viper` helped by supplying a concrete procedure the agent often left out: 40/40 assisted runs used the library vs 20/40 unassisted — [SWE-Skills-Bench v2, §4.2](https://arxiv.org/abs/2603.15401v2)
- **WebDev-Skills-Bench (Baidu, v1, 24 Aug 2026)**: 31 public skills, 117 matched skill–project pairs, 4 models, N=3. ΔPass@2 [95% CI]: Sonnet 4 **−4.2 [−6.9, −1.9]**, Qwen −2.3 [−3.4, −1.3], DeepSeek −2.0 [−3.8, −0.2], GPT-5.1 −1.3 [−3.4, **+0.5**]. Token use rose 72–394%. **SKILL.md was force-injected into every prompt**, so this does not measure normal on-demand loading. Variation between Sonnet seeds (4.4 and 3.6 pp) is about as large as the effect — [WebDev v1, Table 1, Limitations](https://arxiv.org/abs/2608.23067v1)
- In WebDev, the reliable losses are on **easy** tasks (−4.0 to −10.7 pp; all CIs exclude 0). Moderate and challenging tasks show no consistent loss. "Retry lock-in" is the authors' explanation, illustrated with one trace — [WebDev v1, Table 2, App. A](https://arxiv.org/abs/2608.23067v1)
- **Offensive security (workshop poster, v2)**: a reanalysis of 180 runs (15 challenges, Sonnet 4.5). Pass rates rose with documentation: 77.8 → 82.2 → 84.4 → 86.7% (591 → 36,001 tokens). Largest vs smallest: **+8.9 pp [−6.8, +24.6], p=0.71**. This is inconclusive, not proof of zero effect. The material was front-loaded and was not written as SKILL.md files. The "feedback bandwidth" explanation is untested — [When Skills Don't Help v2](https://arxiv.org/abs/2605.20023v2)

**Realistic library conditions (2604.04323v1, UCSB/MIT; 84 SkillsBench tasks, 3 runs)**
- **Claude Opus 4.6 in Claude Code**: forced loading 55.4% → curated skills, agent decides 51.2% → plus distractors 43.5% → retrieved from 34k skills 40.1% → retrieved with curated skills removed 38.4% → **no skills 35.4%**. With curated skills removed, Kimi and Qwen fell slightly *below* their no-skill baselines (19.8 vs 21.8; 19.7 vs 20.5) — [Skills in the Wild v1, Fig. 2](https://arxiv.org/abs/2604.04323v1)
- On Terminal-Bench 2.0, the same Claude setup scored 57.7% with no skills, 61.4% with retrieval and **65.5%** with retrieval plus task-specific refinement. The refinement explores the task first without seeing the verifier. I saw no CIs for these comparisons — [Skills in the Wild v1, Table 2](https://arxiv.org/abs/2604.04323v1)

### Inferences
- The benchmarks disagree mostly because they measure different things: curated vs public skills, specialised vs familiar work, and on-demand vs forced loading. No single average applies to "skills" in general.
- The consistent pattern is that gains depend on the model **lacking the procedure**. This is an association across studies, plus the causal evidence from 2611.25534 in section 3.
- **[DERIVED] The audit also weakens SkillsBench's authoring advice.** App. F.4 of SkillsBench cites `flood-risk-analysis`, `protein-expression-analysis` and `earthquake-plate-calculation` as examples for **two** of its five authoring patterns: (2) canonical data source/parsing quirk, and (4) the invariant the verifier asserts. These are exactly the three audited tasks. Its other examples include `llm-prefix-cache-replay` and `dapt-intrusion-detection`, which the audit lists as follow-ups, not confirmed problems. "Verifier-facing detail" is therefore partly a benchmark artifact. In practice, the equivalent is stating the *real* acceptance criteria.

### Gaps
- I found no large, independent study that randomly assigns skills in real-world work. Nearly all the evidence comes from sandboxed benchmarks.
- The audit did not rerun agents with corrected prompts, so the share of the lift caused by missing grading details is unknown.

## 2. What is the evidence on length, number of skills, modularity, examples, anti-patterns, scripts, verification, recovery, applicability limits and fallbacks?

### Takeaway
Most structural advice rests on correlations or trace reviews. The strongest controlled evidence supports **specific content the model would not write itself** (2611.25534; the repeated-run checks cover two GPT models, not Claude). Explicit stages or artifact hand-offs also look promising for multi-skill work. No study I found isolates verification, recovery, applicability limits or fallbacks as individual SKILL.md edits. **The claim that "anti-patterns beat examples" does not hold for the only Claude model in that study.**

### Cited Findings

**Length**
- SkillsBench v4 groups tasks by total SKILL.md size: compact +19.0 (22 tasks), standard +21.5 (22), detailed +14.5 (38), **comprehensive +0.7 (only 5 tasks)**. Length was not randomised, so each bucket contains different tasks — [SkillsBench v4, Table 9](https://arxiv.org/abs/2602.12670v4)
- With a length-matched irrelevant skill (WebDev), length alone accounts for most of Sonnet 4's loss (−3.3 of −4.2 pp; CI excludes 0) and Qwen's (−3.5; CI excludes 0). For GPT-5.1 and DeepSeek the length effect is near zero (−0.2, −0.6; CIs include 0), while the content point estimates are negative (−1.1, −1.4) — [WebDev v1, §4.3, Table 3](https://arxiv.org/abs/2608.23067v1)
- In a data-science study, a token-matched irrelevant skill did not differ reliably from no skill: −1.4 pp [−3.4, +0.6] — [Component ablation v1, Table 5](https://arxiv.org/abs/2607.07504v1)
- **SkillReducer v2 is mixed and needs caution.** Headline: bodies 39% shorter and "quality +2.8%" across 600 skills. However:
  - In its 50-skill ablation, the full pipeline scores slightly *below* the originals (0.926 vs 0.939). Only removing duplicate references does not (0.944).
  - Compressing without classifying content first does worse (0.863).
  - Its SkillsBench check is uninformative: **no-skill passes 86/87**, so there is a ceiling. That is also hard to reconcile with SkillsBench's own 33.9% no-skill rate.
  - Source: [SkillReducer v2, Table VI, RQ2–RQ4](https://arxiv.org/abs/2603.29919v2)
- Counter-evidence on length: the security study's best point estimate came from its longest condition (36k tokens), but the differences are not significant — [2605.20023v2](https://arxiv.org/abs/2605.20023v2)

**Number of skills, library size and overlap**
- SkillsBench v4: 1 skill +18.0 (23 tasks), 2–3 skills +19.0 (43), 4 or more +10.1 (21). This is observational. v4 does **not** support v1's "2–3 is optimal"; one skill performs about the same — [SkillsBench v4, Table 8](https://arxiv.org/abs/2602.12670v4)
- **Co-installed skills that do the same job (Claude models only: Sonnet 4.6, Haiku 4.5, Opus 5)**: 312 pairs, 6,368 runs in total.
  - Use of the intended skill falls **19.9 pp** [−23.1, −16.7], against 5.9 pp when an unrelated skill is added.
  - Task completion does not fall (+1.9 [−1.0, +4.9]), but fidelity to functions only that skill provides drops 5.6 pp [−7.3, −3.8]. **Pass/fail tests miss this loss.**
  - Listing order barely matters (+0.6 pp); install scope does. With same-name skills, the personal copy overrides the project copy.
  - When the other skill replaced the intended one, the final reply named the skill used in only 0.9% of runs.
  - Source: [One Skill Too Many v2](https://arxiv.org/abs/2610.11647v2)
- **Skill-Use (Tencent, v1)**: under Claude Code, going from 1 to 10 installed skills causes the visible drop, then the curves change little up to 30. Most errors are **not calling any skill**. Wrong-skill calls are rare and mainly involve broad, overlapping descriptions — [Skill-Use v1, §4.5](https://arxiv.org/abs/2608.04828v1)
- Workday's progressive-disclosure report measures retrieving the right "activation code", **not task success**, with Qwen 7B–14B and a 32k context. With every skill loaded up front, Qwen3-14B fell from 1.00 (5 skills) to 0.125 (50). On-demand loading saved up to 81.7% of tokens but could add latency. Do not extrapolate this to Claude — [Workday report v1](https://arxiv.org/abs/2609.35692v1)

**Modularity and organisation of several skills**
- 2610.08875v2 holds the skill set fixed across 41 tasks with at least 3 skills, 3 runs each. Pass rates for flat → sequence → stage plan → artifact dependency graph (DAG):
  - GPT+Codex: 52.03 → 52.85 → 55.28 → 58.54
  - DeepSeek+OpenClaw: 39.84 → 47.97 → 51.22 → 51.22
  - Qwen+OpenCode: 21.14 → 21.95 → 25.20 → 27.64
  - The extra organisation was written by the authors **for each task**, not added to reusable skills. The DAG's advantage over stage plans is concentrated in 11 tasks with 5–6 skills. **No Claude agent was tested** — [Downstream Utility v2, Table 7, §6](https://arxiv.org/abs/2610.08875v2)

**Examples and anti-patterns**
- WebDev removed one section at a time from **5 hand-picked pairs where skills already helped** (20 model×project cells). Pooled contributions: positive rules +0.0 [−5.1, 4.9]; anti-patterns **+3.1 [−3.3, 9.8]**; examples −0.7 [−5.6, 3.6]. Excluding Sonnet (15 cells): +4.6 [1.1, 8.4], +6.1 [0.3, 12.9] and +4.2 [2.0, 6.8] — [WebDev v1, Table 5](https://arxiv.org/abs/2608.23067v1)
- **The paper contradicts itself here.** It calls anti-patterns the only "directionally reliable" section, based on a task-level McNemar test (p=0.008; 111 vs 74), and Figure 3 says they sit "reliably above zero". But the pooled cell-level CI, the paper's stated unit of inference, **includes zero** — [WebDev v1, §4.5, App. D](https://arxiv.org/abs/2608.23067v1)
- Example effects differ by model: DeepSeek +8.3, Qwen +3.7, GPT-5.1 +0.7, **Sonnet 4 −15.3 pp** (5 project cells) — [WebDev v1, §4.5](https://arxiv.org/abs/2608.23067v1)
- A larger ablation of *LLM-generated* sections (56 tasks, 9 configurations, 7,560 runs) found **no reliable effect** of examples or reference notes (all p ≥ 0.396; results span 1.2 pp). It used a single prompt with no agent loop, and **had no expert-written skill as a positive control** — [Component ablation v1](https://arxiv.org/abs/2607.07504v1)
- In the same study, a generic "forward-fill" note overrode the task's explicit "fill with median". Adding "the task takes priority" changed results by only +1.2 pp [−1.0, +3.6] vs the full skill: 12 of 23 failures were fixed, but 8 new failures appeared and 4 earlier skill gains were lost — [Component ablation v1, §4.4, §4.6](https://arxiv.org/abs/2607.07504v1)
- "Failure mechanisms", "actionable specificity" and "high-risk action blacklist" were the features most associated with better skills in 2605.23899 (details in section 3). They were tested as a **bundle**, not individually — [Raw Experience v1, §6](https://arxiv.org/abs/2605.23899v1)

**Format**
- Rewriting the same skill as an ordered list, unordered list, checklist or prose made no significant difference for any target model (Friedman, all p>0.34; SpreadsheetBench). Changing who wrote the content did matter for 5 of 6 targets (p<0.01). Claude was not tested — [Raw Experience v1, §5.2, Table 8](https://arxiv.org/abs/2605.23899v1)

**Scripts, verification, recovery, applicability limits and fallbacks**
- "Include a script with calibrated defaults" comes from a trace review of SkillsBench's 10 **highest-gain** tasks (selected on the outcome), not from an ablation — [SkillsBench v4, App. F.4](https://arxiv.org/abs/2602.12670v4)
- A bad generated script can be followed without question. One included a wrong 1000× unit conversion presented as a "critical gotcha", and both audited solver trials ran it. The verifier was later patched to accept that interpretation too, so treat this as an example, not a clean measure of harm — [SkillsBench v4, App. D.6.1](https://arxiv.org/abs/2602.12670v4)
- **How common these sections are (not whether they work)**: across 84,200 GitHub skills, 35.2% have verification steps, 49.6% have recovery instructions and 14.6% have scripts. 28.9% lack trigger conditions — [Skill evolution v1](https://arxiv.org/abs/2611.04456v1)
- A study of 238 SKILL.md files found an average of 10.5 "skill smells" (breaches of 26 collected best practices), and 11 of the 26 smells each appear in more than half the files. **It did not test whether these smells reduce performance** — [Anatomy to Smells v2](https://arxiv.org/abs/2607.01456v2)

**The 17 authoring practices (2610.08875v2, Table 6)** — [Downstream Utility v2](https://arxiv.org/abs/2610.08875v2)
- **Preparation**
  - P1: define where the skill applies and where it does not.
  - P2: link each reference to the operation that needs it (where it is, when to consult it, how to use it).
  - P3: list environment requirements, readiness checks and setup.
  - P4: list access and permission requirements and how to confirm them.
- **Adaptation**
  - A1: explain which task conditions justify each method or parameter.
  - A2: define what data means (units, conventions, mappings, missing values).
  - A3: mark which example values to replace and which structure to keep.
- **Implementation**
  - I1: include referenced resources, or give a valid way to get them, and verify their locations.
  - I2: give runnable invocation instructions, arguments, input formats and expected outputs.
  - I3: state the order of operations and how files or state pass between them.
  - I4: state the results and constraints any alternative method must preserve.
- **Verification**
  - V1: define pass criteria for each key requirement.
  - V2: check the actual final deliverable.
  - V3: say which changes require earlier checks to be repeated.
- **Correction**
  - C1: explain how to diagnose failures and what to do.
  - C2: say what must change before retrying, and when to stop or switch methods.
  - C3: do not weaken justified acceptance criteria during repair; revise them only with evidence that they are wrong or do not apply.
- **How strong this evidence is:** weak to moderate, and useful for forming hypotheses. An LLM (Claude Opus 4.6) proposed patterns, two authors reviewed them, and cases with smaller or no differences were added. The initial sample was the **10 groups with the most extreme contrasts** (9 tasks, 210 trajectories), drawn from 23 single-skill tasks. The authors say these are **associations** and that individual practices "need controlled validation". **No practice has its own effect size.**
- Skill runs were also explicitly told to use the skill and baseline runs were not, so content and instruction effects are mixed. Agents ran on GPT-5.5, DeepSeek-V4-Flash and Qwen3.5-27B. **None ran on Claude.**
- Ranking skills by coverage of the required operations, rather than topic relevance, improved the first choice by 4.35, 4.35 and 5.80 pp. The existing runs were reused, and the method was motivated by the same tasks. **[DERIVED]** With 23 tasks × 3 runs = 69 runs per configuration, that is a net gain of only **3, 3 and 4 passing runs**. No CIs were reported in the sections I read.

### Inferences
- **[DERIVED] "Anti-patterns beat examples" does not hold for Claude in this study.** Using Table 5's rounded means (20 cells vs 15 without Sonnet), Sonnet 4's implied contributions are about **−13.8 pp for positive rules, −5.9 for anti-patterns and −15.4 for examples**. The last figure matches the published −15.3, which supports the calculation. *Every* section has a negative point estimate. This comes from only 5 cells, an older model and forced injection, so it does not show that gotchas or examples harm current Claude models. It does mean the paper cannot support the rule for Claude.
- **[DERIVED]** In the 11 tasks with 5–6 skills (33 runs per configuration), the DAG's advantage over a stage plan (+12.12, +3.03 and +9.09 pp) is only **4, 1 and 3 runs**. Use stages with intermediate outputs by default. Treat a full DAG as optional for 5 or more interdependent skills.
- "Keep it short" is best read as "remove whatever doesn't change behaviour", not as a line limit. No paper I read establishes a causal token or line threshold.

### Gaps
- I found no controlled, per-section test of verification, recovery, applicability limits, fallbacks or scripts with recent Claude models and native on-demand loading.
- The examples and anti-pattern tests use Sonnet 4 or older settings. Nothing comparable was found for Claude 5-series models.

## 3. How well do model-generated skills work, and why do they fail?

### Takeaway
How the skill was made matters most. Skills written from general knowledge, or from the task without execution feedback, usually match or fall below no skill. Skills drawn from execution experience can help, but 25% of the tested combinations were harmful. **Repeatedly "improving" an expert skill without feedback made it worse. Restoring lost details that the model would not write itself recovered much of the loss.** This is the strongest content experiment in these notes. It includes Claude Haiku 5.5, but **Haiku has only one run per task**; the repeat checks used two GPT models.

### Cited Findings

**Written without execution feedback**
- **SkillsBench v4** (a fresh session with Anthropic's `skill-creator`, then a separate solving session). Compared with no skill:
  - Claude Code + Opus 4.7: 43.0 → 34.9 (**−8.1**)
  - Codex + GPT-5.5: 46.8 → 35.5 (**−11.3**)
  - Gemini CLI + Gemini 3.1 Pro: 36.0 → 24.5 (**−11.5**)
  - Curated skills on the same configurations: +18.2 to +24.8
  - Source: [SkillsBench v4, Table 6](https://arxiv.org/abs/2602.12670v4)
- **This is not a clean test of content quality, or of `skill-creator` with its eval loop.**
  - The creator was told **not to solve the task**.
  - In the Codex/Gemini setup, "10 of 12 audited trajectories" never listed, read or mentioned the skill. The 12 trajectories were chosen for extreme gaps, so this is not a prevalence estimate.
  - In Claude Code, creating the skill could use up the solving budget.
  - Claude's self-generated runs used `max` effort; its baseline used `high`.
  - The clearest win came from **leaked answers**.
  - Missing runs counted against a fixed denominator (258, 258 and 253 of 261 runs present).
  - Source: [SkillsBench v4, App. D.6](https://arxiv.org/abs/2602.12670v4)
- One-shot skills from Gemini 2.5 Pro showed no reliable gain (full skill 67.5% vs 68.3% with none). Claude point estimates: Haiku 4.5 67.9 → 66.1, Sonnet 4 83.9 → 80.4, Sonnet 4 with thinking 76.8 → 75.0. These differences were not tested separately — [Component ablation v1, Table 2](https://arxiv.org/abs/2607.07504v1)
- **SkillGenBench** (187 tasks; every skill was run by **MiniMax-2.5**, so this does not test Claude as the user of the skill). Best-of-3 pass rates (pass@3), code / document tasks: no skill 13.8 / 23.4; SkillCreator average 12.2 / 22.9; best method 14.4 / 25.0. Scores for a skill's written structure do not reliably match how well it works — [SkillGenBench v1, Tables 2–3](https://arxiv.org/abs/2605.18693v1)

**Derived from execution experience (Microsoft Research and others, 2605.23899v1)**
- 5 domains, 6 target models, 5 extractor models, held-out tests, 3 runs. **75% of combinations improved and 25% got worse.** Harm ranged from 13% (spreadsheets, SWE-bench) to 47% (ALFWorld). **No Claude models; the skill was placed directly in the system prompt** — [Raw Experience v1, §4](https://arxiv.org/abs/2605.23899v1)
- Stronger task performance did not mean better skill writing. On SpreadsheetBench, Gemini 3.1 Flash-Lite was the best extractor, and GPT-5.4, the strongest at the task, was the worst — [Raw Experience v1, §4.2](https://arxiv.org/abs/2605.23899v1)
- **Successes vs failures:** pools made up only of failures were consistently worst. The best mix varied: more successes for spreadsheets, mostly successes for SWE-bench, and a failure-heavy (**but not failure-only**) mix for ALFWorld. This used one extractor, three targets and three domains — [Raw Experience v1, §5.1](https://arxiv.org/abs/2605.23899v1)
- **How good a skill sounds is a poor guide.** Without criteria, a GPT-5.4 judge picked the better of two skills 46.4% of the time across 151 pairs, and only **15.8%** when the real gap was at least 5 pp. With the three-part rubric (failure mechanisms, actionable specificity, high-risk action blacklist), accuracy rose to 73.8% — [Raw Experience v1, §5.2, §6](https://arxiv.org/abs/2605.23899v1)
- Adding that rubric during extraction improved all 9 tested combinations (mean **+1.55 pp**). A generic rubric covering clarity, completeness, conciseness and similar qualities reduced the mean by 0.59 pp and hurt 6 of 9. **Caveat:** the rubric was derived from high-gap pairs and scored on the same 151-pair set, so 73.8% is not an independent test. Each criterion alone favoured the better skill only 64–66% of the time. The sections I read gave no CI for +1.55 — [Raw Experience v1, §6](https://arxiv.org/abs/2605.23899v1)

**Repeated rewriting without feedback (2611.25534v1, 19 Nov 2026)**
- Six models, **including Claude Haiku 5.5 in Claude Code**, repeatedly rewrote expert skills with no tasks or results to guide them. On SkillsBench, the average pass rate fell **7.1 pp after the first rewrite**, 10.9 after five and **14.6 after thirty** (40.2 → 25.7; figures are rounded). By round 30 **every agent was worse off**, by 10.3–23.0 pp. After one rewrite this was not universal: MiMo improved by 2.3. **Haiku 5.5: −2.3 at round 1 and −12.6 at round 30** (Table 4) — [Feedback-free evolution v1, §2](https://arxiv.org/abs/2611.25534v1)
- Averaged across models and benchmarks, after 30 rounds only **23.1%** of details absent from all 10 of the model's own drafts survived, against **84.2%** of details present in all 10. For Haiku 5.5 on SkillsBench: 37% vs 82% — [Feedback-free evolution v1, §3.2, Table 1](https://arxiv.org/abs/2611.25534v1)
- **Restoration experiment (causal):** from the round-30 average of 25.7%, restoring only the details absent from all 10 drafts reaches **34.5%**. Restoring the *other* lost details reaches 30.1%, and restoring everything 35.8%. LogicBench and MedCalc-Bench show the same ordering — [Feedback-free evolution v1, Table 2](https://arxiv.org/abs/2611.25534v1)
- SkillDiff marks those details in place and adds a note telling the agent to carry them into its plan, without changing the original text. Mean result: **+4.8 pp** on SkillsBench, with all six agents improving (+1.1 to +12.6; **Haiku 5.5 +3.4**). **[DERIVED]** With one run on each of 87 tasks, Haiku's +3.4 is a net gain of only 3 tasks, and its −2.3 and −12.6 above are net losses of 2 and 11. I found no repeated-run check for SkillDiff — [Feedback-free evolution v1, Tables 3–4, App. B.3](https://arxiv.org/abs/2611.25534v1)
- **Repeat checks (GPT-5.6-Luna and GPT-6.1-Sol only):** averaged over repeated runs, round-30 skills scored 13.0 and 11.5 pp below the originals. The 95% intervals were below zero after every round. Restoring the details absent from all 10 drafts recovered 10.4 and 7.9 pp, against 3.2 and 2.9 for the other lost details. Luna ran each task at least 16 times with the original and 16 times with the round-30 skill — [Feedback-free evolution v1, App. B.3–B.4](https://arxiv.org/abs/2611.25534v1)
- **Deletion test (the same two GPT models, one run per task):** deleting about the same number of words from the *original* skills changed the pass rate by **−4.6 pp** when the removed details were absent from the drafts, and by **+0.6 pp** when they were not — [Feedback-free evolution v1, Table 17](https://arxiv.org/abs/2611.25534v1)
- Limits: **every main-text condition ran once per task**. The extra rewriting chains I saw cover LogicBench, MedCalc-Bench and τ²-bench, not SkillsBench, and Haiku is not among the models listed for the first two; GPT-5.6-Sol chose one skill for multi-skill tasks; scripts were left unchanged; an LLM labelled the details (a second judge on 20 tasks agreed on the direction). The repeated-run checks report 95% intervals. I found none for Haiku's SkillsBench changes or SkillDiff — [Feedback-free evolution v1, App. B, C.1–C.4, E](https://arxiv.org/abs/2611.25534v1)

**With execution feedback or task-specific refinement**
- **Skill∞ v1** (Codex + GPT-6 Luna, 83 SkillsBench tasks, 5 runs): no skill 45.5; self-generated 42.9; SkillCreator 48.0; SkillEvolver 54.5; human-curated 56.4; Skill∞ without meta-skill self-improvement 55.9; **Skill∞ 60.7**. It reportedly also beats human skills with another model or harness, but **none of the configurations I saw uses Claude**. It needs automatic verifiers and a search budget, and a run counts as a pass if its **reward is above zero**. Its scores therefore cannot be compared directly with SkillsBench pass rates — [Skill∞ v1, Table 1, §4](https://arxiv.org/abs/2610.35434v1)
- Offline refinement using `skill-creator` and synthetic queries, with Opus 4.6 in Claude Code, gave small, inconsistent changes: 40.1 → 42.0, 38.4 → **37.4**, and on Terminal-Bench 61.4 → 63.3. Task-specific refinement helped when the starting skills were relevant (40.1 → 48.2) but not when they weren't (38.4 → 37.9). It "amplifies" existing quality rather than creating new knowledge — [Skills in the Wild v1, Table 2](https://arxiv.org/abs/2604.04323v1)

### Inferences
- A good workflow is expert knowledge + real successful **and** failed runs + human review + tests on unseen tasks. This combination is supported piece by piece. I found no study that tests the **whole workflow** against each ingredient alone.
- A practical "would Claude already write this?" check is to generate several drafts from the topic alone and compare them with the expert version. Protect expert details the drafts miss, **after checking they are correct and useful**. Being unusual doesn't make a detail right (see the 1000× example).
- Don't accept "make this clearer/shorter" edits on readability alone. Review the diff for lost specifics and rerun held-out tests.

### Gaps
- I found no factorial comparison of general knowledge, successes, failures and human editing with a current Claude model.
- SkillsBench's self-generated condition does not test current `skill-creator` eval loops with a human in the loop.

## 4. How do skills compare with always-loaded context (AGENTS.md / CLAUDE.md)?

### Takeaway
There is no general winner. Vercel's 100% vs 79% result compares a **docs index** with a docs skill, on a narrow set of new APIs and with key methods missing. Independent studies of real context files find **no reliable improvement in correctness**, often at higher cost. Files can still change behaviour, such as tool use and test choices, so keep always-loaded context to short rules that apply almost everywhere.

### Cited Findings

**Vercel (27 Jan 2026; vendor blog, commercial interest, not peer reviewed)**
- Pass rates: baseline 53%; skill by default **53%**; skill plus an AGENTS.md instruction to use it 79%; 8KB docs index in AGENTS.md **100%**. The skill was never called in **56% of eval cases**. The added instruction raised triggering to 95% or more — [Vercel](https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals)
- Build / lint / test scores: baseline 84/95/63; default skill 84/89/58; skill plus instruction 95/100/84; AGENTS.md index 100/100/100 — [Vercel](https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals)
- Wording mattered. "You MUST invoke" led to missed project context; "explore the project first, then invoke" worked better. The post gives one concrete example, not a separate effect estimate — [Vercel](https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals)
- The evals deliberately targeted Next.js 16 APIs missing from training data. The index was cut from about 40KB to 8KB with no loss in pass rate, and pointed to local docs loaded **as needed**. The post mentions retries but **doesn't state the model or agent, number of evals, runs per condition or CIs**. Vercel still recommends skills for specific workflows that users trigger — [Vercel](https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals)

**Independent studies**
- **ETH Zurich / LogicStar.ai, v3 (29 Sep 2026)**: 300 SWE-bench Lite tasks and 138 CTXBench tasks (12 Python repositories), 4 agents including Claude Code + Sonnet 4.5, **one run per agent and condition**. Affiliations include LogicStar.ai, a possible commercial interest — [Evaluating AGENTS.md v3](https://arxiv.org/abs/2602.11988v3)
  - LLM-generated files: −0.5% on SWE-bench (p=0.87) and −2% on CTXBench (p=0.37).
  - Developer-written files: **+2.4%, p=0.21**. They beat LLM-generated files (p=0.038) but **did not reliably beat having no file**.
  - Developer-written files improved point estimates for every agent **except Claude Code**.
  - LLM-generated files raised cost by 20% (SWE-bench) and 23% (CTXBench); developer-written files raised it by up to 19%.
  - Agents mostly **followed** the files: `uv` was used 1.6 times per task when mentioned vs fewer than 0.01 when not. Overviews did not get agents to the relevant files sooner.
  - The authors report no clear link between file length and success or cost, and no significant benefit from specific categories in LLM-generated files (App. B). These are secondary analyses, not proof that length never matters.
  - With other documentation removed, LLM-generated files helped by **2.7% on average** and outperformed developer-written files. Claude Code was excluded because of cost (App. B, Figure 12).
- **v1 vs v3:** v1 reported about −3% for LLM-generated files and +4% for developer-written files, and its abstract said context files "tend to reduce" success. v3 says they "do not generally improve" it. The 2.7% result with other documentation removed appears in both versions (v3: App. B) — [v1](https://arxiv.org/abs/2602.11988v1); [v3](https://arxiv.org/abs/2602.11988v3)
- **Two-agent ablation (one independent author, v1)**: Claude Code + Sonnet 4.6 (15 tasks) and Codex + GPT-5.5 (17 tasks), across 3 repositories and 288 scored runs. Claude passed 53.3% with no file, 55.6% always-on and 55.6% on demand (p=1.00). Codex: 58.8 / 56.9 / 52.9 (p=0.66) — [Two-agent ablation v1](https://arxiv.org/abs/2607.27250v1)
  - **This null is weak.** The abstract says effects are bounded to ≤10–15 pp. The paper itself says this is "not a powered equivalence claim". Even a 30 pp effect would be detected only 57% of the time, and finding a 10 pp effect would take about 120–200 tasks. Most tasks always pass or always fail.
  - For two of the three repositories, the on-demand arm used a *different* wiki 10–18× larger, so it doesn't isolate how context was delivered.
  - An exploratory result for Claude in one repository: a warning about slow tests reduced full-suite runs from 3.67 to 2.44 (always-on) or 1.67 (on demand), but p=0.25 with n=4.
  - It describes the ETH study as covering "Claude-family agents". The original tested four agents, only one of them Claude.
- **Efficiency, not correctness (v2)**: Codex with gpt-5.2-codex, 10 repositories, 124 pull requests. AGENTS.md was associated with a 28.64% lower median runtime and 16.58% fewer output tokens (checked in the results as well as the abstract). The paper says it did not fully evaluate correctness. It does not cover Claude and points the opposite way to ETH on efficiency — [AGENTS.md efficiency v2](https://arxiv.org/abs/2601.20404v2)
- **Outdated instructions (v1, 22 Oct 2026)**: 40 synthetic Python projects and 320 runs, using **Claude Code 2.1.302 + Sonnet 5.5** and Codex + GPT-6 Sol. Without a precedence sentence, 90.1% of choices followed the outdated file. Claude flagged the conflict in **79 of 80 runs but still followed the file**. One *user-level* sentence giving existing code priority raised choices that followed the code from 4.2% to 91.4%, and test pass rates from 89.4% to 100% (pooled across both agents). These were intentionally outdated conventions; when the code is wrong, that rule could backfire — [Stale instructions v1](https://arxiv.org/abs/2610.30571v1) **[headline figures from the abstract; methods checked]**

### Inferences
- **[DERIVED]** All of Vercel's percentages fit a 19-item suite: 53%=10/19, 58%=11/19, 63%=12/19, 79%=15/19, 84%=16/19, 89%=17/19 and 95%=18/19. Suites of 38 and 57 items also fit (checked for sizes 5–59), so 19 is not a unique answer. **If** it is 19, 79% vs 100% is four evals. Vercel doesn't publish the number, so present this only as a consistency check.
- Vercel's AGENTS.md approach was **an always-visible index plus files loaded on demand**. Its advantage may come from reliable discovery rather than from always-loaded content, but the study can't separate the two.
- A practical split: use CLAUDE.md for short rules that nearly always apply, plus pointers. Use skills for occasional, specialised procedures. When a step must always happen, use an explicit invocation or a deterministic check. This is a design judgement from combined evidence; no study tested the split directly.

### Gaps
- I found no study with current Claude models that keeps the **same content** and changes only how it is delivered: CLAUDE.md, native skill, explicit skill call or forced loading.

## 5. How well do results transfer across models and harnesses, and what is known about Claude?

### Takeaway
Results transfer poorly. The same skill can help one model–harness pair and hurt another, so test it on every combination you support. There is useful Claude evidence, but it is spread across different models and tasks. Current Claude models often **load** the right skill without **following** all of it. Loading rates also depend heavily on the setup.

### Cited Findings

**Transfer**
- Across 9 non-Claude configurations, the average gain was +4.60 to +19.54 pp, but on **36.78% of tasks (32/87)** the same skills helped some configurations and hurt others. With only 3 runs per condition, some of these sign changes are probably noise — [Downstream Utility v2, §4.1, §6](https://arxiv.org/abs/2610.08875v2)
- SWE-Skills-Bench v2: the correlation of skill-level effects between configurations was only −0.11 to 0.21. With Kimi-K2.6 fixed, 40 of 98 skills changed sign between Codex and Claude Code — [SWE-Skills-Bench v2, §4.2](https://arxiv.org/abs/2603.15401v2)
- WebDev: cross-model correlation was near zero (|r| ≤ 0.12). One skill added 33 pp for Sonnet 4 and cost DeepSeek and Qwen 22 pp each. The authors picked this pair as an extreme example — [WebDev v1, Table 4, App. C](https://arxiv.org/abs/2608.23067v1)
- **Strong to weak models:** on SpreadsheetBench, the original skill helped GPT-5.4 (59.0 → 67.5) but hurt GPT-5.4-mini (48.0 → **39.5**). A version adapted using execution traces reached 51.5. The authors attribute this to steps that strong models fill in themselves. **No Claude models** — [Skill Transfer v1](https://arxiv.org/abs/2611.18624v1)
- Small open models, v4 (270M–80B; classification-style tasks; human-curated skills with distractors): models up to about 4B often chose the wrong skill, and those around 30B and above benefited. This says nothing directly about Claude — [Small/medium models v4](https://arxiv.org/abs/2602.16653v4)

**Claude-specific evidence**

| Model and harness | Result | Main limit |
|---|---|---|
| Opus 4.7, Claude Code | Curated skills: 43.0 → 61.2 (**+18.2**). Task skill loaded in **68.2%** of runs (178/261) — [SkillsBench v4](https://arxiv.org/abs/2602.12670v4) | Curated benchmark; see the audit |
| Opus 4.7, OpenHands | 42.1 → 53.1 (**+11.1**); loaded in 74.3% — [SkillsBench v4](https://arxiv.org/abs/2602.12670v4) | Harnesses aren't directly comparable (built-in skills) |
| Opus 4.8, OpenHands | 45.7 → 54.1 (**+8.4**); loaded in 83.9% — [SkillsBench v4](https://arxiv.org/abs/2602.12670v4) | Not run in Claude Code |
| Sonnet 4.6, OpenHands | 33.5 → 47.2 (**+13.6**); loaded in 88.9% — [SkillsBench v4](https://arxiv.org/abs/2602.12670v4) | Not run in Claude Code |
| Opus 4.6, Claude Code | 35.4 → 51.2 curated; 43.5 with distractors. Any skill loaded: 62%; all curated skills: 49%, or 31% with distractors — [Skills in the Wild v1](https://arxiv.org/abs/2604.04323v1) | Same benchmark family |
| Opus 4.7 / 4.8, Claude Code | Correct skill triggered 0.966 / 0.940, but compliance was only **0.609 / 0.625** over all traces (0.606 / 0.638 when triggered) — [Skill-Use v1, Table 1](https://arxiv.org/abs/2608.04828v1) | Tencent rubric, partly LLM-judged |
| Opus 4.7 / 4.8, Codex | Triggered 0.836 / 0.881; compliance 0.604 / 0.599 over all traces (0.626 / 0.626 when triggered) — [Skill-Use v1, Table 1](https://arxiv.org/abs/2608.04828v1) | Non-native harness |
| Haiku 4.5, Claude Code | Public SWE skills: 74.24 → 74.50 (**+0.26**) — [SWE-Skills-Bench v2](https://arxiv.org/abs/2603.15401v2) | One run per condition |
| Sonnet 4 | Forced web skills: **−4.2 [−6.9, −1.9]** — [WebDev v1](https://arxiv.org/abs/2608.23067v1) | Older model; forced injection |
| Haiku 5.5, Claude Code | Feedback-free rewriting: −2.3 pp at round 1, **−12.6** at round 30. SkillDiff: **+3.4** — [Feedback-free evolution v1, Tables 3–4](https://arxiv.org/abs/2611.25534v1) | One run per task; no Haiku repeat check found; one preselected skill per task |
| Sonnet 4.6, Haiku 4.5, Opus 5 | A competing skill cut use of the intended one by 19.9 pp and its exclusive-function fidelity by 5.6 pp (pooled) — [One Skill Too Many v2](https://arxiv.org/abs/2610.11647v2) | Measures fidelity, not general quality |
| Sonnet 5.5, Claude Code 2.1.302 | Reported the outdated-file conflict in 79/80 runs but still followed the file — [Stale instructions v1](https://arxiv.org/abs/2610.30571v1) | Context file, not a skill; synthetic projects |
| Claude Code, LH-Bench (model for these 3 pairs not identified in the passages read) | Expert skill: +0.15 on a 1–5 scale; build score **−0.33**; cost $6.45 → $3.75 — [LH-Bench v2](https://arxiv.org/abs/2603.22744v2) | **Only 3 pairs** (7 across all harnesses); authors call it directional |

- **More triggering doesn't guarantee better use.** In Skill-Use, the models best at following an in-scope skill can be the worst at *not* loading it when it doesn't apply (53 out-of-scope tasks, six models; the rank correlation is negative). In paired runs under Claude Code, gains turned from negative to positive at a skill-use score of about 0.5. **This is an association**: models and tasks with better skill use also differ in other ways — [Skill-Use v1, §4.6–4.7](https://arxiv.org/abs/2608.04828v1)
- In a paired **Codex-only** comparison, putting the full skill in the prompt mainly improved triggering. Once the skill was in use, procedure-following barely changed — [Skill-Use v1, §4.4](https://arxiv.org/abs/2608.04828v1)

**Published designs with no outcome results yet: do not cite them as evidence**
- **Skill Roulette (2611.23266v1)** is a **registered report** of 20,400 *planned* trials on skill triggering (Sonnet 5.5 and GPT-6.1 Sol). **It reports no triggering results.** A search summary claimed "invocation rates around 0.15 for Sonnet 5.5". **That is wrong:** Table 13's 0.150 is the median **cost in US dollars** of a pilot session. The arXiv ID starts with 2611, but the submission date is 11 Oct 2026 — [Skill Roulette v1](https://arxiv.org/abs/2611.23266v1)
- **SkillBuffBench (2611.22017v2)** describes tests of curated vs automatic skills, with and without memory, using Claude Opus 5.5 and Claude Fable 5.2 among others. It says **"The evaluation is in progress"** and has no results — [SkillBuffBench v2](https://arxiv.org/abs/2611.22017v2)

### Inferences
- Measure these separately: (1) correct triggering, (2) correct *non*-triggering, (3) following the procedure, (4) final result, and (5) cost. Final pass rate alone can hide a replaced skill, and triggering alone can hide poor execution.
- Vercel's 56% never-invoked rate, SkillsBench's 68.2% invocation rate for Opus 4.7 and Skill-Use's 96.6% trigger rate for the same model **aren't contradictory measurements of one fixed rate**. The tasks, skill lists, models (Vercel's is unknown) and definitions differ.

### Gaps
- I found **no completed study of Opus 5.5 or Fable 5.2 skill performance**. In these sources, Opus 5.5 only judges replies (outdated-instructions study) or appears in SkillBuffBench's plan. Sonnet 5.5 has results for outdated context files, but none here for skill performance. Haiku 5.5 is covered only in the rewriting study.
- Claims about activation rates from blogs remain unverified. The "650 trials" Medium post returned HTTP 403, so its 88.9% and 100% figures are **[SNIPPET]** only, with model details unchecked; don't use them as evidence. OrcaBot's single-seed "−1.10" result is also **[SNIPPET]** ([OrcaBot](https://orcabot.com/benchmarks/agent-skills)).

## 6. Which popular authoring recommendations have strong, weak, mixed or no empirical support?

### Takeaway
The best-supported advice is about **process and content**: supply missing, checked knowledge; test against no skill on each target setup; avoid overlapping skills; and don't accept unmeasured rewrites. Most precise formatting or section rules lack causal evidence. They can still be sensible engineering, but shouldn't be presented as proven.

### Cited Findings
Strength ratings are **my synthesis**. "Strong" here means strong *for this young field*: controlled or repeated evidence, not settled science.

| Recommendation | Support | Evidence and limits |
|---|---|---|
| Add correct, task-relevant knowledge the model would miss | **Strong for this field**; moderate for Claude | [Restoration and deletion tests](https://arxiv.org/abs/2611.25534v1) point the same way. Restoration was repeated on two GPT models; Haiku has one run per task. Consistent with [viper](https://arxiv.org/abs/2603.15401v2) and domain differences in [SkillsBench](https://arxiv.org/abs/2602.12670v4) |
| Compare with no skill on every target model and harness | **Strong** | Weak transfer in [SWE v2](https://arxiv.org/abs/2603.15401v2), [WebDev](https://arxiv.org/abs/2608.23067v1) and [Downstream Utility](https://arxiv.org/abs/2610.08875v2), although noise also causes sign changes |
| Repeat runs and use held-out tasks; don't choose and score on the same runs | **Strong** (methodology) | [Shuffled-label test](https://arxiv.org/abs/2611.33943v1). Both tasks and repeats matter. One [power analysis](https://arxiv.org/abs/2607.27250v1) says repeats "barely" help, but its own example shows power rising from **13% to 58%** for a 15 pp effect when repeats go from 3 to 10. Don't cite that conclusion |
| Don't keep model rewrites that lack outcome feedback | **Strong** for this setup | Every one of six models was worse by round 30, and the average fell after one rewrite, although one model improved at round 1: [study](https://arxiv.org/abs/2611.25534v1). Repeat runs support the decline for two GPT models; Haiku has one run per task |
| Avoid co-installed skills that do the same job | **Strong** for fidelity on the Claude models tested | [Paired study with CIs](https://arxiv.org/abs/2610.11647v2); completion didn't fall |
| Use real runs, including some successes; don't learn from failures alone | **Moderate**; not tested on Claude | [Controlled mix of successes and failures](https://arxiv.org/abs/2605.23899v1), one extractor |
| Give concrete failure mechanisms and fixes | **Moderate** as a bundle | [+1.55 pp in 9/9 combinations](https://arxiv.org/abs/2605.23899v1); no Claude; rubric accuracy scored on the pairs it was derived from |
| Use stages and intermediate outputs across several skills | **Moderate**; not tested on Claude | [Controlled comparison](https://arxiv.org/abs/2610.08875v2) using task-specific plans; the DAG's extra gain is only 1–4 runs |
| Select skills by operations covered, not topic | **Weak to moderate** | [3–4 extra passing runs out of 69](https://arxiv.org/abs/2610.08875v2) **[DERIVED]**; not independently validated |
| Keep skills focused and cut what isn't useful | **Mixed to moderate** | [Length control](https://arxiv.org/abs/2608.23067v1) depends on the model; [length buckets](https://arxiv.org/abs/2602.12670v4) are observational; [SkillReducer](https://arxiv.org/abs/2603.29919v2) is mixed |
| Follow a fixed line or token limit | **No causal threshold found** | The [comprehensive bucket](https://arxiv.org/abs/2602.12670v4) has only 5 tasks. Platform limits are a separate issue |
| "Use 2–3 skills" | **Not supported as an optimum** | In [v4](https://arxiv.org/abs/2602.12670v4), 1 skill (+18.0) is about as good as 2–3 (+19.0); observational |
| Load details on demand | **Mixed**: cost and retrieval benefits, but skills may not be triggered | [Workday](https://arxiv.org/abs/2609.35692v1) used small Qwen models and didn't measure task success; [forced loading](https://arxiv.org/abs/2604.04323v1) beat agent choice for Opus 4.6 (55.4 vs 51.2) |
| Write specific, distinct descriptions | **Plausible; wording effect unproven** | [Broad descriptions](https://arxiv.org/abs/2608.04828v1) appear in wrong-skill cases; the [16-condition test](https://arxiv.org/abs/2611.23266v1) has no results. The best template is unknown |
| "You MUST use this skill" | **Mixed**; depends on context | [Vercel](https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals): an added instruction helped, but forceful wording missed context (details limited) |
| Include examples | **Mixed** | [Hurt Sonnet 4, helped weaker models](https://arxiv.org/abs/2608.23067v1); [no effect for generated examples](https://arxiv.org/abs/2607.07504v1) |
| Include anti-patterns or gotchas | **Mixed as a section**; moderate for concrete failure fixes as a bundle | [Pooled CI includes zero](https://arxiv.org/abs/2608.23067v1); [bundled rubric](https://arxiv.org/abs/2605.23899v1) |
| Include scripts | **Weak causal evidence** | [High-gain traces](https://arxiv.org/abs/2602.12670v4) were selected on the outcome. Useful for repeatable work, but test the scripts |
| Add verification, recovery or retry limits | **Weak causal evidence**; sensible | [Observed patterns](https://arxiv.org/abs/2610.08875v2); [prevalence](https://arxiv.org/abs/2611.04456v1) doesn't show benefit |
| Add applicability limits or fallbacks | **Weak causal evidence**; sensible | [SkillsBench](https://arxiv.org/abs/2602.12670v4) proposes them but didn't test them; its task-level losses are [not significant](https://arxiv.org/abs/2611.33943v1) |
| Use checklists instead of prose, or vice versa | **No significant effect in one test** | [Four formats](https://arxiv.org/abs/2605.23899v1); one benchmark, no Claude |
| Trust an LLM's unguided quality rating | **Evidence against** | [46.4% overall; 15.8% on large gaps](https://arxiv.org/abs/2605.23899v1); [written-quality scores also mismatch](https://arxiv.org/abs/2605.18693v1) |
| Put codebase overviews in CLAUDE.md | **Evidence against a general speed benefit** | Overviews [didn't speed up finding relevant files](https://arxiv.org/abs/2602.11988v3); Python repositories only |
| Treat a "skill smell" score as predicting performance | **No outcome evidence** | [Smell study](https://arxiv.org/abs/2607.01456v2) is descriptive |

- **Other checks:** the SoK (2602.20867v1) is a taxonomy and review, not new evidence of skill performance. The passages I checked rely on SkillsBench **v1** (+16.2 / −1.3) — [SoK v1](https://arxiv.org/abs/2602.20867v1). SkillDelta reports a 4.3% average absolute gain over random activation at matched use rates across 15 settings, and says much of it comes from choosing between task groups. **[ABSTRACT]**; I didn't check it against the audit's replay bias — [SkillDelta v1](https://arxiv.org/abs/2609.32274v1).

### Inferences
**Practical rules for Claude skills.** [E] = closely follows the evidence; [J] = engineering judgement based on weaker evidence.
1. **Start without a skill [E].** Collect real tasks and baseline failures. If Claude already does well, only add a skill for a measurable gain in consistency, policy compliance, quality or cost. Don't apply a "baseline ≥80%, so remove it" rule using the same runs.
2. **Prioritise what Claude doesn't know [E].** Keep verified domain facts, APIs, units, quirks, real acceptance criteria and key steps. Compare several topic-only drafts with the expert version to find them. Don't keep something just because it's unusual.
3. **Turn real runs into clear guidance [E, not tested on Claude].** Include successes and failures. For each gotcha, state **the sign of the problem → its cause → what to do → how to check it**. The research supports concrete failure fixes as a bundle, not this exact format.
4. **Separate requirements from suggestions [J].** Say that the user's task and project constraints override template paths, values and defaults. Mark example values to replace. This targets an observed failure, but **a priority sentence alone isn't a proven fix** (+1.2 pp, CI includes 0), so test conflicting cases.
5. **Say when to use the skill, when not to, and when a simpler method is enough [J].** Set retry or switching limits, and list the results any fallback must preserve. Test near-miss tasks as well as suitable ones.
6. **Use tested scripts for fragile, repeatable operations [J].** Document inputs, outputs, dependencies and errors. Check assumptions such as units before running them, and have the skill check the final deliverable again after changes.
7. **Cut text only when tests support it [E/J].** Remove repetition and generic advice; link on-demand references to the exact step that needs them. Protect unusual expert details and compare each version on held-out tasks. Don't apply a universal line limit as a *performance* rule.
8. **Test examples and gotchas separately on the target Claude model [E for testing].** Don't assume either helps. Start with the smallest useful example.
9. **Remove overlapping skills [E].** Check personal, project and plugin skills. Give the remaining ones distinct purposes, and record **which skill actually ran**.
10. **For several skills, define stages and intermediate outputs [E, not tested on Claude].** Add a full dependency graph only when the dependencies are complex, especially with 5 or more skills.
11. **Choose how to load instructions by how often they're needed [J].** Use CLAUDE.md for short, near-universal rules or an index, skills for specialised procedures, and explicit invocation or deterministic checks for critical steps. Review outdated rules: noticing a conflict didn't stop Claude from following an outdated file.
12. **Test each important change fairly [E].** Compare **no skill, current version and new version**. Where practical, add a length-matched irrelevant control and a forced-load arm, to separate content problems from triggering problems. Use fresh sessions, clean no-skill runs, several task types, repeated runs and **task-level paired uncertainty**. Keep final test tasks unseen. Measure triggering, non-triggering, procedure-following, results, cost and time.
13. **Don't ship unmeasured automatic rewrites [E].** Review removed details, rerun tests and keep the previous version. Retest after changing the model, harness, dependencies or installed skills.
14. **Don't put test answers in the skill or hide requirements there [E].** Put requirements the grader checks in the **task** for both arms. Otherwise, the test may measure access to requirements rather than skill quality.

**How far these rules go:** they are sound defaults for building and testing skills, not a formula with a guaranteed gain. Don't add percentages from different studies together or apply them to Opus 5.5 or other untested Claude models.

### Gaps
- **The most useful missing study** would test gotchas, examples, scripts, verification, applicability limits/fallbacks and length as separate factors. It would use current Claude models, native skill loading, varied held-out tasks and enough tasks to detect realistic effects.
- Evidence on maintainability, human review time, subjective quality, long sessions and interactions with memory is limited. Most studies use pass/fail results from short benchmark tasks.
- The November 2026 preprints are recent, and I found no independent replications of their main results. Recheck the versions before publication. This was a targeted review, not a systematic one: I screened titles from date-sorted arXiv searches but did not read every potentially relevant paper. SkillCT (2610.38147), SkillForgeBench (2610.14918) and SkillScriptBench (2610.04008) were seen **by title only**. They may contain relevant evidence, including on scripts.
