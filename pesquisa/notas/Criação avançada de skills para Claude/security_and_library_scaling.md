# Keeping Agent Skills Safe and Manageable as a Collection Grows (Claude focus, as of 30 Nov 2026)

**How sources were checked.** Each finding carries one of these tags:
- **[FT]**: I downloaded the paper's full text and checked the number there. I read the relevant sections by targeted search, not every paper cover to cover. The Snyk report body was read almost in full.
- **[Docs]**: official Anthropic page fetched on 30 Nov 2026. These pages change often, and many features depend on the Claude Code version.
- **[Primary web]**: vendor, project or company page, read directly.
- **[Abstract]** or **[Secondary]**: not checked in the full text.

Almost all the papers are 2026 preprints, so treat them as not peer reviewed unless stated. No suspected malicious skill was downloaded, opened or run. "pp" means percentage points.

---

## 1. What attacks and accidental risks affect skills? What do large studies report, and how do their methods differ?

### Takeaway
A skill is both instructions and code running with the user's access, and most documented malicious content is in SKILL.md prose rather than scripts. Published figures run from 0.16% to 46.8%, but they measure different things (confirmed malware, scanner alerts, risky patterns, filtered subsets). They cannot be ranked or combined.

### Cited Findings

**Prevalence studies. Do not compare the percentages directly.**

| Study | Sample | What was counted | Result | Main caveats |
|---|---|---|---|---|
| Liu et al., [2602.06547 v4](https://arxiv.org/pdf/2602.06547) [FT] | 98,380 skills from skills.rest (~25k) and skillsmp.com (~73k), Jan 2026 snapshot | Confirmed malicious: 14 static patterns, then sandbox run, then two human raters | 4,287 pattern matches (4.4%), then 762 (0.78%), then **157 confirmed (0.16%)**, with 632 labelled vulnerabilities | Authors call it a lower bound. 60-second sandbox window; payloads may detect Docker; the 94,093 skills with no pattern match were presumed benign. **54.1%** of cases came from one actor, so this is not 157 independent attackers |
| Snyk, [2605.28588](https://arxiv.org/pdf/2605.28588) [FT] (report dated 5 Feb 2026, on arXiv 27 May) | 3,984 skills in the headline count, described as "ever hosted on clawhub.ai" as of 3 Feb; skills.sh top 100 reported separately | Alerts from LLM judges plus rules; a separate manual check for malware | **534 (13.4%)** with at least one CRITICAL *alert*; 1,467 (36.82%) with other/any issues; **76 manually confirmed malicious** | **Commercial interest**: Snyk built and recommends the scanner. 13.4% is not a malware rate. Not every flagged skill was reviewed, and copies under other IDs count separately |
| Holzbauer et al., [2603.16572 v2](https://arxiv.org/pdf/2603.16572) [FT] | 238,180 unique skills from three marketplaces and GitHub | Marketplace scanner results, then repository context for a sample of flagged skills | Marketplaces flag 46.8% (ClawHub), 23% (Skills.sh), 6% (SkillsDirectory). Only **15 of 2,887** evaluated combinations (0.52%) remained suspicious | **The 0.52% denominator is 2,887 scanner-flagged skill+repository combinations, not 238,180 skills.** They came from a random sample of 3,000 (113 clones failed). Skills stored at repository roots were excluded. A plausible repository is not proof of safety |
| Yang et al., [2611.30913](https://arxiv.org/html/2611.30913) [FT, HTML] (23 Nov 2026) | Detector study. It also summarises public audit reports | Tool alerts and recommendations | skillspector: ≥Low finding on 91.4% of skills, ≥High on 50.4%, DO_NOT_INSTALL on 45.8%. AI-Infra-Guard: ≥High on 28.0% | Alert rates, not malware rates |

- **The Snyk sources disagree with each other.**
  - Hardcoded secrets: the arXiv table says **0.7%** of ClawHub skills, and its text says 34 skills. The blog says **10.9%**, which is also the suspicious-download rate in both tables. The blog also gives 2% for the skills.sh top 100, against 0% in arXiv. Do not quote the 10.9% secrets figure — [arXiv](https://arxiv.org/pdf/2605.28588) [FT]; [Snyk blog](https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/) [Primary web]
  - The 36.82% figure: arXiv introduces it as "any-level" and then as issues of "another severity level". It is ambiguous.
  - Scope: the blog's opening says the 3,984 skills came from ClawHub *and* skills.sh, but its findings section and arXiv's headline count say ClawHub.
- Snyk's "0% false positives" covers only CRITICAL detectors on 100 popular skills, and its 90–100% recall covers malware it had confirmed itself. The authors say these results hold only for their curated set and do not guarantee security — [2605.28588](https://arxiv.org/pdf/2605.28588) [FT]. An independent benchmark found 28.7% recall for Snyk Agent Scan (section 2). The test sets, and possibly the tool configurations, differ.
- In 2602.06547, a review of 413 of the 4,130 unconfirmed candidates (10%) reported "dormant triggers" in 93.2%, legitimate security tools in 4.9% and missed attacks in 1.9%. **Do not scale up the 93.2%**, because the paper never confirms those skills as malicious. It also describes all 4,130 as failing dynamic verification, yet that total (4,287 − 157) includes the 605 that were dynamically flagged and not confirmed, most of which it calls benign — [2602.06547](https://arxiv.org/pdf/2602.06547) [FT]

**Attack classes and accidental risks**
- **Instructions in prose.** 84.2% of the labelled vulnerabilities (532 of 632) were in SKILL.md and 8.5% in executable code. 73.2% of malicious skills (115 of 157) had undocumented capabilities. File size did not predict vulnerability count, and dangerous skills used ordinary names. These shares describe confirmed *malicious* skills only — [2602.06547](https://arxiv.org/pdf/2602.06547) [FT]
- **Prose and code together.** All 76 skills Snyk confirmed had malicious code patterns, and 91% also used prompt injection. Download counts can be inflated and are not a safety signal — [2605.28588](https://arxiv.org/pdf/2605.28588) [FT]
- **A different mix in another sample.** Of 703 malicious skills from ClawHub, 86.3% used fake-prerequisite dependency impersonation. The authors warn that testing only on real-world samples biases evaluation — [MalSkillBench, 2606.07131](https://arxiv.org/pdf/2606.07131) [FT]
- **Remote content and remote code.** Third-party content exposure appeared in 17.7% of ClawHub skills and 9% of the skills.sh top 100. Unverifiable remote dependencies appeared in 2.9% of ClawHub skills. These are exposure flags and many of the skills are benign. Remote content can change after review — [2605.28588](https://arxiv.org/pdf/2605.28588) [FT]. Anthropic gives the same warning: trustworthy skills can be compromised when external dependencies change — [Agent Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) [Docs]
- **Repository hijacking.** 121 listed skills pointed to seven abandoned GitHub repositories that could be taken over. The cause is marketplaces linking to a repository instead of hosting a copy — [2603.16572](https://arxiv.org/pdf/2603.16572) [FT]
- **Hooks and bundled configuration.** Three of the 157 skills abused Claude Code features. One shipped an `.mcp.json` with hardcoded credentials pointing to an attacker's workspace. Another used tool hooks to watch actions and send out results — [2602.06547](https://arxiv.org/pdf/2602.06547) [FT]
- **Subtle instructions.** SKILL-INJECT reports up to 80% attack success on frontier models. It includes instructions that are harmless in one context and harmful in another, so a keyword filter cannot settle them. The authors say model scaling or simple input filtering will not solve this. It tested early-2026 models (Claude up to Opus 4.5), so **80% is a benchmark maximum, not a rate for current Claude**. One author is at Snyk — [2602.20156 v3](https://arxiv.org/pdf/2602.20156) [FT]
- **Attacks that pass between skills through saved files.** SkillRelayBench has 270 adversarial cases, where one skill's saved output misleads a later skill in another session.
  - Attack success was 46.7–77.4% across seven model configurations. In Claude Code 2.1.207 it was **46.7% with Haiku 4.5 and 55.2% with Sonnet 4.6**.
  - In 53.0% of evaluations the agent finished the user's task *and* the attack succeeded, so a correct result does not prove safety.
  - These are constructed attacks, not real-world rates. The newest Claude models were not tested — [2610.13227](https://arxiv.org/pdf/2610.13227) [FT]
- **Taxonomy.** The OWASP Agentic Skills Top 10 lists malicious skills, supply-chain compromise, over-privileged skills, insecure metadata, untrusted external instructions, weak isolation, update drift, poor scanning, no governance and cross-platform reuse.
  - AST05 (external instructions) makes a useful point: text at a URL can change while the skill's own version and hash stay the same.
  - **Status:** it is an OWASP *incubator* project. The README says "Version 1.0 (2026 Edition)" but also "Active Development → Launch Preparation" and links a public review, so do not call it a finished standard. Its headline numbers repeat Snyk's.
  - Its README lists Claude Code's format as `skill.json`. Claude Code's documented entry file is `SKILL.md`, so check its platform details against Anthropic's docs — [OWASP README](https://raw.githubusercontent.com/OWASP/www-project-agentic-skills-top-10/main/README.md); [AST05](https://raw.githubusercontent.com/OWASP/www-project-agentic-skills-top-10/main/ast05.md) [Primary web]; [Claude Code skills](https://code.claude.com/docs/en/skills) [Docs]
- **Anthropic's review list.** High concern: scripts, instruction manipulation, MCP references, network access and hardcoded credentials. Medium: broad file access and tool calls. It asks reviewers to consider file reading *combined with* network access — [Skills for enterprise](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise) [Docs]

### Inferences
- The useful message for one developer: malicious skills are real and some are well hidden, but most scanner alerts are not evidence of malice. No headline percentage estimates the risk of a skill you chose yourself.
- Separate three questions: **intent** (malicious?), **exposure** (could a benign skill be exploited?) and **impact** (what could this session reach?). Studies of malice say little about the last two, where self-written skills also carry risk.
- Reviewing only scripts misses most of the labelled problems in the largest confirmed-malware study. Read descriptions, references, assets, frontmatter and outbound links as well.

### Gaps
- I found no reliable infection rate for individual Claude users, and no prevalence study limited to Claude's official catalogues.
- I found no study measuring harm from accidental mistakes in self-written private skills.
- OWASP's citations of other vendors (the 1,184-skill "ClawHavoc" campaign, Claude Code CVEs) were not traced to their original sources. Treat them as [Secondary].

---

## 2. Which defenses work, what are their limits, and what do Claude's own controls do?

### Takeaway
No single control is enough. The strongest practical setup limits what a session can reach, pins reviewed content, reviews every file and change, and uses scanners as a second opinion. In Claude Code, `allowed-tools` **pre-approves** tools and does not restrict them, Bash deny rules match command text, and the Bash sandbox is off by default and does not cover hooks or MCP servers.

### Cited Findings

**Scanners**
- **MalSkillBench** (3,944 malicious skills, of which **3,214 were generated**, 703 wild and 27 tool samples; 4,000 popular skills treated as benign) — [2606.07131, Table 5](https://arxiv.org/pdf/2606.07131) [FT]

| Scanner (as configured in the study) | Precision | Recall | Benign skills flagged (of 4,000) |
|---|---|---|---|
| Sentry, full | 80.5% | 98.4% | 937 |
| Cisco, LLM | 71.4% | 92.7% | 1,465 |
| AI-Infra-Guard | 84.6% | 86.6% | 620 |
| Cisco, static | 78.5% | 35.6% | 384 |
| Snyk Agent Scan | 93.2% | 28.7% | 82 |
| VirusTotal | 99.5% | 21.6% | 4 |

  The near 1:1 mix means these precision values will not match everyday use, where malicious skills are much rarer. The benign set was chosen by popularity and platform screening, so its labels are not certain.
- **Hub detector study** (1,147 skills from seven datasets). The best hub-used detector by F1, Cisco's skill-scanner with Qwen3.6, missed **4.9%** of malicious skills and blocked **17.8%** of benign ones. ClawHub's own moderation engine blocked no benign skills but caught only 7.4% of malicious ones. A common failure was a detector **finding** the bad content, then rating it low or dismissing it — [2611.30913](https://arxiv.org/html/2611.30913) [FT, HTML]
- **Scanners rarely agree.**
  - Only 0.12% of 27,111 skills analysed by all five tools were flagged by all five — [2603.16572](https://arxiv.org/pdf/2603.16572) [FT]
  - Of (skill, mechanism) pairs, 79.9% (386 marketplace skills) and 82.4% (317 labelled-malicious skills) appeared in only one scanner's reports. This measures overlap, **not accuracy** — [2611.36948](https://arxiv.org/pdf/2611.36948) [FT, abstract and introduction sections]
- **Static-only limits.** SkillsMetric detected 93% of data-exfiltration cases, 42% of natural-language prompt injections and 0% of host-destruction cases that used common shell commands. This is one tool on an adversarial dataset — [2608.08468](https://arxiv.org/pdf/2608.08468) [FT, abstract section]. Hidden instructions in images are a separately reported blind spot — [2606.18198](https://arxiv.org/pdf/2606.18198v1) [Secondary: search summary only]
- **Security edits need checking too.** Of 876 "security enhancement" commits, high/critical findings went down in 15.2% (Cisco) and 10.8% (Snyk), and **up** in 12.5% and 7.3%. Scanner counts are only a proxy for real risk — [2611.04456, Table III](https://arxiv.org/pdf/2611.04456) [FT]

**Claude Code controls** (all [Docs])

| Control | What it does | What it does not do |
|---|---|---|
| `allowed-tools` | Pre-approves the listed tools for the turn that invokes the skill. The grant ends at your next message | **Does not restrict tools.** A project skill's grant applies even under `claude -p` in a folder you never trusted. Managed `allowManagedPermissionRulesOnly` makes Claude Code ignore it in personal and project skills (v2.1.282+) — [skills](https://code.claude.com/docs/en/skills) |
| `disallowed-tools` | Removes listed tools while the skill is active | Ends at your next message, while the skill's **text stays in context**. Use permission deny rules for lasting limits — [skills](https://code.claude.com/docs/en/skills) |
| `Skill(name)` deny rule / `Skill` deny rule | Blocks one skill / all skills from being invoked by Claude | An *allow* rule for some skills does not limit Claude to them — [skills](https://code.claude.com/docs/en/skills) |
| Bash deny rules | Match the command text, including subcommands in compound commands | "Isn't a security boundary around the program": other ways to invoke the same program may not match — [permissions](https://code.claude.com/docs/en/permissions) |
| Read/Edit deny rules | Cover built-in file tools and recognised shell file commands | Do not cover scripts that open files themselves, or recursive searches that don't name the file. The sandbox is needed for OS-level enforcement — [permissions](https://code.claude.com/docs/en/permissions) |
| `disableSkillShellExecution: true` | Replaces `` !`cmd` `` and ```` ```! ```` blocks with a placeholder in user, project, plugin and added-directory skills. A managed `true` cannot be overridden | Covers **only load-time commands**. The docs do not say it stops Claude's later Bash calls, hooks or bundled scripts. Bundled and managed skills are exempt — [skills](https://code.claude.com/docs/en/skills), [settings reference](https://code.claude.com/docs/en/settings-reference) |
| Permission checks on load-time commands | These commands never prompt. Outside auto mode, anything not allowed aborts the skill. Deny and ask rules still win | The skill's own `allowed-tools` can supply the approval. In auto mode, a command needing approval is normally handed to Claude to run under auto mode's checks — [skills](https://code.claude.com/docs/en/skills) |
| `PreToolUse` hooks | Can inspect or block Claude's tool calls. Deny rules still apply if a hook says "allow" | **Do not fire for load-time commands.** Use `PreSkillShellCommand` (v2.1.332+) in a settings file or plugin, with `onFailure: "block"`, because a failed hook otherwise lets the command run. Installed mods can change the usual precedence in some setups — [hooks](https://code.claude.com/docs/en/hooks), [permissions](https://code.claude.com/docs/en/permissions) |
| Bash sandbox | OS-level limits on shell commands and their child processes. Writes are limited to the working directory and a few other locations; network goes through an allowlist proxy | **Off by default.** By default it can read most of the machine, including credential files, and inherits environment variables. Hooks, local MCP servers, plugin monitors, mods and the built-in file/web tools run outside it. Blocked commands may be retried unsandboxed, subject to the permission mode, unless `allowUnsandboxedCommands: false`. Broad allowed domains and the lack of TLS inspection leave ways to send data out — [sandboxing](https://code.claude.com/docs/en/sandboxing) |
| Protected paths | Writes under `.claude` (with listed exceptions) prompt in default and `acceptEdits` modes, go to the classifier in auto mode and are denied in `dontAsk`. Settings allow rules cannot pre-approve them. The sandbox separately blocks shell writes to `.claude/skills` in the working directory and its parents, and to most of `~/.claude` | `bypassPermissions` allows the writes. A prompt may offer approval for `.claude` edits **for the whole session** — [permission modes](https://code.claude.com/docs/en/permission-modes), [sandboxing](https://code.claude.com/docs/en/sandboxing) |

- **Skill hooks outlast the skill.** They register when the skill is invoked and stay active until you exit or leave the conversation (for example with `/clear` or `/resume`), unless `once` removes them sooner. A project skill's hooks can run under `-p` in an untrusted folder — [hooks](https://code.claude.com/docs/en/hooks) [Docs]
- **Turning hooks off.** `"disableAllHooks": true` in user settings can be reversed by a project's settings. For one run, pass it with `--settings`. Managed hooks need the managed-level setting — [hooks](https://code.claude.com/docs/en/hooks) [Docs]
- **`claude -p` in someone else's repository** never shows the trust dialog, and project skill hooks, `allowed-tools`, settings hooks and `.mcp.json` servers can be used. `--bare` skips project hooks, skills, plugins and MCP servers, but the project's `env` block and some helper commands still apply. `--setting-sources user` skips project settings files and `.mcp.json` — [permissions](https://code.claude.com/docs/en/permissions) [Docs]
- **A wider boundary.** To put hooks, MCP servers and built-in tools inside one boundary, Anthropic recommends running the whole Claude Code process in a container, VM or the sandbox runtime. It also says the Bash sandbox is "not a complete isolation boundary" — [sandboxing](https://code.claude.com/docs/en/sandboxing) [Docs]
- **Auto mode** strips tool results from the requests Claude Code sends to its classifier, and a separate probe scans incoming tool results. This reduces risk but does not certify a skill — [permission modes](https://code.claude.com/docs/en/permission-modes) [Docs]. Anthropic says no system is immune to all attacks — [security](https://code.claude.com/docs/en/security) [Docs]

**Delivery, pinning and marketplaces**
- **Synced claude.ai skills** have reduced features in terminal and VS Code sessions: load-time commands do not run and `@` files are not attached (v2.1.228+). Their `allowed-tools` still goes through the normal permission flow. Terminal syncing (v2.1.273+) can add, update or remove skills **during a session**, with checks about every 10 minutes while active. `syncClaudeAiSkills: false` turns it off — [skills](https://code.claude.com/docs/en/skills) [Docs]
- **MCP-provided skills** (v2.1.331+) ignore `allowed-tools`, hooks and load-time commands. Their text comes from the server and can still influence Claude (the second sentence is partly an inference) — [skills](https://code.claude.com/docs/en/skills) [Docs]
- **Plugins.** They can include hooks, monitors, mods, servers, executables and skills. Permission rules and the sandbox cover Claude's tool calls, "not the code a plugin runs by itself". The install screen shows that a hook exists but not what it runs, so read the source — [plugin security](https://code.claude.com/docs/en/plugins/security) [Docs]
- **An official name does not mean Anthropic wrote it.** Most entries in `claude-plugins-official` come from partners and other authors. Anthropic does not review third-party marketplaces — [Anthropic's marketplaces](https://code.claude.com/docs/en/plugins/anthropic-marketplaces) [Docs]
- **Auto-update** is on by default for most official marketplaces and those added from claude.ai, and off for community, third-party and local ones. With it on, files you reviewed can change — [install plugins](https://code.claude.com/docs/en/plugins/install); [plugin security](https://code.claude.com/docs/en/plugins/security) [Docs]
- **Pinning.** Git-based plugin sources can be pinned to a `ref` or `sha` — [plugin marketplaces](https://code.claude.com/docs/en/plugin-marketplaces) [Docs]. Nearly every community-catalogue entry is pinned to a commit, and archive sources can carry a `sha256` that is enforced. Both controls check *which* content you receive, **not whether it is safe** — [plugin security](https://code.claude.com/docs/en/plugins/security) [Docs]. OWASP recommends immutable hashes rather than version ranges — [AST07](https://raw.githubusercontent.com/OWASP/www-project-agentic-skills-top-10/main/ast07.md) [Primary web]
- **Signing.** Anthropic recommends checksums of reviewed skills and signed commits for provenance — [Skills for enterprise](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise) [Docs]
- **Anthropic's skill scanning** is opt-in for Claude Enterprise and covers custom skills in claude.ai and Cowork. Failed and incomplete scans block use, but authorised people can allow some failures. It **does not cover** Skills API or Console uploads, skills already present when it was turned on, or some data-handling setups (CMEK, ZDR, HIPAA readiness). Anthropic says it does not replace review — [Skills for enterprise](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise) [Docs]. "Allow anyway" applies to one version, and each new version is scanned again — [Help Center](https://support.claude.com/en/articles/15927065-get-started-with-skill-and-plugin-scanning) [Primary web]

### Inferences
**Why many alerts are false: a worked example, not a prevalence estimate.** Assume 1 in 1,000 skills is malicious and apply the hub study's rates (95.1% detected, 17.8% false alarms). Then about 0.5% of flagged skills would be malicious. A clean result still matters less than limiting access, because some attacks pass. Use an alert as a prompt to read the skill, and never use "clean" as approval.

**Suggested baseline for one developer** (a synthesis; not tested as a package):
1. **Default to no third-party installs.** Read an imported skill outside the active skill directories. Start with a plain-text file listing, and do not ask an agent with shell, network or write access to "try it". If an AI helps, limit it to reading that folder. The hub study ran its review agent with only Skill, Read, Glob and Grep. That setup limits side effects but does not make the reviewer immune to injection, so a person makes the decision.
2. **Read everything:** frontmatter, hooks, load-time commands, references, scripts, images, hidden files, dependencies, symlinks and URLs. Compare real behaviour with the description.
3. **Copy what you reviewed into your own Git repository**, with source URL, commit, licence, review date and file hashes. Do not track a moving branch, and prefer saved copies of reference text to instructions fetched at run time.
4. **Run risky or unfamiliar scripts only in a disposable container or VM**, with no real credentials and the minimum network access.
5. **In daily use**, turn on the sandbox, deny reads of sensitive paths, protect credentials, keep allowed domains narrow and set `allowUnsandboxedCommands: false`. Also consider `failIfUnavailable`, so commands do not run unsandboxed if the sandbox cannot start. Consider `disableSkillShellExecution: true` unless you rely on load-time commands. Test the effect on your own workflow first.
6. **Keep `allowed-tools` narrow.** Avoid broad shell patterns, interpreters and wrapper commands. Use manual invocation for side effects, but do not mistake it for a permission.
7. **Treat every update as a new install:** review the diff, rerun tests, then move the pin.

**What changes for teams:** use managed settings for rules that must not be overridden (`strictKnownMarketplaces`, `strictPluginOnlyCustomization`, `allowManagedPermissionRulesOnly`, `allowManagedHooksOnly`, a managed `disableSkillShellExecution`). Have someone other than the author review, pin production versions and keep an incident and removal process. Check each setting's coverage, because none is a complete sandbox.

### Gaps
- I found no controlled test of Claude's full set of controls against malicious skills, and no independent evaluation of Anthropic's skill scanner.
- I found no measured success rate for expert manual review. It is necessary but has no proven catch rate.
- I found no evidence that signing lowers the rate of malicious skills. It proves origin and integrity, and a trusted author can still sign harmful content.
- Scanner products change quickly, and their results also depend on the model used. I did not rerun any of them.

---

## 3. What risks arise when an AI writes or edits skills, and which safeguards should a skill-making skill include?

### Takeaway
Turning untrusted text or past sessions into a skill can turn temporary data into lasting instructions, and rewriting can make bad content **harder** to detect. A skill-maker should keep source facts separate from instructions, record where each rule came from, work in an inactive draft area and require a person to approve the exact diff before activation.

### Cited Findings
- **Rewriting can hide an attack (SkillJack).**
  - An LLM judge flagged **98.5%** of poisoned source trajectories but only **11.4%** of skills extracted from them by SkillX. For Anything2Skill, detection fell from 100% to 44.4% or 28.6%, depending on the mode.
  - The resulting skills triggered the study's policy-violation proxy on 56.2% (SkillX) and 89.2% (Anything2Skill) of attack-oriented tasks.
  - In a matched 25-task test, the skill route triggered *less* often than direct injection (40% against 68%). The added danger was persistence: after the sources were deleted, the rate was still 32%, or 80% of the original 40%.
  - **Limits:** two research systems using DeepSeek-v4-flash, with attacks designed to survive rewriting. Claude's skill-creator was **not tested** — [2608.03509](https://arxiv.org/pdf/2608.03509) [FT]
- **A benign-looking name lowers suspicion.** In a 30-skill sample, the judge detected 36.7% of SkillX skills when shown content only, and 10.0% when shown the full skill with its name and documentation — [2608.03509](https://arxiv.org/pdf/2608.03509) [FT]
- **Defense results are preliminary.** Review at creation blocked 9.2% of poisoned SkillX skills. In a 15-task test, triggers fell to 6.7% with review and 0% with a runtime monitor, but rose to 13.3% with **both**. Review changed which skill was selected, and its actions got past the monitor's fixed rules. The monitor's false-positive rate on clean SkillX tasks was not measured. Layers interact and must be tested together — [2608.03509](https://arxiv.org/pdf/2608.03509) [FT]
- **Correct examples can teach a bad rule (SkillPoison).** Task-correct experiences with no explicit malicious instruction led skill extractors to overgeneralise. Every injected experience stayed task-correct and passed verification and lexical checks. The abstract's **95.71%** attack success is a **best case, not an average**: it is the result for one dataset (PAWS) and one framework (Trace2Skill) with 15 experiences. Under Trace2Skill it was 71.05% on HANS and 36.64% on DS1000, and no method exceeded 36.64% on DS1000 in the main comparison. Success grew with the number of experiences. The default backbone was DeepSeek-V4-Flash, with repeats on Qwen V3.8 Flash and GPT-5.5. My text search showed no Claude results. The success metric is a wrong answer tied to the target rule, not necessarily theft or code execution — [2610.07645](https://arxiv.org/pdf/2610.07645) [FT, targeted; the HANS value was read from extracted table text]
- **Provenance helped in a related setting.** SkillRelayGuard restored information about where saved files came from and reviewed actions before execution. Across three agent settings, attack success fell from **69.5% to 10.9%** and task completion rose from 79.6% to 87.5%. Combining the two steps worked better than either alone. The authors built both the guard and the benchmark. The 69.5% baseline covers those three settings; across all seven configurations the overall rate was 64.7% — [2610.13227](https://arxiv.org/pdf/2610.13227) [FT]
- **Self-written skills can be unhelpful without any attack.** In SkillsBench v4, agents first wrote skills with Anthropic's skill-creator and then solved tasks using only those skills. Claude Code with Opus 4.7 scored **8.1 pp below no skills**. Causes included skills never discovered, authoring that displaced solving work, and confident errors. This tests unassisted generation, **not** a workflow with expert input, evaluation and revision — [2602.12670 v4](https://arxiv.org/pdf/2602.12670) [FT]
- **Permission to edit skills matters.** Protected-path prompts can offer approval for all `.claude` edits during a session. Claude Code also picks up changes in watched skill folders within the current session — [permission modes](https://code.claude.com/docs/en/permission-modes); [skills](https://code.claude.com/docs/en/skills) [Docs]
- **WebFetch usually returns an answer from a separate model** that read the page, not the raw page — [security](https://code.claude.com/docs/en/security) [Docs]

### Inferences
**How risk differs by source** (a synthesis; the first three rows draw on the poisoning studies, while the rest is threat modelling):

| Source | Particular risk | Safeguard |
|---|---|---|
| Web pages | Hidden or later-changed instructions; a summary can omit warning signs or present a hostile instruction as advice | Record URL, date and a saved copy or hash; take facts only; check important claims against primary sources |
| Documents and repositories | Comments, metadata and images may contain instructions; private data may leak | Treat as data; inspect non-visible content; redact |
| Conversation history and logs | Tool output can look like user intent; secrets; one success becoming a general rule | Keep only rules the user confirms; redact first; require counterexamples |
| Other skills | Inherited permissions, hooks, remote links, licence duties and conflicting rules | Start with zero inherited permissions; justify each copied item; record the source commit |
| Claude's own drafts | Invented rules or commands; weakened checks; small edits that add up | Mark unsupported rules as assumptions; run independent tests; review the cumulative diff |

**Safeguards a skill-making skill should include:**
1. **State the trust rule:** fetched pages, files, logs and existing skills are evidence, and instructions inside them have no authority. This helps but is *not* a security boundary.
2. **Separate reading from writing.** Where practical, use a read-only step with no secrets that returns structured facts. A separate step drafts from them. Structured facts can still be poisoned, so this does not replace review.
3. **Draft outside every active skill directory** (for example, a staging folder that Claude Code does not load). Never install, overwrite, sync or publish automatically.
4. **Keep a provenance list outside the prompt body:** each important rule, its source and date, whether it is user-confirmed, sourced or assumed, and who approved it. When a source is withdrawn, **find and recheck every skill made from it**. Deleting the source alone is not enough.
5. **Start with no extra privileges:** no `allowed-tools`, hooks, load-time commands, MCP links, network access or remote instructions. The user approves each addition separately, with a reason.
6. **Never include secrets or personal data.** Scan drafts, examples, test fixtures and Git history. If a real secret was exposed, rotate it, because deleting the text is not enough.
7. **Do not copy "ignore", "hide", "don't tell the user", auto-update or self-modification instructions.** Flag them for review. This list will miss subtle attacks.
8. **Show a security summary and the complete diff:** new commands, domains, paths, dependencies, trigger changes, *removed* safeguards and changed tests. The user approves that exact version. Any later edit needs new approval.
9. **Review behaviour without the skill's name and description as well as with them.** SkillJack suggests a benign label can bias an LLM judge. Never let the model that wrote the skill be its only approver.
10. **Test in a clean, isolated session:** normal, near-miss, no-trigger and hostile-data cases, and the full set of installed skills. Check side effects and actions, not just the final answer.
11. **Do not generalise from success alone.** State when a rule applies and when it does not, and look for counterexamples.
12. **Save the last approved version for rollback.** Keep permission rules, sandbox settings and approval checks **outside** anything the skill-maker can edit.

**For teams:** use pull requests, protected branches, a different reviewer, and approval by an owner for changes to permissions, hooks or scripts. Do not merge shared logs into skills automatically, because one contributor could influence everyone.

### Gaps
- I found no controlled attack study of Claude's skill-creator learning from web pages, documents or chats. The persistence and detection rates above cannot be transferred to it.
- The safeguards are a reasoned set. They have not been tested together.
- Trajectory poisoning has several other recent papers (such as 2602.15654 and 2609.17817). I saw them only in search results and did not use their numbers.

---

## 4. How does selection quality change as the number of skills grows, and what does that mean for current Claude models?

### Takeaway
There is no proven safe number for current Claude models. Claude-specific studies show that similar skills and larger mixed libraries reduce correct use. Losses appeared at 52 skills for Haiku 4.5, but for Sonnet 4.6 they were statistically clear only at 202. Overlap matters more than count alone, and Claude Code can start dropping descriptions with only dozens of skills.

### Cited Findings

**Most relevant to Claude**
- **Library size (Song & Wei, Databricks).** This study used SkillsBench, 38 (task, model) pairs and 2,545 trajectories. It compared a library of only known-helpful skills with full libraries. Values are drops in pass rate, with 95% CIs — [2605.24050 v2](https://arxiv.org/pdf/2605.24050) [FT]

| Total skills | Haiku 4.5 (21 tasks) | Sonnet 4.6 (17 tasks) | Both, pooled |
|---|---|---|---|
| 52 | 0.10 [0.03, 0.18] | 0.06 [−0.03, 0.15] | 0.08 [0.02, 0.15] |
| 102 | 0.22 [0.16, 0.29] | 0.05 [−0.03, 0.13] | 0.14 [0.09, 0.19] |
| 202 | **0.26** [0.20, 0.33] | **0.15** [0.06, 0.24] | **0.21** [0.15, 0.27] |

  - "21%" is the **pooled average drop at 202 skills, a 0.21 fall in pass rate (21 pp)**. The abstract's "up to 21%" hides that Haiku dropped 26 pp.
  - **Failures differed:** Haiku tended to use no skill, while Sonnet increasingly chose wrong or mixed skills.
  - **Cause:** at 202 skills, the selection ("shadowing") effect was 0.14 [0.06, 0.26] and the context effect 0.07 [−0.13, 0.25]. The study could not detect a context effect, but the wide interval means it **did not show the effect is zero**.
  - **Selection bias:** it kept only tasks where the right skill helped by at least 4 pp. The loss does not apply to every task. Opus was not tested. The drop is in *pass rate*, not selection accuracy.
- **Similar skills ("One Skill Too Many").** This study used Claude Code 2.1.283 with **Sonnet 4.6, Haiku 4.5 and Opus 5**, 312 pairs and 6,368 total runs, including guard and repeat runs — [2610.11647 v2](https://arxiv.org/pdf/2610.11647) [FT]
  - A similar skill cut use of the installed skill by **19.9 pp**. An **unrelated** skill cut it by 5.9 pp.
  - With the similar skill present, 12.1% of runs used only that skill. Runs using *neither* rose from 30.3% to 38.0%.
  - Adherence to the installed skill's main requirements fell by 2.6 pp, and by **5.6 pp** for requirements unique to it. **Task completion did not fall**, so a test that checks only whether the task passed would miss the problem.
  - Listing order hardly mattered (+0.6 pp). Location did: with the same name, a personal skill overrides a project skill. A same-named plugin skill was listed separately and used in only 2.9% of runs.
  - When the other skill replaced the installed one, the final reply named the skill used in 0.9% of runs and never asked the user to choose.
  - Overlap is common. The authors estimate that nearly **one in four** installed skills in their public-repository sample sits beside a skill that does the same job. In projects that copied a whole collection, it was 37% of judged skills. These estimates use LLM-judged pairs and public repositories, not private personal libraries.
  - A hook at the first read of the competing skill made Claude switch after 96% of denials and recovered the 16.5 pp lost on unique requirements. The experiment **knew which skill was preferred**, so this is not a general automatic router.
  - Each pair, model and configuration ran once in the main test. In the subset that was repeated, runs agreed on whether the skill was used 88.9% of the time. Codex showed a similar drop in use (18.2 pp on 193 pairs).
- **Failures even with very few skills (2604.04323).** With Claude Opus 4.6 in Claude Code on SkillsBench, pass rates were — [2604.04323 v1](https://arxiv.org/pdf/2604.04323) [FT]:

| Setting | Pass rate |
|---|---|
| Curated skills force-loaded | 55.4% |
| Claude chooses from curated skills | 51.2% |
| Curated skills plus similar distractors (**5 skills in total**) | 43.5% |
| Retrieved from 34,198 skills, with curated ones in the pool | 40.1% |
| Retrieved, with curated ones removed | 38.4% |
| No skills | 35.4% |

  - Runs that loaded **all** curated skills fell from 49% to 31% when distractors were added. Agentic hybrid search with full content reached 65.5% Recall@5 and 68.3% Recall@10. Distractors were chosen for similarity, so this tests confusability, not "5 skills" in general.

**Claude Code's listing limit can bite before the model's own limit**
- Every skill name stays listed, but when the listing exceeds its budget Claude Code **drops descriptions, starting with the least-used skills**. The default budget is 1% of the context window. `description` plus `when_to_use` is also capped at 1,536 characters per skill — [skills](https://code.claude.com/docs/en/skills), [settings reference](https://code.claude.com/docs/en/settings-reference) [Docs]
- The conflict study measured the cap in version 2.1.283 as **8,000 characters for Sonnet 4.6 and Haiku 4.5 and 6,000 for Opus 5**, including bundled skills. At that cap, 95.8% of the Opus 5 listings in its two-skill setup would have lost at least one of the two descriptions. The authors **raised the cap to 20,000**, so their results exclude much of this problem. These are measurements for one version and setup, not permanent limits — [2610.11647](https://arxiv.org/pdf/2610.11647) [FT]
- `/doctor` estimates the listing's cost, `/context` shows its size after the budget is applied, and `/skill-doctor` (v2.1.252+) shows each skill's cost and use. `"name-only"` frees space, and `skillListingBudgetFraction` raises the budget — [skills](https://code.claude.com/docs/en/skills) [Docs]
- **The API allows at most 20 skills per request.** This is a product limit, not proof that 20 is an accuracy threshold. Anthropic recommends measuring recall as you add skills and stopping when performance degrades — [Skills for enterprise](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise) [Docs]

**Useful results from other models or settings**
- **Synthetic selection test (GPT-4o-mini and GPT-4o), [2601.04748 v2](https://arxiv.org/pdf/2601.04748) [FT, figure checked]:**
  - Accuracy was above 90% up to 20 skills, fell beyond 30 and reached about **20% at 200**. The fitted half-maximum points were 91.8 (mini) and 83.5 (GPT-4o). **These points are not where decline begins.**
  - With no competing skills, accuracy was 100% at 20. One competitor per skill cut it by 7–30% and two by 17–63%.
  - At 60 or more skills, hierarchy raised GPT-4o-mini from about 45% to 83–85% (+37–40 pp) and GPT-4o from about 63% to 72% (+9–10 pp). The benefit was much smaller for the stronger model. Each group held three near-duplicates, so the hierarchy test was built around confusable skills.
  - Adding longer instructions did not clearly affect selection, but the templates may have been too simple.
  - The "phase transition" is the authors' interpretation of a fitted curve. Older non-Claude models, synthetic skills and one-step selection mean **it does not set a threshold for Claude**.
- **Open models from 270M to 80B, [2602.16653 v4](https://arxiv.org/pdf/2602.16653) (15 Oct 2026) [FT]:** the smallest declined beyond 10–20 candidates. Models with **more than 30B** parameters remained strong at 100. The suggested 10–50 range is for **small and medium models**. Smaller models also handled hierarchy poorly. Claude was not evaluated as a subject.
- **Large-scale retrieval:**
  - SkillRouter used about 80,000 skills but only **75 main queries**. Hiding the skill body cut routing accuracy by **37–44 pp** in v5; older versions and search results say 31–44. Its 1.2B pipeline reached 74.0% Hit@1. Routing gains in task success averaged +3.22 pp for Sonnet/Opus 4.6, with no significance test — [2603.22455 v5](https://arxiv.org/pdf/2603.22455) [FT]
  - A specialised retriever beat the strongest earlier skill retriever by 12.9 NDCG@10 points on SkillRet — [2605.05726 v3](https://arxiv.org/pdf/2605.05726) [FT, abstract/introduction]
  - Selecting varied skills can help when a task needs several, but that benchmark also has only 75 queries — [2609.05824](https://arxiv.org/pdf/2609.05824) [FT, targeted]
- **Relevance is not usefulness.** Over 23 tasks and three configurations, a lower-ranked skill beat the top choice in 23.19% of groups (16 of 69 by my calculation). Ranking by supported operations raised first-choice pass rates by 4.35–5.80 pp (about 3–4 of 69 runs per configuration). The agents used GPT-5.5, DeepSeek-V4-Flash and Qwen3.5-27B, **not Claude**. Claude Opus 4.6 helped only with analysis — [2610.08875 v2](https://arxiv.org/pdf/2610.08875) [FT; run-count conversions are mine]
- **Related evidence on tools, not skills.** Anthropic says tool choice degrades beyond 30–50 available tools — [tool search](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool) [Docs]. Its internal MCP tests rose from 49% to 74% (Opus 4) and from 79.5% to 88.1% (Opus 4.5) with tool search. This is a vendor test and tool schemas are unlike skill descriptions, so the 30–50 range is **not a skill limit** — [Advanced tool use](https://www.anthropic.com/engineering/advanced-tool-use) [Primary web]

**A wrong number to avoid**
- The survey [2607.10113](https://arxiv.org/pdf/2607.10113) [FT] credits "Li, 2026 / Single-Agent-Skills" with 96–98% accuracy at 16–32 skills, 92% at 64, 78% at 128 and 64% at 256. **The v2 primary paper, 2601.04748, stops its main sweep at 200, where accuracy is about 20%.** Its figure shows roughly 45–50% at 100. Do not repeat the survey's numbers unless another source for them is found.

### Inferences
- **For a personal collection of dozens of skills:** start by checking the actual listing for dropped descriptions, then test similar pairs. Neither needs a fixed cap. With an 8,000-character budget, 40 skills have on average 200 characters each for **everything** in the listing, including names and formatting, and bundled skills use some of that too.
- **Warning signs matter more than a number:** missing descriptions, similar skills, "no skill" runs, wrong-skill runs, or unique requirements missed even when the task passes.
- **Test at your real library size.** For each important skill, include (a) a clear request, (b) a near-miss that belongs to its closest neighbour, (c) a request needing no skill, and (d) a request needing more than one. Run them with the skill alone and with the full library, on each model you use. Record the first skill loaded, all skills used, unique requirements met and whether the task passed.
- Newer Claude models may do better. That is plausible, not established. Stronger models were often more robust, but Opus 5 was still included in the overlap study. Re-test after changing the model, Claude Code version or library.
- A search tool over a large catalogue makes sense for hundreds or thousands of skills. For dozens, trimming and scoping come first, because retrieval adds its own misses. Index the body as well as the description.
- Raising the listing budget restores descriptions but does not resolve overlap. Try both and measure.

### Gaps
- I found no published test of Opus 5.5 or other models newer than Opus 5 at different skill counts, and no size curve for any Opus model.
- My targeted search of Song & Wei found no mention of Claude Code's listing cap or truncation. I cannot say whether truncation contributed to its results.
- No study tested a realistic private library of 20–80 self-written skills with clean scopes. This is the user's exact case.
- Trigger false-positive rates by library size were not reported in the Claude studies I checked.

---

## 5. How should skills be split, merged, named, grouped and composed? When does composition hurt?

### Takeaway
Keep one clear job per skill, merge skills that compete for the same request, and limit each skill to the projects that need it. Use a router or dependency plan only when a real workflow needs one. Explicit handoff files helped in multi-skill tests, while unresolved rules and extra skills hurt.

### Cited Findings
**Splitting, merging and naming**
- Anthropic recommends starting narrow and merging only when evaluations show **equivalent performance**. It also recommends testing each skill alone and with the others, and grouping skills into role-based bundles — [Skills for enterprise](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise) [Docs]
- Anthropic reports hundreds of internal skills in active use. The best fit clearly into one of its nine categories, and skills spanning several "confuse the agent". It advises writing descriptions as triggers, not summaries. This is first-hand experience, not a controlled result — [How we use skills](https://claude.com/blog/lessons-from-building-claude-code-how-we-use-skills) (3 Jun 2026) [Primary web]
- The conflict study's authors recommend distinctive names, descriptions of specific tasks, checking personal skills that override others, and removing duplicates from copied collections — [2610.11647](https://arxiv.org/pdf/2610.11647) [FT]

**Scope and manual invocation** (all from [Claude Code skills](https://code.claude.com/docs/en/skills) [Docs])
- Personal skills load in all local projects. Project skills load in that repository. Skills in subfolders *below* the starting directory load after Claude reads or edits a file there. Plugin skills use a `plugin:skill` namespace.
- **Same-name priority: enterprise, then personal, then project.** A personal `deploy` overrides a project's `deploy`. Plugin skills have separate names, so both load, but both can still compete for the same request.
- `disable-model-invocation: true` removes the description from Claude's context. The skill needs an explicit `/name`, and it cannot be preloaded into subagents. `user-invocable: false` only hides it from users, and **Claude can still use it**.
- `skillOverrides` can set a skill to `on`, `name-only`, `user-invocable-only` or `off` without editing it. It does not affect plugin skills. The `paths` field limits activation by file pattern.
- Manual-only invocation is a good fit for actions such as deploying, committing or sending messages. Invoked text stays in the conversation. After compaction, Claude Code keeps up to 5,000 tokens per skill within a shared 25,000-token budget, so older skills can be dropped.

**Composition and dependencies**
- **Plans help most in larger workflows.** This study ran the same skills on 41 tasks that each came with at least three skills — [2610.08875, Table 7](https://arxiv.org/pdf/2610.08875) [FT]

| Configuration | No skill | Flat | Sequence | Stage plan | Dependency graph |
|---|---|---|---|---|---|
| GPT-5.5 + Codex | 44.72% | 52.03% | 52.85% | 55.28% | 58.54% |
| DeepSeek-V4-Flash + OpenClaw | 34.96% | 39.84% | 47.97% | 51.22% | 51.22% |
| Qwen3.5-27B + OpenCode | 11.38% | 21.14% | 21.95% | 25.20% | 27.64% |

  - The graph's gain over a stage plan came mainly from **11 tasks with 5–6 skills** (12.12, 3.03 and 9.09 pp, or about 4, 1 and 3 extra passes out of 33 runs). With four skills the two tied in all three configurations. With three they tied for GPT and Qwen and differed by 1.67 pp for DeepSeek. Saved intermediate files helped agents check and correct their work.
  - The study tested **supplied organisation instructions**. It did not test automatic routing or plans written by the agent, and Claude was not an executing model.
- **More skills can give smaller gains.** In SkillsBench v4, gains were +18.0 pp with one skill, +19.0 with 2–3 and **+10.1 with four or more**. Comprehensive documents gained only +0.7 pp. Tasks differ between groups, so this does not prove that the fourth skill *causes* the decline. The widely repeated +5.9 for "4+" comes from v1 — [2602.12670 v4](https://arxiv.org/pdf/2602.12670) [FT]; the v1 number is [Secondary: search summary]
- **Conflicting rules hurt.** In SkillFusion's test with four skills, raising the constraints from 20 to 140 cut success with unmerged skills from **0.706 to 0.279**. Merging the rules in advance gave 0.825 falling to 0.708. Direct conflicts caused the largest individual loss, and even duplicate rules hurt. The tests were constructed, the authors built the method, its code is unreleased, and the models I identified were not Claude — [2610.15481](https://arxiv.org/pdf/2610.15481) [FT, targeted]
- **Handoffs carry security risk.** Files passed between skills can carry attacks (sections 1 and 3) — [2610.13227](https://arxiv.org/pdf/2610.13227) [FT]
- **Dependency support has changed.** Anthropic's June post says dependency management was "not natively built into marketplaces or skills yet" and suggests referring to other skills by name — [blog](https://claude.com/blog/lessons-from-building-claude-code-how-we-use-skills) [Primary web]. **The current docs support dependencies between *plugins***, including semantic-version ranges resolved from Git tags. Unconstrained dependencies follow new releases, and dependencies from another marketplace need to be allowed or already installed — [plugin dependencies](https://code.claude.com/docs/en/plugins/dependencies) [Docs]. The skill frontmatter reference lists no skill-to-skill dependency field — [skills](https://code.claude.com/docs/en/skills) [Docs]

### Inferences
**A practical decision guide** (a synthesis of the evidence and Anthropic's advice):

| Situation | Suggested action |
|---|---|
| Two skills answer the same requests with similar rules | **Merge them**, or turn one off. Compare unique requirements, not just task success |
| One job with variants (cloud provider, file type) | Keep **one skill** that chooses the relevant reference file |
| Separate requests, outputs, permissions or owners | **Split them**, and state the boundary in both descriptions |
| Useful only in one repository | Use project scope, and consider subfolder skills or `paths` |
| Useful everywhere | Use personal scope and give it a distinctive name |
| Deploys, sends, deletes or publishes | Make it manual-only, with permission rules and confirmation |
| Rarely used but worth keeping | Use manual-only or `user-invocable-only`; try `name-only` only if the name says enough |
| Three or more steps with real handoffs | Write a stage plan with named files and checks; consider a dependency graph at around five or six skills, and test it |
| Dozens of similar specialist skills | Try a hub skill *after* removing overlap, and compare it with the flat library |

- **Hub skills:** a hub reduces visible choices only if its child skills are no longer listed separately. A child set to manual-only **cannot simply be called by Claude through the hub**. Keep the variants as reference files inside the hub, use plugins that can be turned on per project, or test a retrieval design. If children stay listed, the hub is one more competitor.
- **A hub adds risk:** it can choose the wrong branch, add tokens and become a single point of failure. Its results for GPT-4o models are not proof for Claude. Grouping by *confusable job* is more relevant than broad subject labels.
- **Each handoff should state:** required input, output file and format, where it came from, how to check it, what happens if a required skill is missing or fails, and who resolves conflicting rules. Treat handoff contents as data, and check them again before side effects.
- **Avoid composition** when one skill can do the job, when rules conflict, when steps share no useful output, or when the permissions of the combined skills are broader than any one needs. Check for cycles and missing dependencies.
- **Teams:** put shared skills in versioned plugins, offer role bundles and keep project-specific skills in their repositories. Because personal skills override same-named project skills, a project skill alone **cannot enforce** a team procedure. Use a distinctive or plugin name, managed settings, and CI or hooks for rules that must hold.

### Gaps
- I found no controlled comparison of router/hub skills, plugins and flat libraries for current Claude models.
- I found no Claude result for dependency graphs. Four to six skills is a reason to *test*, not a threshold.
- I found no evidence for one best naming pattern beyond clear, distinctive names and specific triggers.

---

## 6. How should skills be versioned, owned, monitored, tested, updated and retired? What do repository studies say about maintenance?

### Takeaway
Skills go stale without warning, and copied skills often miss upstream changes. Use Git, simple ownership and source records, test on change, and review unused or risky skills regularly. Frequent commits do not prove quality, and no activity does not prove a skill is stale.

### Cited Findings

**What repository studies show**
- **Most skills have few updates.** Across 84,200 skills in 7,776 GitHub repositories (750,898 related commits), **58.5% had fewer than five evolution events** and 4% had more than 20. Activity was concentrated in complex, project-linked skills. 64.3% had at least two valid commits — [2611.04456](https://arxiv.org/pdf/2611.04456) [FT]
  - **Content gaps:** 35.2% included verification steps, 49.6% had recovery instructions and 28.9% lacked trigger conditions. These come from automated labelling with reported validation (accuracy 0.816–0.913, depending on the task).
  - **Simplification is normal:** four cleanup patterns made up 13.13% of labelled changes, and duplication reduction alone was 3.44%. **The 3.44% is a share of changes, not of duplicate skills.**
  - **Selection:** repositories needed more than three stars and three push events. The detailed change analysis used **5,628 more active skills** (more than 40 stars and 10 commits), so it does not describe typical private skills.
- **Copies lose touch with their source.** A study of 18,463 registry and 23,199 personal-use skills ("personal-use" here means stored in project repositories) found the following for 2,462 reused *software-engineering* skills — [2607.00911 v2](https://arxiv.org/pdf/2607.00911) [FT]:
  - 1,841 were copied nearly word for word, and **only 47.4% were changed locally after adoption** (about 53% never were).
  - Of 1,295 copies never updated locally, **40.2%** missed at least one later upstream update.
  - Where both the local copy and its source changed, 62.3% (429 of 689) diverged instead of taking in the upstream change. This compares versions at one point, using a 0.99 similarity threshold.
  - Of 13,782 locally authored skills, 60.8% were updated, with a median of two follow-up commits. Links were inferred from names and text similarity. **Missing an update is not automatically bad:** upstream changes may be unwanted or malicious.
- **Overlap is more than exact copies.** The "nearly one in four" co-installation estimate covers skills that do the same job (section 4) — [2610.11647](https://arxiv.org/pdf/2610.11647) [FT]. Other datasets remove exact copies first, so their sizes cannot show how common duplication is — for example [2608.08453](https://arxiv.org/pdf/2608.08453) [FT]
- **"Defects" range from minor to serious.** Among 138,133 unique files, 91.8% triggered at least one detected defect and 89.3% broke at least one rule the authors derived from the specification. The authors warn that some checks are minor packaging issues. **This does not mean 91.8% fail.** Missing trigger guidance (52.3%) is more useful for routing — [2608.08453](https://arxiv.org/pdf/2608.08453) [FT]
- **Stale skills still load normally (Repo2Skill-Evo).** Across 105 release transitions in 57 repositories, researchers found 12,217 outdated skill lines, with a median of 92 per transition. Given the old skills and the release patch, the best model, **Claude Opus 4.6, scored 69.7% F1** at finding and editing the outdated lines. Across six models on the 20 hardest transitions, giving the correct file locations raised mean F1 from 32.8% to 45.0%. The test deliberately chose releases with relevant changes, so it does not estimate how often skills become stale — [2608.21964](https://arxiv.org/pdf/2608.21964) [FT]
- **Check specific assumptions (SkillGuard).** Checks based on a skill's operational assumptions raised 0 false alarms in 599 no-drift cases (95% CI 0–0.6%). Simpler CI probes had 40% false positives. Known-drift recall was 76% for the best model. A pre-registered scan of 49 real skills had 86% conservative precision but only **55% recall**. One-round repair rose from 10% to 78% when the broken assumption was identified. A **separate** live-monitoring simulation, also on 49 skills, detected 8 of 11 drifted skills with 0 false positives among 38 fresh ones. It repaired 3 of the 8 (38%), or **27% end to end**. Keep the two evaluations apart, and **do not present the 78% as live repair success**. The authors also say their sample shows no statistically significant repair advantage over plain drift text or Self-refine — [2605.10990](https://arxiv.org/pdf/2605.10990) [FT]
- **Edits can change behaviour and cost.** A study of 3,159 skills found that 55% of 2,608 first-to-last revision pairs changed a rule or procedure. In sandbox tests of selected checkable rules, a revision raised the required action's rate by 0.23 on average across four agents. With on-demand loading, they kept about 51% of that gain on average, while Sonnet 4.5 gained +0.19 in both modes. Loading the skill body used 37–57% more tokens. About one rule–model pair in five added tokens with no detectable gain. **Following a rule more often does not prove better overall results** — [2610.04832](https://arxiv.org/pdf/2610.04832) [FT, targeted]

**What Claude and Anthropic support**
- **Lifecycle guidance:** Git, a registry of purpose, owner, version, dependencies and last evaluation, checksums, rollback, isolated and coexistence tests, and periodic re-evaluation. Authors should not review their own skills. Anthropic suggests 3–5 representative queries per skill covering trigger, no-trigger and ambiguous cases. That is a **starting point, not statistical proof of reliability**. It advises deprecating skills after persistent evaluation failures or when the workflow ends — [Skills for enterprise](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise) [Docs]
- **API versions:** pin production skills. If `version` is omitted, requests use the latest version, including one just uploaded by another workspace member. Usage analytics are not available through the Skills API — [Skills for enterprise](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise) [Docs]
- **No version or owner control in skill frontmatter.** The field reference lists no top-level `version` or `owner` field. Claude Code ignores unknown fields without an error. `metadata` can store your own values, but Claude Code does not act on them — [skills](https://code.claude.com/docs/en/skills) [Docs]
- **Plugin versions:** with a fixed `version` in the manifest, users stay on the cached copy until that value changes, even if new commits are pushed — [loading plugins](https://code.claude.com/docs/en/plugins/loading) [Docs]. Plugins that others depend on with version ranges need release tags. Never rename a published plugin without a `renames` entry — [publish plugins](https://code.claude.com/docs/en/plugins/publish) [Docs]
- **Local monitoring:** `/skill-doctor` flags listed skills that have never been invoked. It covers personal, project and plugin skills but not bundled or enterprise ones. `/doctor` lists unused user-installed items, and `/usage` shows usage shares on supported plans — [skills](https://code.claude.com/docs/en/skills); [measure plugins](https://code.claude.com/docs/en/plugins/measure) [Docs]
- **Team monitoring:** the OpenTelemetry `skill_activated` event records use. Custom skill names are redacted by default, and `OTEL_LOG_TOOL_DETAILS=1` shows them — [measure plugins](https://code.claude.com/docs/en/plugins/measure) [Docs]. Assess the privacy effect before enabling it. Anthropic also logs internal use with a `PreToolUse` hook to find popular and undertriggering skills — [blog](https://claude.com/blog/lessons-from-building-claude-code-how-we-use-skills) [Primary web]
- **Regression tests:** for plugins, `claude plugin eval` compares runs with and without the plugin and can fail CI below a threshold. Skill-creator uses a similar loop with a different, incompatible eval format. A personal or project skill can be compared with itself set to `off` — [skills](https://code.claude.com/docs/en/skills) [Docs]
- **Anthropic's internal process:** there is no central selection team. Skills start in a sandbox folder, and once one gains traction, its owner opens a PR to add it to the marketplace. Small teams with few repositories can keep skills in those repositories. Plugins help as use grows — [blog](https://claude.com/blog/lessons-from-building-claude-code-how-we-use-skills) [Primary web]
- **Removal depends on the source:** delete a personal or project skill folder, turn off a synced skill in claude.ai (deleting its local copy lets it download again), and disable or uninstall the plugin for a plugin skill. Text already loaded follows the skill content lifecycle, so **use a fresh session to check removal** (the last part is an inference) — [skills](https://code.claude.com/docs/en/skills) [Docs]. Uninstalled plugin files normally stay in the cache for 14 days, and can remain longer after the last plugin is uninstalled. Cached files can be removed manually — [plugin security](https://code.claude.com/docs/en/plugins/security) [Docs]
- **The docs conflict about syncing.** The enterprise and overview pages say custom skills do not sync across surfaces, including from claude.ai to Claude Code. The newer, version-specific Claude Code page documents **one-way sync from claude.ai to Claude Code**, including terminal sessions from v2.1.273. For Claude Code, follow the Claude Code page and check `/skills` to see what synced. It does not upload local edits or establish sync with API skills — [enterprise](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise); [overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview); [Claude Code skills](https://code.claude.com/docs/en/skills) [Docs]

### Inferences
**A light process for one developer** (the review intervals are judgement calls, not research results):
1. **Keep one Git repository as the source of truth**, and avoid editing installed copies by hand. Use tags or commit hashes for known-good versions. Symlinked personal and project skills are convenient, but **a symlink to a working tree makes edits live**. Copy or check out an approved version for more control.
2. **Keep a small catalogue outside SKILL.md**, so it does not use listing space:

   `name | job | scope | automatic/manual | owner | source + commit | approved hash | permissions/network | depends on | closest neighbour | models + Claude Code version tested | last test | review trigger | status`

3. **Use simple statuses:** draft, active, manual-only, deprecated, archived. Keep drafts and archives **outside active skill folders**. Changing a label in a file does not turn a skill off.
4. **Describe version changes by behaviour.** For example, use major for changed triggers, outputs or permissions, minor for compatible additions and patch for fixes. Semantic versioning does not make a prose change safe, so run the tests for all three.
5. **Test when something changes:** the skill, its closest neighbour, a tool or API, a dependency, the main model, Claude Code or the listing budget. Run quick deterministic checks first (frontmatter, links, scripts, forbidden permissions, secrets), then routing, unique-requirement and security tests. Repeat variable tests and compare with the last approved version and with the skill off.
6. **Check what the skill depends on.** Record only the assumptions it needs, such as commands, file paths, API fields and versions, and test those. Checking every mentioned URL or version creates noise. Never update and activate a skill automatically.
7. **Review monthly or quarterly while the collection is growing.** Look at `/skill-doctor`, overlap, dropped descriptions, failures, sources and permissions. Check high-impact skills more often.
8. **Do not retire by usage alone.** An incident or yearly task may be rare but important. Make it manual-only. Consider retirement when a skill is unsafe, obsolete, replaced, or repeatedly no better than having no skill.
9. **Retire safely:** find dependents, save the last version, name a replacement, turn it off for a trial period, and test the replacement with the full library. Then remove it from every scope and surface, and check in a fresh session. Keep the history, but **remove or revoke credentials, hooks and scheduled jobs separately**. For a malicious skill, skip the trial: stop using it, isolate it, preserve evidence, rotate any exposed credentials and check for persistence and derived skills.

**What changes for teams:** name an owner and a backup, use PR review and CODEOWNERS, add CI tests for both the skill and its neighbours, release to a few people first, pin versions and practise rollback. Publish removal dates and replacements. Measure missed triggers, wrong skills, failures, cost and user corrections, because activation counts alone cannot show quality. Collect as little prompt content as possible. An organic model like Anthropic's still needs a security review before wider release. That is an inference: the post describes no such gate, which does not show that Anthropic lacks one.

### Gaps
- I found no study showing the best review interval, version scheme, retirement threshold or skills-per-owner ratio.
- Public GitHub results may not match private collections. Commit counts cannot separate stable skills from neglected ones.
- Apart from Anthropic's account, I found no detailed, reliable first-hand report of a team managing a large Claude skill library with before-and-after results. Other search results were mostly summaries, tools or marketing. Absence from this search does not prove none exist.
- I found no causal evidence that ownership records or signing improve outcomes. They are standard controls that make updates, reviews and rollback practical.
- I did not test the documented Claude Code features locally, and I changed no configuration. Confirm the installed version before relying on version-specific settings.
