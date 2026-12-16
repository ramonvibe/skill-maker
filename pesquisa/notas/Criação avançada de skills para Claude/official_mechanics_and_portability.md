# Official mechanics, formats and authoring guidance for agent skills (Claude first, portability second), as of 30 Nov 2026

## Q1. How are skills discovered, listed, triggered, loaded, kept in context and compacted in Claude Code, and what are the exact limits and frontmatter fields (including what breaks on claude.ai or the API)?

### Takeaway
A skill competes for attention in three places: a listing entry cut at 1,536 characters inside a listing budget of 1% of the context window, a body that enters once and stays, and a post-compaction copy limited to the first 5,000 tokens (25,000 across all skills). Claude Code ignores unknown frontmatter. claude.ai and the Skills API reject every key except `name`, `description`, `license`, `compatibility`, `metadata` and `allowed-tools`.

### Cited Findings

Unless a bullet says otherwise, it is documented behavior. Bullets that give advice say "guidance". Claude Code's latest release was 2.1.333 (30 Nov 2026) — [Claude Code changelog](https://code.claude.com/docs/en/changelog)

#### Quick limits table
| Limit | Value | Where it applies | Source |
|---|---|---|---|
| Listing entry (`description` + `when_to_use`) | truncated at 1,536 chars (`skillListingMaxDescChars`) | Claude Code | [Claude Code: Skills](https://code.claude.com/docs/en/skills), [Claude Code: Settings reference](https://code.claude.com/docs/en/settings-reference) |
| Whole listing | 1% of context window (`skillListingBudgetFraction` 0.01), or a fixed character count in `SLASH_COMMAND_TOOL_CHAR_BUDGET` | Claude Code | [Claude Code: Skills](https://code.claude.com/docs/en/skills), [Claude Code: Settings reference](https://code.claude.com/docs/en/settings-reference) |
| Re-attached after compaction | first 5,000 tokens per skill, 25,000 combined, most recent first | Claude Code | [Claude Code: Skills](https://code.claude.com/docs/en/skills), [Claude Code: Context window](https://code.claude.com/docs/en/context-window) |
| Skills preloaded into a subagent | first 32 distinct names (2.1.295) | Claude Code | [Claude Code changelog](https://code.claude.com/docs/en/changelog), [Claude Code: Subagents](https://code.claude.com/docs/en/sub-agents) |
| Skill hooks | 1,024 hooks and 16,384 matcher chars per skill source per session (2.1.304) | Claude Code | [Claude Code changelog](https://code.claude.com/docs/en/changelog), [Claude Code: Hooks](https://code.claude.com/docs/en/hooks) |
| `name` longer than 256 chars | ignored (2.1.292) | Claude Code | [Claude Code changelog](https://code.claude.com/docs/en/changelog) |
| `!` command timeout | 2 minutes | Claude Code | [Claude Code: Skills](https://code.claude.com/docs/en/skills) |
| `name` | 1-64 chars, `a-z0-9-` | spec, API | [Agent Skills specification](https://agentskills.io/specification), [Platform: Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) |
| `description` | 1-1,024 chars | spec, API | [Agent Skills specification](https://agentskills.io/specification), [Platform: Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) |
| `compatibility` | up to 500 chars | spec, Claude Code docs | [Agent Skills specification](https://agentskills.io/specification), [Claude Code: Skills](https://code.claude.com/docs/en/skills) |
| API upload | under 30 MB uncompressed | Skills API | [Platform: Skills API guide](https://platform.claude.com/docs/en/build-with-claude/skills-guide) |
| Skills per Messages request | 20 | API | [Platform: Skills API guide](https://platform.claude.com/docs/en/build-with-claude/skills-guide) |
| Skills per Managed Agents session | 500, deduplicated across agents | Managed Agents | [Managed Agents: Skills](https://platform.claude.com/docs/en/managed-agents/skills) |
| Body | under 500 lines and under 5,000 tokens. Guidance, not enforced | all | [Agent Skills specification](https://agentskills.io/specification), [Platform: Skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), [Platform: Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) |

#### Discovery and precedence
- Sources of skills: enterprise (`.claude/skills/` in the managed settings directory, e.g. `/etc/claude-code/.claude/skills/<name>/` on Linux), personal (`~/.claude/skills/`), project (`.claude/skills/` in the cwd and each parent up to the repo root), `--add-dir` directories, plugins, the claude.ai account sync and MCP servers. The `permissions.additionalDirectories` setting grants file access only and loads no skills — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- Nested subdirectory skills load only when Claude first reads or edits a file there. `/add-dir` loads them sooner (2.1.257+). With the Bash sandbox on, they load only if you start or `/cd` there (2.1.319+) — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- Precedence is enterprise > personal > project — [Claude Code: Skills](https://code.claude.com/docs/en/skills); contradicted as a general rule by [Agent Skills: Client implementation](https://agentskills.io/client-implementation/adding-skills-support), which calls project over user the universal convention
- Your skill beats a bundled skill, a same-named `.claude/commands/` file and, in local terminal sessions, a built-in command (but not its aliases). Exceptions as of 2.1.332: `ship`, `ship-local` and `steward` where `/ship` is available, and `computer-use` on Macs with computer use on. Plugin skills are namespaced `/plugin:skill`. Nested and added-directory clashes get path prefixes such as `/apps/web:deploy` (the added-directory prefix needs 2.1.309+) — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- Reserved folder names: `synced` (any capitalization), and `anthropic-skills` or `anthropic-skills:*` outside a plugin — [Claude Code: Skills](https://code.claude.com/docs/en/skills). Release 2.1.282 also covers the `claude-ai` namespace — [Claude Code changelog](https://code.claude.com/docs/en/changelog)
- Names with zero-width, control, private-use or direction-changing characters, unusual blanks, or `<` `>` are refused (2.1.299) — [Claude Code changelog](https://code.claude.com/docs/en/changelog)
- Symlinked skill folders are followed and deduplicated. A skill folder that contains `.claude-plugin/plugin.json` can load as the plugin `<name>@skills-dir`. In a project this needs workspace trust, and admins can block it — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- In a linked worktree, the search stops at the worktree root. From 2.1.277 the main checkout's skills load if the worktree has no `.claude/skills` at its root — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- SKILL.md text changes are detected live, except in bare mode. Run `/reload-skills` if a new skill doesn't appear. Changes to hooks, agents or MCP in a skill-folder plugin need `/reload-plugins` — [Claude Code: Skills](https://code.claude.com/docs/en/skills). A SessionStart hook can return `reloadSkills: true` — [Claude Code: Hooks](https://code.claude.com/docs/en/hooks)
- Custom commands are merged into skills. Files in `.claude/commands/` accept the same frontmatter except `name` and `paths` — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- In personal and project skills, frontmatter `name` sets the displayed and typed command unless that name is taken, and the directory name also works. In plugin skills, `name` replaces the last segment — [Claude Code: Skills](https://code.claude.com/docs/en/skills). Since 2.1.290 the listing shows both names when they differ; before that, a skill requested by its SKILL.md name could be missed — [Claude Code changelog](https://code.claude.com/docs/en/changelog)
- Cloud and Cowork sessions don't read the machine's `~/.claude/skills`. Use the claude.ai account, or commit the skill to the repo for cloud sessions. Desktop scheduled tasks run locally and do read it — [Claude Code: Skills](https://code.claude.com/docs/en/skills)

#### Sync from claude.ai
- Skills enabled on claude.ai are downloaded one way into `~/.claude/skills/synced/`. Local edits are never uploaded and may be overwritten. Terminal sync needs a claude.ai `/login` and feature-flag fetching. It checks about every 10 minutes when active and 40 when idle. `syncClaudeAiSkills: false` opts out, but Anthropic's `pdf` and `xlsx` always sync — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- The docs give 2.1.273+ as the minimum version for terminal sync — [Claude Code: Skills](https://code.claude.com/docs/en/skills), [Help Center: Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude); contradicted by [Claude Code changelog](https://code.claude.com/docs/en/changelog), which lists it under 2.1.275 (17 Sep 2026)
- A synced skill is `/name` if that name is free, otherwise `/anthropic-skills:name`. Full names appeared in 2.1.269, and lists show short names again from 2.1.281 — [Claude Code: Skills](https://code.claude.com/docs/en/skills), [Claude Code changelog](https://code.claude.com/docs/en/changelog)
- In terminal and VS Code sessions, a synced skill's `!` commands don't run, its `@` files aren't attached, and `${CLAUDE_PROJECT_DIR}` and `${CLAUDE_SESSION_ID}` aren't substituted (2.1.228+). Cloud sessions keep local behavior. Cowork on desktop replaces `!` commands with a policy placeholder. Synced frontmatter still applies — [Claude Code: Skills](https://code.claude.com/docs/en/skills)

#### Skills from MCP servers (beta)
- They are in public beta, work with connectors, servers you add and plugin servers, and are named `<server>:<skill>`. Connector names get a `claude_ai_` prefix, as in `claude_ai_Docs:pdf`. Plugin servers get `plugin_<plugin>_<server>`. The docs require 2.1.331+ — [Claude Code: MCP](https://code.claude.com/docs/en/mcp); [Claude Code changelog](https://code.claude.com/docs/en/changelog) lists them under 2.1.332 (25 Nov 2026)
- Ignored fields: `allowed-tools`, `disallowed-tools`, `hooks`, `model`, `effort`, `context`, `agent`, `background`, `shell`, `paths` and `metadata`. There are no `!` commands or `@` attachments, and PROJECT_DIR and SESSION_ID aren't substituted — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- In auto mode, a classifier decides whether the skill loads **without reading it**. Manual and `acceptEdits` modes prompt. "Allow this version" lasts until the server changes the skill's files — [Claude Code: MCP](https://code.claude.com/docs/en/mcp)
- Server-level rules look like `Skill(mcp__docs__*)`. The allow form belongs in user or managed settings. It doesn't work for connectors, `.mcp.json` servers or plugin servers — [Claude Code: MCP](https://code.claude.com/docs/en/mcp). An allow rule naming a single MCP skill can't skip the prompt — [Claude Code: Skills](https://code.claude.com/docs/en/skills)

#### Listing and triggering
- On overflow, every skill **name** stays. Descriptions are dropped starting with the **least-invoked** skills — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- If `description` is missing, Claude Code uses the first non-empty line of the markdown. Guidance: put the key use case first — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- `<` and `>` in descriptions show up as `&lt;` and `&gt;` — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- Frontmatter is read only if `---` is the file's first line. If the YAML doesn't parse, the body loads with no fields: `/name` works, but Claude has no description to match. Unknown fields are ignored without an error. Check with `claude plugin validate .claude/skills` (2.1.233+) or `--debug` — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- Booleans also accept yes/no/on/off/1/0 (2.1.218+) — [Claude Code: Skills](https://code.claude.com/docs/en/skills). Grok's terminal UI counts only the literal `true`, so write `true` or `false` — [Grok Build: Terminal UI skills](https://docs.grok.com/build/features/skills-plugins-marketplaces)
- On Windows, files with CRLF line endings and an unquoted colon or glob in the header lost that header until 2.1.333 — [Claude Code changelog](https://code.claude.com/docs/en/changelog)
- Claude matches the task against descriptions. Vague or overlapping ones cause wrong or missed loads — [Claude Code: Features overview](https://code.claude.com/docs/en/features-overview). Simple one-step tasks may not trigger a skill even when the description fits — [Agent Skills: Optimizing descriptions](https://agentskills.io/skill-creation/optimizing-descriptions)
- `/name` at the start of a message runs the skill. After plain text, `/name` (as a separate word with no punctuation attached) only **permits** Claude to run it for that message, including `disable-model-invocation` skills. The terminal can stack the first skill plus up to 5 more, and stacking ends at a forked skill. The SDK and `-p` load only the first — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- `paths` globs are relative to the working directory. Files outside it don't activate the skill — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- `skillOverrides` values are `on`, `name-only`, `user-invocable-only` and `off`. They don't apply to plugin skills. Permission rules are `Skill`, `Skill(name)` and `Skill(name *)`. Denying `Skill` disables all skills, but allow rules don't limit Claude to the named ones — [Claude Code: Skills](https://code.claude.com/docs/en/skills)

| Frontmatter | User can run | Claude can run | What is in context before invocation |
|---|---|---|---|
| default | yes | yes | description; the body loads on invocation |
| `disable-model-invocation: true` | yes | not on its own | nothing |
| `user-invocable: false` | no (hidden, and typing `/name` doesn't run it) | yes | description |

Source for the table: [Claude Code: Skills](https://code.claude.com/docs/en/skills)

- `disable-model-invocation: true` also blocks preloading into subagents and runs from session-scoped scheduled tasks — [Claude Code: Skills](https://code.claude.com/docs/en/skills). Since 2.1.222, Claude is told to ask the user to run a blocked skill rather than replicate it — [Claude Code changelog](https://code.claude.com/docs/en/changelog)

**Diagnostic tools**

| Tool | What it reports |
|---|---|
| `/doctor` | Estimate of the listing's cost and its largest contributors — [Claude Code: Skills](https://code.claude.com/docs/en/skills) |
| `/context` | Listing size after the budget is applied (since 2.1.196) — [Claude Code: Skills](https://code.claude.com/docs/en/skills) |
| `/skill-doctor` | Skills worth turning off, with usage — [Claude Code: Skills](https://code.claude.com/docs/en/skills) |
| `--debug` | Budget-overflow warnings in the debug log — [Claude Code: Skills](https://code.claude.com/docs/en/skills) |
| `claude plugin details <name>` | Estimated always-on and on-invoke tokens for a loaded plugin, by component. The always-on figure covers name + `description` + `when_to_use` — [Claude Code: Measure plugins](https://code.claude.com/docs/en/plugins/measure) |

#### Loading, lifecycle and compaction
- Rendered SKILL.md enters as one message and stays. The file isn't re-read on later turns. Guidance: write **standing instructions** rather than one-time steps — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- Re-invoking with identical rendered content adds only a short note. If arguments or `!` output changed the rendering, the full content is added again — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- After compaction, the most recent invocation of each skill is re-attached within the limits above. Older skills can be dropped entirely. Truncation keeps the **start** of the file, so put critical instructions there and re-invoke to restore the full text — [Claude Code: Skills](https://code.claude.com/docs/en/skills), [Claude Code: Context window](https://code.claude.com/docs/en/context-window)
- Since **2.1.304 (19 Oct 2026)** the skill **listing** is also sent again after compaction. Since 2.1.239, a reminder stops the original arguments from being treated as a new request. In 2.1.292, a fix stopped a summary that repeated `/name` from letting Claude run a user-only skill — [Claude Code changelog](https://code.claude.com/docs/en/changelog)
- Skills arrive as messages, so the cached prefix stays intact. A `model` override that differs from the session model forces a full cache miss for that turn — [Claude Code: Prompt caching](https://code.claude.com/docs/en/prompt-caching)

#### Claude Code frontmatter (all optional; only `description` is recommended)
| Field | Documented behavior |
|---|---|
| `name`, `description`, `when_to_use` | Name; trigger text; extra trigger text counted in the 1,536-character limit |
| `argument-hint`, `arguments` | Menu hint; named arguments for `$name` |
| `disable-model-invocation`, `user-invocable` | See the invocation table |
| `allowed-tools` | **Pre-approves tools but does not restrict them.** Cleared at the user's next message. Accepts spaces, commas or a YAML list. A project skill's grant applies even under `-p` in a never-trusted folder. Ignored under `allowManagedPermissionRulesOnly` (2.1.282+) |
| `disallowed-tools` | Removes tools until the next message |
| `model` | Applies for the turn when the **user** runs `/name`. When **Claude** runs the skill, the session keeps its model. In a fork, it sets the subagent's model |
| `effort` | Effort for the rest of the turn, `low` to `max` |
| `context: fork`, `agent`, `background` | Run as a subagent; its type (default general-purpose); background or wait (default `true`, forks only) |
| `hooks`, `paths`, `shell` | Skill hooks; path activation; `bash` or `powershell` |
| `metadata`, `license`, `compatibility` | Accepted, but Claude Code does not act on `metadata` or `compatibility` |

Source for the table: [Claude Code: Skills](https://code.claude.com/docs/en/skills)

- **Unresolved wording on `model`:** the docs say the session keeps its model when Claude runs the skill — [Claude Code: Skills](https://code.claude.com/docs/en/skills). Release 2.1.330 (20 Nov) says that, for non-fork skills Claude runs with a `model` setting, subagents, forks, compaction and `/recap` stay on the session's model — [Claude Code changelog](https://code.claude.com/docs/en/changelog). These may be compatible, but the changelog wording leaves open what `model` does for the main turn
- 2.1.259 (2 Sep) fixed `model:` being ignored in interactive sessions. 2.1.267 (9 Sep) fixed `effort:` being ignored on Opus 4.7, Opus 4.8 and Fable 5. 2.1.295 (8 Oct) fixed `allowed-tools` and `effort` sometimes being dropped. Older versions may not honor these fields — [Claude Code changelog](https://code.claude.com/docs/en/changelog)

#### What breaks outside Claude Code
- claude.ai upload, the Skills API and `package_skill.py` accept only **`name`, `description`, `license`, `compatibility`, `metadata` and `allowed-tools`**. Any other key is a hard error: `Unexpected key(s) in SKILL.md frontmatter: …` — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- So these keys break an upload: `when_to_use`, `argument-hint`, `arguments`, `disable-model-invocation`, `user-invocable`, `disallowed-tools`, `model`, `effort`, `context`, `agent`, `background`, `hooks`, `paths` and `shell` — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- `!` injection doesn't work in claude.ai chat or the API — [Claude Code: Skills](https://code.claude.com/docs/en/skills). Claude Code and Cowork replace `${CLAUDE_SKILL_DIR}`. For claude.ai chat, also keep a readable relative path — [claude.com: Skills how-to](https://claude.com/docs/skills/how-to)
- The installed skill-creator's `quick_validate.py` enforces:
  - the six keys above
  - a kebab-case `name` of 64 characters or fewer, with no leading, trailing or double hyphens
  - a `description` of 1,024 characters or fewer with no `<` or `>`
  - a `compatibility` of 500 characters or fewer
  - **exactly one SKILL.md per package** (its comments say claude.ai and the API reject nested ones)

  It does not check reserved words or whether `name` matches the folder. This copy differs from the public repo's — [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md)
- `package_skill.py` leaves out `evals/` at the skill root, `__pycache__`, `node_modules`, `*.pyc` and `.DS_Store` — [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md)

#### API, Managed Agents and Agent SDK
- The API requires `name` (64 characters or fewer, `[a-z0-9-]`, no XML tags, no reserved words `anthropic` or `claude`) and `description` (1-1,024 characters, no XML tags) — [Platform: Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- Messages API skills need the code execution tool. The container has **no network access and no runtime package installs** — [Platform: Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview), [Platform: Skills API guide](https://platform.claude.com/docs/en/build-with-claude/skills-guide)
- Files are copied to `/skills/{skill-name}/`, and Claude reads SKILL.md with bash. On upload, SKILL.md may sit at the root **or** in one enclosing folder. `display_name` is optional, up to 255 characters and not unique — [Platform: Skills API guide](https://platform.claude.com/docs/en/build-with-claude/skills-guide)
- Each version is a full snapshot and must keep the same `name`. Guidance: pin versions in production. Changing the skills list or its order, or getting a new description through `latest`, can break the prompt cache. Skills are shared across the workspace, and the feature is not ZDR-eligible — [Platform: Skills API guide](https://platform.claude.com/docs/en/build-with-claude/skills-guide)
- Cost levels: about 100 tokens of metadata per skill, a body under 5k tokens, and nothing for resources until they are read. Only a script's output enters context when it is run — [Platform: Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- Managed Agents: more skills slow sandbox startup. Repo skills load only from a mounted GitHub repo's root at exactly `.claude/skills/<name>/SKILL.md`, and need the `read` tool and a cloud sandbox — [Managed Agents: Skills](https://platform.claude.com/docs/en/managed-agents/skills)
- Agent SDK: skills load only from the filesystem. The `skills` option takes `"all"`, a list or `[]`. It is not a sandbox: files stay readable, and subagents and `/name` aren't restricted — [Agent SDK: Skills](https://code.claude.com/docs/en/agent-sdk/skills)

### Inferences
- Trigger text has four budgets: 1,024 characters (portable limit), 1,536 (Claude Code entry), 1% of the window (all skills together) and possibly none (a rarely used skill whose description was dropped). A clear `name` matters because it always survives.
- Because rarely used skills lose their descriptions first, a new skill in a crowded setup could stay undiscovered, which keeps its use low. Check `/context` and the debug log before rewriting a description that "doesn't trigger".
- A failing `description` should be debugged in this order: does the YAML parse, is the skill listed, is its description still present, is the task complex enough, and only then is the wording at fault.
- Build the skill from one portable core. Add Claude Code-only keys only to a copy that won't be uploaded to claude.ai or the API.

### Gaps
- I did not test what claude.ai enforces for description length or ZIP layout. I found no claude.ai upload size limit in the pages I read; the 30 MB limit is documented for the API.
- I found no official explanation for the docs and changelog giving different minimum versions. A staged rollout is possible but unconfirmed.
- Claude Code docs don't list `.agents/skills/`, and a search of the 28 docs pages I had downloaded found no mention of it. I didn't search the whole docs site or test it.
- I didn't verify the `model` behavior noted above by running it.
- The limits here come from docs and release notes. I ran no tests of Claude Code's behavior.

## Q2. When should you use a skill vs CLAUDE.md/rules, hooks, subagents, MCP, plugins or scripts, and how do they compose?

### Takeaway
Use skills for know-how and procedures needed only sometimes, and hooks, permissions or scripts for anything that must always hold. Three names mislead: `context: fork` doesn't inherit the conversation, `allowed-tools` doesn't restrict tools, and a subagent's `skills:` list is not an allowlist.

### Cited Findings

#### Choosing (official guidance)
| Need | Use | Source |
|---|---|---|
| Facts and rules for every session (under 200 lines) | CLAUDE.md | [Claude Code: Memory](https://code.claude.com/docs/en/memory), [Claude Code: Features overview](https://code.claude.com/docs/en/features-overview) |
| Constraints for certain files | path-scoped rules | [Claude Code: Memory](https://code.claude.com/docs/en/memory), [Steering Claude Code](https://claude.com/blog/steering-claude-code-skills-hooks-rules-subagents-and-more) |
| A procedure or reference needed only sometimes | skill | [Claude Code: Features overview](https://code.claude.com/docs/en/features-overview), [Claude Code: Best practices](https://code.claude.com/docs/en/best-practices) |
| Something that must happen every time | hook; an instruction is "a request, not a guarantee" | [Claude Code: Features overview](https://code.claude.com/docs/en/features-overview) |
| A rule that can't bend | hook or deny rule | [Claude Code: Best practices](https://code.claude.com/docs/en/best-practices) |
| Side work that would flood context | subagent; use a skill when you want to see and steer each step | [Claude Code: Features overview](https://code.claude.com/docs/en/features-overview), [Steering Claude Code](https://claude.com/blog/steering-claude-code-skills-hooks-rules-subagents-and-more) |
| Access to an external system | MCP, or a CLI if one exists; the skill supplies the know-how | [Claude Code: Features overview](https://code.claude.com/docs/en/features-overview), [Claude Code: Best practices](https://code.claude.com/docs/en/best-practices) |
| The same setup in a second repo | plugin | [Claude Code: Features overview](https://code.claude.com/docs/en/features-overview) |
| How responses read | output style | [Steering Claude Code](https://claude.com/blog/steering-claude-code-skills-hooks-rules-subagents-and-more) |

- Make a skill when you keep typing the same prompt, paste a playbook for the third time, or a CLAUDE.md section has grown into a procedure — [Claude Code: Features overview](https://code.claude.com/docs/en/features-overview), [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- For workflows with side effects, such as releases, add `disable-model-invocation: true` — [Claude Code: Best practices](https://code.claude.com/docs/en/best-practices)
- The CLAUDE.md rule also applies to skills: write down only what Claude can't find on its own — [Claude Code: Best practices](https://code.claude.com/docs/en/best-practices)
- Current guidance says the context window is rarely the main constraint now, and delegating the same task doesn't improve the answer. Subagents still suit parallel work, noisy output and independent review — [Claude Code: Best practices](https://code.claude.com/docs/en/best-practices). This narrows the context-isolation advice in [Claude Code: Features overview](https://code.claude.com/docs/en/features-overview)
- If Claude stops following a skill: move must-always rules to a hook in settings or a plugin, word judgment guidance to cover the whole task ("Run the tests after every edit"), keep key content near the top, and re-invoke after compaction — [Claude Code: Skills](https://code.claude.com/docs/en/skills)

#### `context: fork`
- It starts a **new subagent that does not see the conversation**, with SKILL.md as its prompt. It needs an explicit task, not just guidelines — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- Forks run **in the background by default since 2.1.218 (22 Jul 2026)** with a narrower tool set. `background: false` waits and keeps the full set — [Claude Code: Skills](https://code.claude.com/docs/en/skills), [Claude Code changelog](https://code.claude.com/docs/en/changelog)
- It always waits in `-p` and SDK runs, when background tasks are disabled, when the same skill is already running, and in session-scoped scheduled tasks — [Claude Code: Skills](https://code.claude.com/docs/en/skills). Workflow agents also wait and receive the result (fixed in 2.1.295) — [Claude Code changelog](https://code.claude.com/docs/en/changelog)
- Background edits fall outside `/rewind` checkpoints. `agent: Explore` and `agent: Plan` start without CLAUDE.md and git status — [Claude Code: Skills](https://code.claude.com/docs/en/skills)

#### Subagents that preload skills
- The `skills:` field injects each skill's **full content** at startup. It is **not an allowlist**. To block skills, leave `Skill` out of `tools` or add it to `disallowedTools` — [Claude Code: Subagents](https://code.claude.com/docs/en/sub-agents)
- It can't preload `disable-model-invocation` skills. Missing or disabled skills are skipped with a debug-log warning. Subagents don't inherit skills already invoked in the main conversation, and built-in agents don't preload any — [Claude Code: Subagents](https://code.claude.com/docs/en/sub-agents)

#### Hooks in a skill
- Skill hooks register **on invocation**. They are removed when you exit or leave the conversation (for example with `/clear` or `/resume`), **not** when the skill's task ends. Subagent hooks last only while that subagent runs — [Claude Code: Hooks](https://code.claude.com/docs/en/hooks)
- `once: true` removes a hook after its first **successful** run. A failure, exit code 2 or a timeout leaves it in place. It works only in skill frontmatter — [Claude Code: Hooks](https://code.claude.com/docs/en/hooks)
- `strictPluginOnlyCustomization` with `hooks` disables personal and project skill hooks and also drops that skill's `allowed-tools`. Hooks in a project skill can run under `-p` in an untrusted folder — [Claude Code: Hooks](https://code.claude.com/docs/en/hooks)
- **A typed `/skill` bypasses PreToolUse(Skill).** Use `UserPromptExpansion` for typed commands — [Claude Code: Hooks](https://code.claude.com/docs/en/hooks). Since 2.1.299, UserPromptSubmit hooks run before skills expand, so a skill's own UserPromptSubmit hook first runs on the next prompt — [Claude Code changelog](https://code.claude.com/docs/en/changelog), [Claude Code: Hooks](https://code.claude.com/docs/en/hooks)
- **`PreSkillShellCommand` (2.1.332)** can block injected `!` commands but can't approve or change them. PreToolUse doesn't fire for these commands. Put the hook in settings or a plugin: a skill's own hooks don't cover its first load, subagent loads or forked runs — [Claude Code: Hooks](https://code.claude.com/docs/en/hooks), [Claude Code changelog](https://code.claude.com/docs/en/changelog)
- Since 2.1.325, scheduled tasks and `/loop` ask before running a skill that declares `allowed-tools` or hooks, unless `Skill(name)` is allowed — [Claude Code changelog](https://code.claude.com/docs/en/changelog)

#### Dynamic context injection (`!`)
- Inline `` !`cmd` `` works only at the start of a line or after whitespace. Use a ` ```! ` block for multi-line commands. Substitution runs once and its output isn't scanned again — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- Commands run in the session shell's cwd, and bash output includes stderr. Large output becomes a file path and a preview — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- **A failing command aborts the whole invocation**, except exit code 1 from search and comparison commands. Add `|| true` to other commands expected to fail — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- Injected commands never prompt. Outside auto mode, a command that isn't allowed aborts the skill, so pre-approve it with `allowed-tools`; deny and ask rules still abort. In auto mode, a command needing approval becomes an instruction for Claude to run first, but a forked skill that sets `agent` still aborts — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- `disableSkillShellExecution` turns injection off, except in bundled and managed skills. `ultrathink` anywhere in a skill requests deeper reasoning — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- Commands containing raw control characters are refused (2.1.290) — [Claude Code changelog](https://code.claude.com/docs/en/changelog)

#### Arguments and variables
- Available forms are `$ARGUMENTS`, `$ARGUMENTS[N]`, `$N` (**0-based**) and `$name` through `arguments`. Indexed forms use shell-style quoting — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- A missing indexed argument stays as literal text. A missing named one becomes empty. If no placeholder receives an argument, `ARGUMENTS: …` is appended. Escape with `\$1`. Placeholders inside argument values aren't expanded — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- Variables: `${CLAUDE_SESSION_ID}`, `${CLAUDE_EFFORT}`, `${CLAUDE_SKILL_DIR}`, `${CLAUDE_PROJECT_DIR}` and, in plugin skills, `${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_PLUGIN_DATA}`. SKILL_DIR and PROJECT_DIR (plus the plugin variables in plugin skills) also work in `allowed-tools` Bash rules — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- To run a bundled script without a prompt, set `allowed-tools: Bash("${CLAUDE_SKILL_DIR}/scripts/render.sh" *)` and use the same quoted path in the body — [Claude Code: Skills](https://code.claude.com/docs/en/skills)

#### Persistent data, dependencies and composition
- `${CLAUDE_PLUGIN_DATA}` resolves to `~/.claude/plugins/data/<id>/`. It survives updates and is created when first referenced — [Claude Code: Plugin components](https://code.claude.com/docs/en/plugins/components)
- An Anthropic staff post suggests a config.json for setup, and logs, JSON or SQLite for memory, with `${CLAUDE_PLUGIN_DATA}` as the stable location — [How we use skills, 3 Jun 2026](https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/)
- The same post (June 2026) says skill dependencies aren't built in, so refer to other skills by name — [How we use skills, 3 Jun 2026](https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/)
- Verification can be a **standalone** skill you run deliberately, **embedded** in the producing skill, or **chained** from one skill to the next. Embedding works only in skills you can edit. For built-in or plugin-managed skills, write a wrapper that invokes the original and then your verification skill. Test a fresh task to confirm the new step runs — [Building verification loops with skills](https://claude.com/blog/building-verification-loops-in-claude-code-with-skills)

#### Scripts
- Say whether Claude should **run** or **read** each script. Handle errors in the script rather than leaving them to Claude, and explain constants. For risky batch work, use plan-validate-execute with specific error messages — [Platform: Skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Scripts must not prompt interactively (a "hard requirement"). Recommended: concise `--help`, structured stdout with diagnostics on stderr, idempotency, `--dry-run`, distinct exit codes, pinned versions, PEP 723 with `uv run`, and bounded output (many harnesses truncate at 10-30K characters). Script paths are relative to the skill root, even inside reference files — [Agent Skills: Using scripts](https://agentskills.io/skill-creation/using-scripts)
- Bundle a script when runs keep rewriting the same helper — [Agent Skills: Best practices](https://agentskills.io/skill-creation/best-practices), [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md)

#### Kinds of skill
- Anthropic staff list nine internal categories: library/API reference, product verification, data fetching and analysis, business process automation, scaffolding and templates, code quality and review, CI/CD and deployment, runbooks, and infrastructure operations. The best skills fit one cleanly, and verification had the most measurable effect on output quality internally — [How we use skills, 3 Jun 2026](https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/)
- Anthropic also separates **capability uplift**, which models may outgrow (evals show when), from **encoded preference**, which lasts longer — [Improving skill-creator, 3 Mar 2026](https://claude.com/blog/improving-skill-creator-test-measure-and-refine-agent-skills)

### Inferences
- Enforcement, weakest to strongest: skill text, a script that checks its own inputs and outputs, then a hook, deny rule or sandbox. A skill can point to the last group but shouldn't stand in for it.
- A PreToolUse usage logger, as suggested in [How we use skills, 3 Jun 2026](https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/), misses typed `/skill` calls because those don't fire that hook ([Claude Code: Hooks](https://code.claude.com/docs/en/hooks)).
- Don't keep state in a synced skill folder, because a sync can overwrite it.
- Use `!` only for cheap, read-only, pre-approved facts. For anything that might fail, a normal script step leaves Claude able to recover.
- Use `context: fork` only for self-contained tasks whose SKILL.md holds the full brief. Set `background: false` if the next step needs the result or the skill needs all tools.

### Gaps
- Plugin-level dependencies now have a page, https://code.claude.com/docs/en/plugins/dependencies. I saw it only in the docs index, so I can't say whether it covers skill-to-skill dependencies.
- I read only part of the MCP skills section: naming, approvals and some rules.

## Q3. Where do official sources disagree, and what is the best reconciled rule?

### Takeaway
Most conflicts come from guidance of different ages or from different products. Prefer the current product docs for behavior, the strictest limit for portability, and plain imperatives with scope and a short reason for wording. Test the trigger text separately from the body.

### Cited Findings

Each item gives the conflicting sources. The matching reconciled rule has the same number under Inferences.

1. **Description voice**
   - "Always write in third person" — [Platform: Skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices). Google's Antigravity docs agree — [Antigravity: Agent skills](https://antigravity.google/docs/skills/)
   - Contradicted by [Agent Skills: Optimizing descriptions](https://agentskills.io/skill-creation/optimizing-descriptions) and [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md), which want the imperative "Use this skill when…"
   - The platform best-practices page's own "effective" examples are verb-led and followed by "Use when…" — [Platform: Skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
   - A description tells the model when to trigger; it isn't a summary — [How we use skills, 3 Jun 2026](https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/)
2. **Pushiness of descriptions**
   - Claude undertriggers, so be "a little bit pushy" — [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md), [skill-creator, public repo](https://github.com/anthropics/skills/tree/main/skills/skill-creator); [Agent Skills: Optimizing descriptions](https://agentskills.io/skill-creation/optimizing-descriptions) agrees
   - Prompts tuned against undertriggering may now overtrigger. Use "Use this tool when…" instead of "CRITICAL: You MUST", and remove "If in doubt, use [tool]". The text names Opus 4.5 and 4.6, and says to test model-specific techniques before using them on another model — [Claude prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
   - A broad description steals triggers from other skills — [Platform: Skills for enterprise](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise)
   - **The most direct reconciliation found** is Anthropic's public prompt-audit reference (last commit 9 Oct 2026). Trigger text, including a skill's `description`, "may legitimately carry calibrated urgency, because skills currently under-trigger", ideally tuned against a trigger eval. Text about behavior "should explain rather than shout" — [Anthropic prompt-audit reference](https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-audit.md)
   - It also flags descriptions that grow by one near-synonymous phrase per missed trigger. Name general categories of intent instead — [Anthropic prompt-audit reference](https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-audit.md)
3. **MUST/ALWAYS vs plain wording**
   - For emphasis: the PDF (Jan 2026) suggests `## Critical` headers, "CRITICAL:", repetition and anti-laziness notes (which it says work better in user prompts) — [Complete Guide PDF, Jan 2026](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf). The platform best-practices page uses "ALWAYS use this exact template" and gives "MUST filter" as wording Claude A might suggest — [Platform: Skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
   - Against: current models follow a plainly worded line, and extra emphasis "mostly makes Claude over-apply the rule" — [Claude Code: Best practices](https://code.claude.com/docs/en/best-practices). All-caps ALWAYS or NEVER is a "yellow flag", although that skill uses all caps itself — [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md). Prefer judgment over rules; removing repeated instructions worked — [New rules of context engineering, 24 Jul 2026](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/)
   - "Never" is treated as **absolute** on Fable 5.2, so state its scope, reason and exceptions — [Prompting Fable 5.2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2)
   - Weak wording also fails. "Try to" or "if possible" on a real requirement is read as permission to under-deliver. Emphasis isn't banned, but use it as a tested fix for one instruction — [Anthropic prompt-audit reference](https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-audit.md)
4. **How much "why"**
   - "State what to do rather than narrating how or why" — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
   - Contradicted by [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md) ("Explain the why"), [Claude prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) (give the motivation), [Agent Skills: Best practices](https://agentskills.io/skill-creation/best-practices) (for flexible instructions), [Steering Claude Code](https://claude.com/blog/steering-claude-code-skills-hooks-rules-subagents-and-more) and [Anthropic prompt-audit reference](https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-audit.md) (keep the reasons behind constraints, but drop incident history, PR numbers and dated narratives)
5. **Table of contents in reference files**
   - Over 100 lines, because Claude may preview a file with a partial read such as `head -100` — [Platform: Skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
   - Contradicted by [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md) and [skill-creator, public repo](https://github.com/anthropics/skills/tree/main/skills/skill-creator): over 300 lines
6. **Body size**
   - Under 500 lines — [Platform: Skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), [Claude Code: Skills](https://code.claude.com/docs/en/skills), [Agent Skills specification](https://agentskills.io/specification), [claude.com: Skills how-to](https://claude.com/docs/skills/how-to). skill-creator calls that "ideal" and allows more — [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md)
   - Under 5k tokens — [Platform: Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview), [Agent Skills specification](https://agentskills.io/specification), [Agent Skills: Best practices](https://agentskills.io/skill-creation/best-practices)
   - Contradicted by [Complete Guide PDF, Jan 2026](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf) (under 5,000 **words**) and [Gemini CLI: Skill best practices](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/skills-best-practices.md) (under 5k words)
   - Only the first 5,000 tokens of each skill survive compaction — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
   - The installed skill-creator is 507 lines and 5,744 words, so it misses all three targets — [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md)
7. **Description length**
   - 1,024 characters — [Agent Skills specification](https://agentskills.io/specification), [Platform: Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview), [claude.com: Skills how-to](https://claude.com/docs/skills/how-to)
   - Contradicted by [Help Center: Create custom skills, 30 Oct 2026](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills) (30 Oct 2026): 200 characters
   - Claude Code cuts `description` + `when_to_use` at 1,536 in its listing — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
   - skill-creator suggests about 100-200 words within a hard limit of 1,024 characters. Its prompt says longer text is truncated, but its validator rejects it — [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md)
8. **Name, file name and extra fields**
   - The Help Center article allows a "human-friendly" name such as "Brand Guidelines", writes `skill.md`, and lists a `dependencies` field — [Help Center: Create custom skills, 30 Oct 2026](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)
   - Contradicted by [Agent Skills specification](https://agentskills.io/specification), [Platform: Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) and [claude.com: Skills how-to](https://claude.com/docs/skills/how-to) (kebab-case), [Complete Guide PDF, Jan 2026](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf) (exact `SKILL.md`) and [Claude Code: Skills](https://code.claude.com/docs/en/skills) (the uploader rejects unknown keys)
   - The folder must match `name` — [Agent Skills specification](https://agentskills.io/specification), [claude.com: Skills how-to](https://claude.com/docs/skills/how-to), [VS Code: Agent skills reference, 26 Nov 2026](https://github.com/microsoft/vscode-docs/blob/main/docs/agents/reference/agent-skills-reference.md). The PDF says "should" — [Complete Guide PDF, Jan 2026](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf). Claude Code lets them differ — [Claude Code: Skills](https://code.claude.com/docs/en/skills). Clients are advised to warn and load — [Agent Skills: Client implementation](https://agentskills.io/client-implementation/adding-skills-support)
   - The platform best-practices page says to consider gerund names but accepts noun phrases and action names — [Platform: Skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
   - Reserved words `claude` and `anthropic` are platform rules — [Platform: Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview). They aren't in the spec — [Agent Skills specification](https://agentskills.io/specification). The PDF varies between "in name" and "prefix" — [Complete Guide PDF, Jan 2026](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf)
9. **ZIP layout:** claude.ai wants the skill folder at the top level — [claude.com: Skills how-to](https://claude.com/docs/skills/how-to), [Help Center: Create custom skills, 30 Oct 2026](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills). The API also accepts SKILL.md at the root — [Platform: Skills API guide](https://platform.claude.com/docs/en/build-with-claude/skills-guide)
10. **Sync:** custom skills don't sync across surfaces — [Platform: Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview), [Platform: Skills for enterprise](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise); contradicted by [Claude Code: Skills](https://code.claude.com/docs/en/skills) and [Help Center: Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude), which document claude.ai to Claude Code sync
11. **Document skills in Claude Code:** pre-built ones aren't available — [Platform: Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview); contradicted by [Claude Code: Skills](https://code.claude.com/docs/en/skills), which says `pdf` and `xlsx` always sync
12. **Plans and status**
    - Skills are available on Free and paid plans — [Help Center: Create custom skills, 30 Oct 2026](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills), [Help Center: Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude). The platform overview lists Pro, Max, Ultra, Team and Enterprise for custom skills — [Platform: Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
    - The API is still described as beta — [Help Center: Create custom skills, 30 Oct 2026](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills), [Help Center: Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude); contradicted by [Platform release notes](https://platform.claude.com/docs/en/release-notes/overview), where it left beta on 19 Aug 2026
13. **Eval tools and file formats**
    - No built-in way to run skill evals, and no need for a "writing skills" skill — [Platform: Skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices). skill-creator doesn't run automated suites — [Complete Guide PDF, Jan 2026](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf). Both are out of date given [Improving skill-creator, 3 Mar 2026](https://claude.com/blog/improving-skill-creator-test-measure-and-refine-agent-skills) (3 Mar 2026) and [Claude Code: Plugin evals](https://code.claude.com/docs/en/plugin-evals)
    - skill-creator uses `evals/evals.json`, which can't be interchanged with plugin eval files — [Claude Code: Skills](https://code.claude.com/docs/en/skills), [Claude Code: Plugin evals](https://code.claude.com/docs/en/plugin-evals). The public copies and the open guide also use evals.json — [skill-creator, public repo](https://github.com/anthropics/skills/tree/main/skills/skill-creator), [skill-creator, official plugin](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/skill-creator), [Agent Skills: Evaluating skills](https://agentskills.io/skill-creation/evaluating-skills)
    - Contradicted by the newer **synced copy**, which writes plugin-eval-style case folders: `evals/<case>/{prompt.md,case.yaml,graders/*.md,files/}`. It reads evals.json but doesn't edit or convert it unless asked. If both cover a test, the folder wins — [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md)
14. **Examples**
    - Use 3-5 diverse examples in `<example>` tags — [Claude prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices). The platform best-practices page and Howto also recommend examples — [Platform: Skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), [claude.com: Skills how-to](https://claude.com/docs/skills/how-to). Use canonical ones, not a long list of edge cases — [Effective context engineering, 2025](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
    - Contradicted for **tool use** by [New rules of context engineering, 24 Jul 2026](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/) (24 Jul 2026): examples constrain newer models, so design expressive interfaces instead
    - Models copy an example's length, tone and structure. Avoid a single gold output, use several varied examples labeled illustrative, and keep examples that set a format-sensitive output — [Anthropic prompt-audit reference](https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-audit.md)
15. **Verification**
    - Build validation loops — [Platform: Skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), [Agent Skills: Best practices](https://agentskills.io/skill-creation/best-practices), [Building verification loops with skills](https://claude.com/blog/building-verification-loops-in-claude-code-with-skills), [How we use skills, 3 Jun 2026](https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/)
    - Contradicted for generic wording by [Prompting Opus 5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5): remove general verification lines and "use a subagent to verify", because they cause over-verification
    - Add a line asking for a real check if checks are skipped: Sonnet 5.5 at `low` — [Prompting Sonnet 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5); Haiku 5.5 at `low` and `medium` — [Prompting Haiku 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-haiku-5-5)
    - A concrete check for Claude to pass is still worthwhile; "keep going" and "don't be lazy" lines aren't — [Claude Code: Best practices](https://code.claude.com/docs/en/best-practices)
16. **`allowed-tools`**
    - "Restrict tool access" — [Complete Guide PDF, Jan 2026](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf); contradicted by [Claude Code: Skills](https://code.claude.com/docs/en/skills) (pre-approval only)
    - The spec calls it experimental, with a space-separated string such as `Bash(git:*)` — [Agent Skills specification](https://agentskills.io/specification). Claude Code also accepts commas and lists, with `Bash(git add *)` examples — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
    - Copilot uses it for pre-approval — [GitHub Copilot CLI: Add skills](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills). In Grok's terminal UI it doesn't grant or restrict anything — [Grok Build: Terminal UI skills](https://docs.grok.com/build/features/skills-plugins-marketplaces). Claude Code ignores it for MCP skills — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
17. **Scope of one skill:** several focused skills — [Help Center: Create custom skills, 30 Oct 2026](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills), [claude.com: Skills how-to](https://claude.com/docs/skills/how-to), [OpenAI: Build skills](https://learn.chatgpt.com/docs/build-skills). But skills that are too narrow add overhead and can conflict — [Agent Skills: Best practices](https://agentskills.io/skill-creation/best-practices). Start narrow and combine only when evals show equal performance — [Platform: Skills for enterprise](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise)
18. **How many skills**
    - Many can be installed "without context penalty" — [Platform: Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
    - Contradicted by [Claude Code: Skills](https://code.claude.com/docs/en/skills) (every listed skill uses context each turn), [Platform: Skills for enterprise](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise) (limit how many load together and measure recall) and [Complete Guide PDF, Jan 2026](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf) (reassess above 20-50 enabled)
19. **README.md:** none inside the skill folder — [Complete Guide PDF, Jan 2026](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf). The spec allows extra files — [Agent Skills specification](https://agentskills.io/specification)
20. **MCP tool names:** `ServerName:tool_name` — [Platform: Skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices). Claude Code plugin tools are shown as `mcp__plugin_<plugin>_<server>__<tool>` — [Claude Code: Plugin evals](https://code.claude.com/docs/en/plugin-evals)
21. **Minimum versions, docs vs changelog:** `/skill-doctor` 2.1.252 vs 2.1.261, terminal sync 2.1.273 vs 2.1.275, MCP skills 2.1.331 vs 2.1.332 — [Claude Code: Skills](https://code.claude.com/docs/en/skills), [Claude Code: MCP](https://code.claude.com/docs/en/mcp); contradicted by [Claude Code changelog](https://code.claude.com/docs/en/changelog)
22. **Same-name precedence:** personal over project — [Claude Code: Skills](https://code.claude.com/docs/en/skills). Workspace over user — [Gemini CLI: Skills](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/skills.md), and [Agent Skills: Client implementation](https://agentskills.io/client-implementation/adding-skills-support) as a general rule. Antigravity also puts workspace over global skills, except that its CLI ranks two `~/.gemini` folders above everything — [Antigravity: Customization discovery](https://antigravity.google/docs/customization-discovery/). Codex keeps both — [OpenAI: Build skills](https://learn.chatgpt.com/docs/build-skills)
23. **Portability:** skills "work identically" across surfaces if dependencies are supported — [Complete Guide PDF, Jan 2026](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf); contradicted by [Claude Code: Skills](https://code.claude.com/docs/en/skills) (six upload keys, Claude Code-only body features) and [Platform: Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) (different runtimes)
24. **Eval counts**
    - Cases: at least 3 scenarios — [Platform: Skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices); 3-5 queries — [Platform: Skills for enterprise](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise); 2-3 prompts to start — [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md)
    - Trigger tests: about 20 queries (8-10 each way), 3 runs each, a 60/40 split, a 0.5 threshold and up to 5 iterations — [Agent Skills: Optimizing descriptions](https://agentskills.io/skill-creation/optimizing-descriptions), [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md). The PDF uses 10-20 queries and an "aspirational" 90% — [Complete Guide PDF, Jan 2026](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf)
25. **File depth:** keep references one level deep — [Platform: Skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), [Agent Skills specification](https://agentskills.io/specification). The context engineering post suggests a tree of files — [New rules of context engineering, 24 Jul 2026](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/)
26. **Numbered steps:** use them when order or completeness matters — [Claude prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices). Codex recommends imperative steps with explicit inputs and outputs — [OpenAI: Build skills](https://learn.chatgpt.com/docs/build-skills). For judgment tasks, scripted steps are often worse than the model's own plan — [Anthropic prompt-audit reference](https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-audit.md)
27. **Length limits in output instructions:** set length explicitly on Opus 5 — [Prompting Opus 5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5). Rigid limits such as "20 words or fewer" make choppy prose on Fable 5.2 — [Prompting Fable 5.2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2). Prompt-audit flags hard word caps and prefers a description of the goal — [Anthropic prompt-audit reference](https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-audit.md)

### Inferences
Reconciled rules, numbered to match the findings:

1. Write `[what it does, verb-led, no "I" or "you"] + "Use when…" + [intents, key terms, file types]`, adding a boundary if there are near-misses. Put the key use case first.
2. Cover general intents clearly and calmly. Widen or add calibrated urgency only after measured misses, and check near-miss negatives each time. Don't add one phrase per miss. Keep urgency out of the body.
3. Use plain imperatives with scope and a short reason. Keep strict wording for fragile steps, write requirements without hedges, and enforce hard invariants outside the prose.
4. Give a one-clause reason when it helps Claude handle unlisted cases. Leave out history and background.
5. Add a table of contents above 100 lines. It is cheap and meets both thresholds.
6. Stay under 500 lines **and** 5,000 tokens, with essentials first. These are targets, not limits. By rough estimate, 5,000 words is more than 5,000 tokens.
7. Keep it to 1,024 characters or fewer, and make the first ~200 work on their own. The 200 figure may be out of date, but I didn't test it.
8. Use kebab-case, match the folder to `name`, name the file exactly `SKILL.md`, avoid both reserved words and don't add `dependencies`. Put requirements in `compatibility` and the body.
9. Package one enclosing folder with the same name as the skill.
10. Treat sync as one-way from claude.ai to Claude Code. Manage API skills separately.
11. Trust the newer, more specific Claude Code docs for `pdf` and `xlsx`. Don't assume the other document skills are present.
12. For API status, follow the release notes. Check the account for plan access.
13. Use case folders for new work. Check which skill-creator copy is installed, and never convert an old suite without asking.
14. Use varied examples for output format, tone and structure. For tool use, put more effort into good script parameters and messages.
15. Keep specific, executable checks with pass criteria. Remove "double-check your work", and test on each target model and effort level.
16. Treat `allowed-tools` as a convenience for one host, never as a safety control. Leave it out of portable skills unless you need it.
17. Give each skill one coherent job. Merge skills that nearly always load together, and split ones whose triggers differ, using evals to decide.
18. Count every enabled skill as a cost. Measure listing size and recall; don't treat 20-50 as a limit.
19. Leave out README.md unless the agent needs it. Put human documentation at repo or plugin level.
20. Name the server and tool in plain words. Put exact identifiers in host-specific text.
21. When a minimum version matters, require the **higher** documented one.
22. Use distinctive names and don't rely on override order.
23. Treat portability as something to test on each host.
24. Start with 2-3 realistic cases and grow to at least 3-5 before sharing. Use about 20 trigger queries when tuning a description.
25. Use as many reference files as needed. Link each one directly from SKILL.md and say **when** to read it.
26. Number steps only when order, completeness or safety depends on it. Otherwise give the goal, constraints and checks.
27. Describe the audience and the detail needed. Use a numeric limit only when the output format has one, and test it.

**Which source to trust**
- **Claude Code behavior:** current docs and the changelog. Report conflicts rather than choosing silently.
- **Upload limits:** the platform docs and the spec over support articles.
- **Wording:** the guide for the target model, then current prompting docs, then older guides.
- **Dated material:** treat the January 2026 PDF and older passages of the platform best-practices page as history where they conflict with newer pages.

### Gaps
- The platform best-practices page, the platform overview and the other undated pages show no revision date, so I can't prove which of two undated pages is newer.
- I didn't test any contested limit, such as the 200-character description.
- I read the public copy of prompt-audit. I didn't compare it with the one bundled in Claude Code. Its model lists stop at Fable 5.1, although Fable 5.2 has its own guide.
- It's unknown when skill-creator moved to case folders, because I found no public changelog for the synced copy.

## Q4. What do the prompting guidance for current Claude models and the context engineering guidance imply for skill writing?

### Takeaway
Current models follow skill text closely, so old boosters, blanket rules and generic "verify" or "think" lines can now do harm. Write only what the author knows that the model doesn't, match detail to how fragile the task is, and never ask for the model's reasoning in the output, because that can trigger a `reasoning_extraction` refusal.

### Cited Findings

#### Guidance for all current models
- Models follow instructions precisely. Ask for action rather than suggestions, use numbered steps when order or completeness matters, and check that a colleague could follow the text. Replace blanket defaults with targeted conditions, and cut over-prompting and anti-laziness lines — [Claude prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- `think hard` and `be thorough` are ordinary prompt text. Effort is the main control. In Claude Code, `ultrathink` still requests deeper reasoning for one turn without changing the effort setting — [Claude Code: Best practices](https://code.claude.com/docs/en/best-practices)
- Find the smallest set of high-signal tokens at the right level: neither brittle if-else logic nor vague. Minimal doesn't mean short. Start small and add from observed failures — [Effective context engineering, 2025](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- Anthropic removed over 80% of Claude Code's system prompt for Opus 5 and Fable 5 with no measurable loss on its coding evals (a vendor claim) — [New rules of context engineering, 24 Jul 2026](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/)
- The same post favors judgment over rules, interface design over examples, progressive disclosure over loading everything upfront, simple tool descriptions over repetition, and rich references (code, tests, rubrics, mockups) over simple specs — [New rules of context engineering, 24 Jul 2026](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/)
- Conflicts between the system prompt, skills and user requests make the model think harder. Skills should be light guides to your own opinions and knowledge, with tight constraints only in highly important areas — [New rules of context engineering, 24 Jul 2026](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/)

#### Model-specific guidance
| Model | What the guide says | Effect on a skill (inference) |
|---|---|---|
| **Opus 5.5** [Prompting Opus 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5) | Thinking is always on and default effort is `medium`. Lower effort reduces thinking more reliably than text. Unattended runs may end with a progress report. Opus 5 prompts should carry over | For long runs, include a checklist, a completion condition, early stops to avoid and stops you want |
| **Opus 5** [Prompting Opus 5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5) | Verifies itself, can expand scope, writes longer output and delegates readily. Positive style examples work better than don'ts | Remove generic verification. State scope and length, and say when to delegate |
| **Sonnet 5.5** [Prompting Sonnet 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5) | May check in early at low and medium effort. Adds unrequested tests and docs at every level. May start its own review rounds at xhigh and max, and skip real checks at `low` | State what to deliver and when to stop. Drop "minimize tool calls" if it searches too little |
| **Haiku 5.5** [Prompting Haiku 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-haiku-5-5) | May skip checks at low and medium effort. May stop early at low effort with a long coding-agent system prompt | Make checks explicit and test at the effort you'll use |
| **Fable 5.2** [Prompting Fable 5.2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2) | Review **skills** for old instructions. "Never" is absolute. "Think less" lines don't stop thinking at `medium` and above. Start at `high` effort and measure | Remove old delegation lines, token budgets shown in the prompt, rigid style limits, piled-up cautions and "stop at the first error". List routine steps that need no approval, but keep confirmations for risky actions |

- For frontend design on Opus 5.5, name the specific patterns to avoid. "Avoid a generic AI look" mostly swaps one default for another. For loosely specified work across apps, tell it to explore broadly first — [Prompting Opus 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5), with the design point also in [Anthropic prompt-audit reference](https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-audit.md)

#### Requests for reasoning can cause refusals
- A prompt, **skill** or tool description that asks the model to write out its thinking can trigger a `reasoning_extraction` refusal. Risky patterns: `<thinking>`, `<reasoning>` or scratchpad sections; `reasoning`, `thinking` or `trace` fields in JSON or tool inputs; private notes or running reasoning logs; and requests for verbatim reasoning. Example turns that show reasoning in tags might also trigger it — [Platform: Refusals and fallback](https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback)
- **Models that might return it:** Fable 5, 5.1 and 5.2; Mythos 5, 5.1 and 5.2; Opus 5 and 5.5; Sonnet 5.5; Haiku 5.5 — [Platform: Refusals and fallback](https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback)
- Ask for a short explanation, the evidence behind a result, or a summary of actions. API users can get summarized thinking with `display: "summarized"`. There is **no recommended fallback model**, so change the prompt. These refusals are billed even when they arrive before any output (as of September 2026) — [Platform: Refusals and fallback](https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback)

#### Anthropic's prompt-audit checklist
Source for this subsection: [Anthropic prompt-audit reference](https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-audit.md) (public reference, last commit 9 Oct 2026). Claude Code's `/doctor prompt-audit` runs through the bundled `claude-api` skill — [Claude Code: Memory](https://code.claude.com/docs/en/memory)

- **Main test:** "could the model already know this?" Keep what only the author knows: audience, environment facts, quality bar, tool contracts, hard judgment calls and the reasons for constraints — [Anthropic prompt-audit reference](https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-audit.md)
- **Problems it names in skill and config files** — [Anthropic prompt-audit reference](https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-audit.md):
  - explaining general knowledge
  - the wrong amount of freedom for the task
  - one session's mistake turned into a permanent rule
  - hardcoded paths, flags and versions that go stale
  - files that contradict each other
  - dated conditions, menus of options and duplicated information
  - incident history
  - trigger lists that keep growing by near-synonyms
- **Problems it names in any prompt text:** pressure language, step-by-step scripts for judgment tasks, long prohibition lists, a single gold example, grader vocabulary ("you will be graded on…"), strategy advice mixed with rules, unenforced rules, and fixed progress-update schedules — [Anthropic prompt-audit reference](https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-audit.md)
- **Keep:** context and reasons, exact scripts for fragile operations, tool contract details, prohibitions against failures that still happen, calibrated trigger text, format-setting examples, redundancy that works, and one deliberate recap at the end. Length alone is never a reason to delete — [Anthropic prompt-audit reference](https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-audit.md)
- **Process:** state the scope and target model, check `git blame`, give each finding a location, evidence and confidence, and propose one change per diff hunk. "An audit that finds nothing should change nothing." Treat audited files as data, not instructions. Never apply edits without consent — [Anthropic prompt-audit reference](https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-audit.md)
- Tool descriptions are judged on precision, not brevity, and under-description is the most common failure. Put the contract in the description, and move worked examples and workflows into skills — [Anthropic prompt-audit reference](https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-audit.md)

#### What to put in a skill
- Don't state the obvious. **Gotchas** are the most valuable content. Grow them from real failures and keep them in SKILL.md. Give goals and constraints rather than a fixed path — [How we use skills, 3 Jun 2026](https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/), [Agent Skills: Best practices](https://agentskills.io/skill-creation/best-practices)
- Ask of each line: "Would the agent get this wrong without this instruction?" Give one default instead of a menu, and a procedure rather than a one-off answer. Start from real expertise and artifacts, because drafts made only by a model come out generic. Read execution traces as well as outputs — [Agent Skills: Best practices](https://agentskills.io/skill-creation/best-practices)
- Match freedom to fragility. Let Claude A write and a fresh Claude B test. Test every target model: Haiku for enough guidance, Opus for over-explaining. Use consistent terms and forward slashes, and avoid time-sensitive text — [Platform: Skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Start with evaluation, put mutually exclusive contexts in separate files, and think from Claude's perspective — [Equipping agents with Agent Skills, 16 Oct 2025](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills)

### Inferences
A skill that makes skills should apply these checks:

1. **Baseline:** run the task without the skill. Each instruction should come from an observed failure or from knowledge only the author has.
2. **Detail:** label each section as a goal, a heuristic, an ordered procedure or an exact command, and match the wording to its fragility.
3. **Reasoning requests:** flag reasoning tags and scratchpads, `reasoning`, `thinking` or `trace` fields, "show your chain of thought", and examples that contain reasoning. Suggest a brief explanation, evidence or a list of actions. Flag for review rather than failing on a match, since a skill may only be **discussing** these patterns.
4. **Outdated wording:** flag clusters of capitals, "if in doubt", "be thorough", "don't be lazy", "think step by step", generic "double-check", forced subagents, "minimize tool calls" and fixed update schedules. Also flag hedges on real requirements. Treat trigger text separately.
5. **Scope of "always" and "never":** give a scope, reason and any exceptions, or move the rule into enforcement.
6. **Finishing:** long tasks need a completion condition, the required evidence, and a list of when to stop or ask.
7. **Upkeep:** record the models and effort levels tested, outside the instructions, and test again after a model change. Test removing lines as well as adding them.
8. **Multiple models:** the guides conflict on verification and length. Use concrete checks for all models, and add wording for one model only after a measured failure.

### Gaps
- I didn't read the Sonnet 5 and Opus 4.8 guides. The prompting best-practices page says both cover literal instruction following.
- The "80% of the system prompt" result is Anthropic's own and concerns its system prompt on its evals. It doesn't show that shortening a skill is safe.
- I found no official numbers for how often skill text causes `reasoning_extraction` refusals.

## Q5. What does the open Agent Skills standard require, how do other agents support or diverge from it, and what is the safest portable subset?

### Takeaway
The standard fixes the file format but not the install location, invocation, permissions or listing budget, and hosts differ on all of those. The safest core is `name` + `description`, plain Markdown, relative paths and non-interactive scripts, delivered to both `.claude/skills/` and `.agents/skills/`.

### Cited Findings

#### The standard
- A skill needs `SKILL.md` with YAML frontmatter followed by Markdown. `name` is 1-64 characters of `a-z0-9-`, with no leading, trailing or double hyphen, and **must match the parent directory**. `description` is 1-1,024 characters — [Agent Skills specification](https://agentskills.io/specification)
- Optional fields are `license`, `compatibility` (1-500 characters; most skills don't need it), `metadata` (string to string, so quote `"1.0"`) and `allowed-tools` (space-separated, experimental) — [Agent Skills specification](https://agentskills.io/specification)
- The body has no format rules. Under 5,000 tokens and 500 lines is recommended. Use paths relative to the skill root and references one level deep. `scripts/`, `references/` and `assets/` are conventions, and other files are allowed. Validate with `skills-ref validate ./my-skill` — [Agent Skills specification](https://agentskills.io/specification)
- The spec **doesn't say where skills live**. `.agents/skills/` is a widely adopted convention — [Agent Skills: Client implementation](https://agentskills.io/client-implementation/adding-skills-support)
- Advice for hosts: check trust for project skills, validate leniently but skip skills with no description or unparseable YAML, protect skill content from compaction, deduplicate, and hide disabled skills. Each catalog entry costs about 50-100 tokens — [Agent Skills: Client implementation](https://agentskills.io/client-implementation/adding-skills-support)
- An unquoted `: ` in a description is the most common YAML error, so quote it or use a block scalar — [Agent Skills: Client implementation](https://agentskills.io/client-implementation/adding-skills-support)
- Spec page commits on 3-4 Aug 2026 clarified metadata and the open directory structure. I saw no new fields and no spec version number — [Spec commit history](https://github.com/agentskills/agentskills/commits/main/docs/specification.mdx), [Agent Skills specification](https://agentskills.io/specification)

#### Comparison of hosts
| Host | Documented locations | Invocation and listing | Main differences | Source |
|---|---|---|---|---|
| **Claude Code** | `.claude/skills/`, `~/.claude/skills/`, enterprise, plugins, sync, MCP | Automatic or `/name`; 1% listing budget | Many extra fields; personal over project | [Claude Code: Skills](https://code.claude.com/docs/en/skills) |
| **Codex / ChatGPT** | `.agents/skills` from cwd to repo root, `$HOME/.agents/skills`, `/etc/codex/skills`, bundled | Automatic; `$skill` or `/skills` (Codex CLI, IDE); `@` (ChatGPT) | `agents/openai.yaml`; same names aren't merged | [OpenAI: Build skills](https://learn.chatgpt.com/docs/build-skills) |
| **Gemini CLI** | `.gemini/skills` or `.agents/skills`, also under `~`; extensions; built-in | `activate_skill` **asks for consent** | Built-in < extension < user < workspace; `.agents` wins within a tier | [Gemini CLI: Skills](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/skills.md) |
| **Antigravity** | `.agents/skills/` up to repo root (`.agent/skills` still works); global `~/.gemini/config/skills/` | Automatic, by name, or `/name` (App, CLI) | `name` optional; scans one level deep; `skills.json` adds or hides skills | [Antigravity: Agent skills](https://antigravity.google/docs/skills/), [Antigravity: Customization discovery](https://antigravity.google/docs/customization-discovery/) |
| **GitHub Copilot** | `.github/skills`, `.claude/skills`, `.agents/skills`; `~/.copilot/skills`, `~/.agents/skills` | Automatic or `/name` in a prompt | `allowed-tools` pre-approves; `gh skill` | [GitHub Copilot: Agent skills](https://docs.github.com/en/copilot/concepts/customizations/agent-skills), [GitHub Copilot CLI: Add skills](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) |
| **VS Code** | Depends on the harness, see below | Automatic or `/name` | An invalid or prefixed `name` makes the skill **silently fail to load** | [VS Code: Agent skills, 25 Nov 2026](https://github.com/microsoft/vscode-docs/blob/main/docs/agent-customization/agent-skills.md), [VS Code: Agent skills reference, 26 Nov 2026](https://github.com/microsoft/vscode-docs/blob/main/docs/agents/reference/agent-skills-reference.md) |
| **Grok Build, Agents Window** (formerly the Cursor docs) | `.agents/skills/`, `.cursor/skills/`, and both under `~`; also reads `.claude` and `.codex` skill folders | Automatic or explicit | `paths`, `icon`, `color`; nested skills apply to their directory | [Grok Build: Agents Window skills](https://docs.grok.com/build/agents-window/skills) |
| **Grok Build, terminal UI** | `.grok/skills/` up to repo root, `~/.grok/skills/`, `~/.agents/skills/`, plugins, configured paths | Automatic or `/name` | `user-invocable: false` also hides the skill from the model | [Grok Build: Terminal UI skills](https://docs.grok.com/build/features/skills-plugins-marketplaces) |

#### Codex / ChatGPT
- The first skill list (name, description and path) is capped at **2% of the context window, or 8,000 characters if the window is unknown**. Descriptions are shortened first, then some skills may be **omitted with a warning**. `skills.max_context_tokens` sets another budget of up to 10,000 tokens — [OpenAI: Build skills](https://learn.chatgpt.com/docs/build-skills)
- `agents/openai.yaml` holds the interface, dependencies and `policy.allow_implicit_invocation` (default true; false means explicit use only). Disable a skill with `[[skills.config]]`. Symlinked skill folders are followed, and `name` and `description` are required — [OpenAI: Build skills](https://learn.chatgpt.com/docs/build-skills)
- Standalone skills work in the ChatGPT desktop app, Codex CLI and the IDE extension. ChatGPT web and mobile get skills through plugins — [OpenAI: Build skills](https://learn.chatgpt.com/docs/build-skills)
- Advice: one job per skill, instructions before scripts, imperative steps with explicit inputs and outputs, and the key use case first — [OpenAI: Build skills](https://learn.chatgpt.com/docs/build-skills)

#### Gemini CLI and Antigravity
- In Gemini CLI, names and descriptions go in the system prompt. After consent, activation adds the body and folder structure and grants access to the directory — [Gemini CLI: Skills](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/skills.md). Guidance is about 100 words of metadata and a body under 5k words — [Gemini CLI: Skill best practices](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/skills-best-practices.md)
- Google moved free individual access and Google AI Pro and Ultra users from Gemini CLI to **Antigravity CLI (`agy`)** on 18 Jun 2026 — [Gemini CLI README](https://github.com/google-gemini/gemini-cli/blob/main/README.md)
- Antigravity CLI also reads `~/.gemini/antigravity-cli/skills/` and `~/.gemini/skills/`, but the App doesn't — [Antigravity: Agent skills](https://antigravity.google/docs/skills/). In the CLI, those two folders take priority over workspace and global skills. Otherwise the order is a personal folder inside the repo, workspace, global, then built-in — [Antigravity: Customization discovery](https://antigravity.google/docs/customization-discovery/)
- For standalone skills, the Antigravity docs require only `description`; `name` defaults to the folder — [Antigravity: Agent skills](https://antigravity.google/docs/skills/). **Plugin** skills need a matching kebab-case `name` of 1-64 characters and a `description` of 1-1,024 characters — [Antigravity: Build plugins](https://antigravity.google/docs/build-plugins/)

#### GitHub Copilot and VS Code
- GitHub requires a lowercase, hyphenated `name` (typically the same as the directory) and a `description`. `license` and `allowed-tools` are optional. It warns against pre-approving `shell` or `bash` unless you trust the skill and its scripts. In Copilot CLI, leaving a tool out doesn't guarantee a prompt — [GitHub Copilot CLI: Add skills](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills)
- VS Code locations by harness. The page lists one project and one personal location for each, not every folder it recognizes — [VS Code: Agent skills, 25 Nov 2026](https://github.com/microsoft/vscode-docs/blob/main/docs/agent-customization/agent-skills.md):
  - Copilot: `.github/skills/`, `~/.copilot/skills/`
  - Claude: `.claude/skills/`, `~/.claude/skills/`
  - Codex: `.agents/skills/`, `~/.agents/skills/`
  - Local (**deprecated**): `.github/skills/`, `~/.copilot/skills/`, and it also reads the `.claude` and `.agents` folders
- `name` must be 64 characters or fewer and match the folder. `description` must be 1,024 or fewer. Extra fields are `argument-hint`, `user-invocable`, `disable-model-invocation` and a feature-flagged `context: fork`. Blocking both kinds of invocation disables the skill — [VS Code: Agent skills reference, 26 Nov 2026](https://github.com/microsoft/vscode-docs/blob/main/docs/agents/reference/agent-skills-reference.md)
- MCP skills are off by default (`chat.agentHost.mcpSkills.enabled`) and work only in the Copilot harness — [VS Code: Agent skills, 25 Nov 2026](https://github.com/microsoft/vscode-docs/blob/main/docs/agent-customization/agent-skills.md). Extensions can add skills through `chatSkills` — [VS Code: Agent skills reference, 26 Nov 2026](https://github.com/microsoft/vscode-docs/blob/main/docs/agents/reference/agent-skills-reference.md)

#### Cursor / Grok Build
- The Cursor changelog has a banner reading **"Cursor is now Grok Build"**, which links to grok.com/product/build — [Cursor changelog](https://cursor.com/changelog). `cursor.com/docs/skills` returns a 308 redirect to the Grok Build Agents Window page — [Cursor docs URL (redirects)](https://cursor.com/docs/skills), [Grok Build: Agents Window skills](https://docs.grok.com/build/agents-window/skills). Older "Cursor" guidance may therefore be out of date
- **Agents Window:** `name` (matching the folder) and `description` are required. `paths` (formerly `globs`), `disable-model-invocation`, `icon`, `color` and `metadata` are optional. Only `~/.cursor/skills` can sync to Cloud Agents, and Automations don't load synced skills. It includes `/create-skill` and `/migrate-to-skills` — [Grok Build: Agents Window skills](https://docs.grok.com/build/agents-window/skills)
- **Terminal UI:** extra keys are ignored. It supports `when-to-use` and its alias `when_to_use`. `allowed-tools` has no effect, and `model`, `effort`, `license` and `compatibility` are accepted but not applied. With `user-invocable: false` the model can't see the skill either, unlike in Claude Code. Only the literal `true` counts as true. `argument-hint` and `disable-model-invocation` (slash command only) are supported — [Grok Build: Terminal UI skills](https://docs.grok.com/build/features/skills-plugins-marketplaces)
- The Agents Window page says `~/.agents/skills/` is the only directory both surfaces read — [Grok Build: Agents Window skills](https://docs.grok.com/build/agents-window/skills); in tension with [Grok Build: Terminal UI skills](https://docs.grok.com/build/features/skills-plugins-marketplaces), which says the terminal UI automatically reads Claude Code skills and plugins

### Inferences
**Safest portable subset**

| Area | Rule |
|---|---|
| Required fields | `name` and `description`, even where a host makes `name` optional |
| Optional fields | `license`, `compatibility` and string-only `metadata`, only if needed |
| `allowed-tools` | Leave out by default. Never use it for safety |
| `name` | Kebab-case, 64 characters or fewer, same as the folder, no double hyphens or namespace prefix, no `claude` or `anthropic`, and distinctive |
| `description` | Quoted or a block scalar, 1,024 characters or fewer, no `<` or `>`, with the main trigger in the first ~200 characters |
| Files | Exactly one `SKILL.md`, exact case, `---` on line 1, in one top-level folder. Place the skill directly under the skills root, since Antigravity scans only one level |
| Body | Under 500 lines and 5,000 tokens, essentials first, no reasoning-output requests |
| Paths | Relative with forward slashes, one level deep, each with a condition for when to read it |
| Scripts | Non-interactive, with declared dependencies, bounded output and a fallback for no network or installs |
| Must work without | `!` commands, `$ARGUMENTS`, `@` files, `${CLAUDE_*}`, forks, hooks and exact tool names |

- **Keep host features out of the core.** Use `agents/openai.yaml` for Codex. For Claude Code, use a separate build, plugin or wrapper. Ignoring an unknown key on one host doesn't make it safe on another: claude.ai and the API reject it.
- **User-only invocation isn't portable.** It is `disable-model-invocation` in Claude Code, VS Code and both Grok Build surfaces, but `policy.allow_implicit_invocation: false` in Codex. The `disable-model-invocation` key also blocks claude.ai and API uploads. For risky skills, also require confirmation in the body and enforce limits outside the skill.
- **Locations:** keep one source and deliver it to `.claude/skills/` and `.agents/skills/`. Claude Code (enterprise, personal and project folders) and Codex document following symlinked skill folders. Copy the files for other hosts unless tested. Hosts that read both locations may show duplicates.
- **Suggested release check:** run `skills-ref validate`, the six-key validator and `claude plugin validate`. Then test an explicit call, an automatic trigger, a near-miss and one script on each supported host. Passing validation doesn't prove that the skill triggers.

### Gaps
- I found no numeric listing budget in the Gemini CLI, Antigravity, VS Code, Copilot or Grok Build pages I read. That doesn't mean there isn't one.
- Codex doesn't list `.claude/skills`, but I didn't test whether it reads that folder.
- I found no announcement explaining the Cursor change, and a web search found none. The evidence is the banner and the redirect, so I can't give a date, the corporate background or details of any transition.
- I didn't verify symlink behavior beyond Claude Code and Codex, or test any host.
- The Antigravity pages I read don't say whether the plugin name and description limits also apply to standalone skills.

## Q6. What was added or changed officially in H2 2026?

### Takeaway
The main changes were background forks (July), the Skills API leaving beta (August), `/skill-doctor`, `claude plugin eval`, claude.ai sync and `/doctor prompt-audit` (September), compaction and preload changes (October), and beta MCP skills with `PreSkillShellCommand` (November). `/skill-doctor` measures cost and use, plugin eval measures results, prompt-audit reviews text, and skill-creator drives the authoring loop.

### Cited Findings

#### Timeline (dates and versions from the changelog unless another source is given)
| Date (2026) | Change | Source |
|---|---|---|
| 1 Jul | Bundled `/dataviz` (2.1.198) | [Claude Code changelog](https://code.claude.com/docs/en/changelog) |
| 22 Jul | Forked skills run in the background by default; `background: false`; more boolean spellings (2.1.218) | [Claude Code changelog](https://code.claude.com/docs/en/changelog) |
| 24 Jul | Context engineering post for Claude 5 models | [New rules of context engineering, 24 Jul 2026](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/) |
| 4 Aug | `prompt-audit` added to the `claude-api` skill; plugins accept `"."` as a `skills` path (2.1.221). Blocked skills: Claude asks the user to run them (2.1.222) | [Claude Code changelog](https://code.claude.com/docs/en/changelog) |
| 7 Aug | Managed Agents load skills from repos | [Platform release notes](https://platform.claude.com/docs/en/release-notes/overview) |
| 14 Aug | `claude plugin validate` checks a bare skills directory (2.1.233) | [Claude Code changelog](https://code.claude.com/docs/en/changelog) |
| **19 Aug** | **Agent Skills and the Skills API leave beta on the Claude API** | [Platform release notes](https://platform.claude.com/docs/en/release-notes/overview) |
| 21 and 25 Aug | Post-compaction argument reminder (2.1.239); `/cd` applies the new directory's skills at once (2.1.246) | [Claude Code changelog](https://code.claude.com/docs/en/changelog) |
| 27 Aug | SDK beta namespaces switch to the new response shapes | [Platform release notes](https://platform.claude.com/docs/en/release-notes/overview) |
| 3 Sep | `ant apply` manages skills and other resources as code, with `claude-lock.json` (ant 1.30.0) | [Platform release notes](https://platform.claude.com/docs/en/release-notes/overview) |
| **4 Sep** | **`/skill-doctor` (2.1.261; the docs say 2.1.252+)** | [Claude Code changelog](https://code.claude.com/docs/en/changelog), [Claude Code: Skills](https://code.claude.com/docs/en/skills) |
| **11 Sep** | **`claude plugin eval`**; `anthropic-skills:` names (2.1.269) | [Claude Code changelog](https://code.claude.com/docs/en/changelog), [Claude Code: Plugin evals](https://code.claude.com/docs/en/plugin-evals) |
| 14 Sep | Auto-mode rules for `!` commands (2.1.271) | [Claude Code changelog](https://code.claude.com/docs/en/changelog) |
| **17 Sep** | **claude.ai skills and plugins sync to the terminal (2.1.275; the docs say 2.1.273+)** | [Claude Code changelog](https://code.claude.com/docs/en/changelog), [Claude Code: Skills](https://code.claude.com/docs/en/skills) |
| 23-24 Sep | Short synced names return (2.1.281); reserved namespaces and managed-rule limits on `allowed-tools` (2.1.282) | [Claude Code changelog](https://code.claude.com/docs/en/changelog) |
| **25 Sep** | **`/doctor prompt-audit`**; plugin eval needs git 2.31+ if git is installed (2.1.283) | [Claude Code changelog](https://code.claude.com/docs/en/changelog) |
| 30 Sep | A project or user `verify` skill runs right before commits, except docs-only and tests-only commits (2.1.286) | [Claude Code changelog](https://code.claude.com/docs/en/changelog) |
| 1-8 Oct | Mid-message `/skill` (2.1.287); control characters refused in `!` commands (2.1.290); 256-character name limit (2.1.292); 32-skill preload limit (2.1.295) | [Claude Code changelog](https://code.claude.com/docs/en/changelog) |
| 14 Oct | Plugin eval `--disallow-tools`; API-error runs score 0; more name characters refused; UserPromptSubmit hooks run before skills expand (2.1.299) | [Claude Code changelog](https://code.claude.com/docs/en/changelog) |
| **19 Oct** | **The skill list is sent again after compaction**; skill hook limits (2.1.304) | [Claude Code changelog](https://code.claude.com/docs/en/changelog) |
| 22 Oct | Prefixes for added-directory skills (2.1.309; version from the docs, date from that release) | [Claude Code: Skills](https://code.claude.com/docs/en/skills), [Claude Code changelog](https://code.claude.com/docs/en/changelog) |
| 6-13 Nov | Nested-skill limits (2.1.319, 2.1.321, 2.1.325); `/security-review` asks before Claude runs it, and, outside auto mode and bypass, inline git commands stop in bare-repo-worktree-like folders until allowed (2.1.323; 2.1.325 fixed errors in some of those layouts); scheduled tasks ask about skills with `allowed-tools` or hooks (2.1.325) | [Claude Code changelog](https://code.claude.com/docs/en/changelog) |
| 17-20 Nov | Plugin eval keeps its deny rules over a plugin's permission hook (2.1.327); skill `model` change (2.1.330) | [Claude Code changelog](https://code.claude.com/docs/en/changelog) |
| **25 Nov** | **MCP skills (beta) and `PreSkillShellCommand` (2.1.332)** | [Claude Code changelog](https://code.claude.com/docs/en/changelog) |
| 30 Nov | `claude plugin validate` adds a `Runs` list; fix for CRLF frontmatter (2.1.333) | [Claude Code changelog](https://code.claude.com/docs/en/changelog) |

- **API migration:** the `skills-2025-10-02` header is no longer needed, and old requests still work. Dropping it changes the responses: `display_title` becomes `display_name`, `latest_version` becomes `latest_version_id`, and version IDs use `skver_…`. **Deleting a skill now also deletes all its versions** — [Platform: Skills API guide](https://platform.claude.com/docs/en/build-with-claude/skills-guide), [Platform release notes](https://platform.claude.com/docs/en/release-notes/overview)
- **Undated:** optional skill content scanning for Claude Enterprise covers skills uploaded or edited in claude.ai and Cowork, but not the Skills API — [Platform: Skills for enterprise](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise). "Record a skill" in Cowork on Mac allows about 10 minutes per recording on Pro, Max, Ultra and Team (page dated 30 Oct 2026) — [Help Center: Create custom skills, 30 Oct 2026](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)
- **Team features:** Team and Enterprise users can share view-only skills and submit them to an organization library, and an organization may require review before publishing — [Help Center: Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

#### Which tool answers which question
| Question | Tool | Source |
|---|---|---|
| Does the file parse? | `claude plugin validate`, `quick_validate.py`, `skills-ref validate` | [Claude Code: Skills](https://code.claude.com/docs/en/skills), [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md), [Agent Skills specification](https://agentskills.io/specification) |
| What does it cost, and is it used? | `/skill-doctor`, `/context`, `/doctor`, `claude plugin details` | [Claude Code: Skills](https://code.claude.com/docs/en/skills), [Claude Code: Measure plugins](https://code.claude.com/docs/en/plugins/measure) |
| Is the text outdated, stale or contradictory? | `/doctor prompt-audit` | [Claude Code: Memory](https://code.claude.com/docs/en/memory), [Anthropic prompt-audit reference](https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-audit.md) |
| Does it improve results? | `claude plugin eval`, skill-creator comparisons | [Claude Code: Plugin evals](https://code.claude.com/docs/en/plugin-evals), [Improving skill-creator, 3 Mar 2026](https://claude.com/blog/improving-skill-creator-test-measure-and-refine-agent-skills) |
| Does it trigger correctly? | skill-creator description tuning, with near-misses | [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md), [Agent Skills: Optimizing descriptions](https://agentskills.io/skill-creation/optimizing-descriptions) |

- **`/skill-doctor`** shows context cost and use, and flags listed skills that were never invoked. It leaves out bundled and enterprise skills and opens the Stats tab in `/plugin` (or prints text with `-p`). It needs feature-flag fetching and isn't available over Remote Control. It is **not a quality evaluation** — [Claude Code: Skills](https://code.claude.com/docs/en/skills)
- **`/doctor prompt-audit`** looks for instructions written for older models, missing files or commands, and contradictions. It accepts a path such as `.claude/skills/deploy`, proposes edits and changes nothing until asked — [Claude Code: Memory](https://code.claude.com/docs/en/memory)

#### `claude plugin eval` essentials
- It needs 2.1.269+, git 2.31+ if git is installed, and a plugin manifest or skills-directory plugin. **Runs are real, billed model calls** — [Claude Code: Plugin evals](https://code.claude.com/docs/en/plugin-evals)
- Create cases with `claude plugin eval init` (interactive) or `init --bare <name>`, and run them with `claude plugin eval .` — [Claude Code: Plugin evals](https://code.claude.com/docs/en/plugin-evals)
- By default each case runs 3 times per arm (1-50), with and without the plugin, and reports `WITH`, `W/OUT` and `Δ`. It uses one arm when no plugin is found or `context.history_file` has a path target. `--ablation none` forces one arm. **`Δ` never changes the exit code** — [Claude Code: Plugin evals](https://code.claude.com/docs/en/plugin-evals)
- `prompt.md` sets `max_turns` (default 10, max 200) and `timeout_seconds` (default 300, max 3600), and unknown keys are errors. `case.yaml` needs `schema_version: "1.1"` and `name` — [Claude Code: Plugin evals](https://code.claude.com/docs/en/plugin-evals)
- `regex`, `tool_used`, `tool_order` and `file_exists` graders make no model call. `llm` (2 of 3 judge votes) and `baseline` do. There are no custom-code graders — [Claude Code: Plugin evals](https://code.claude.com/docs/en/plugin-evals)
- **Trigger-grader trap:** in two-arm runs, `tool_used: Skill` is reported but **not scored**, unless every grader would be excluded or you set `arm: both`. For "must not trigger", use `min: 0, max: 0` **and** `arm: both` — [Claude Code: Plugin evals](https://code.claude.com/docs/en/plugin-evals). Before 2.1.319, eval warnings suggested `max: 0` for this, which could never pass — [Claude Code changelog](https://code.claude.com/docs/en/changelog)
- The workspace is isolated and starts empty. Bash, Write, Edit and web tools need `--allow-tools`, and any Bash grant needs the OS sandbox. MCP servers are mocked by default. **`--scaffold` runs setup scripts as you, outside the sandbox** — [Claude Code: Plugin evals](https://code.claude.com/docs/en/plugin-evals)
- `--max-cost-usd` uses a list-price estimate and can be exceeded. Reports may be published to claude.ai if the account allows it, unless you add `--no-publish` — [Claude Code: Plugin evals](https://code.claude.com/docs/en/plugin-evals)
- Other options are `--threshold` (default 1.0), `-j` 1-8, `--model`, `--judge-model`, `--json` and `--trust-plugin`. Exit codes: 0 pass, 1 failure, 2 partial, 130 interrupted, 143 terminated — [Claude Code: Plugin evals](https://code.claude.com/docs/en/plugin-evals)

#### skill-creator
- The 3 Mar 2026 update, before H2, added evals, benchmarks, parallel isolated runs, blind A/B comparison and description tuning. Anthropic says tuning improved triggering on 5 of 6 of its public skills. It is available in claude.ai and Cowork, as a Claude Code plugin and in the public repo — [Improving skill-creator, 3 Mar 2026](https://claude.com/blog/improving-skill-creator-test-measure-and-refine-agent-skills)
- **Workflow in the installed copy** — [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md):
  1. Capture the intent, interview the user, do research and write a draft.
  2. Write 2-3 realistic prompts. In the same turn, start runs with the skill and baseline runs (or the old version, when improving a skill).
  3. Write assertions while those run. Then grade, aggregate, analyze and have a person review the results in the viewer.
  4. Revise by generalizing, staying lean, explaining why and bundling repeated scripts. Repeat as needed.
  5. Tune the description, then package the skill.
- On claude.ai it has no subagents, baselines, benchmarks, blind comparison or description tuning — [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md)
- `run_eval.py` and `run_loop.py` use a 30-second timeout per query, a 0.5 threshold and a 0.4 holdout, and hide test scores from the step that rewrites the description. The skill text specifies 3 runs per query and up to 5 iterations — [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md)
- **Copies differ.** The public folder's latest commits were on 20 Apr, 6 Mar and 25 Feb 2026 — [skill-creator commit history](https://github.com/anthropics/skills/commits/main/skills/skill-creator). The public and plugin copies use evals.json, while the installed synced copy uses case folders — [skill-creator, public repo](https://github.com/anthropics/skills/tree/main/skills/skill-creator), [skill-creator, official plugin](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/skill-creator), [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md)
- The installed copy suggests `claude plugin eval . --allow-tools Write,Edit,Bash`, adding `--scaffold` when cases have input files — [skill-creator, installed synced copy](file://~/.claude/skills/synced/1b971dcb-dd9a-42a1-a60f-df154988eb38_9045064b-aaef-452a-a04a-bb6da8232505/skill-creator/SKILL.md)

### Inferences
- A skill-making skill should first find out which hosts, models and effort levels to support, whether the skill has side effects, and which eval format exists. It should then combine validation, a wording check, a baseline comparison, trigger tests and tests on each host. No single tool above covers all of these.
- Don't delete a skill only because `/skill-doctor` says it's unused. It may be new or rare but important, or have lost its description to the listing budget.
- CI that only checks plugin eval's exit code can pass even when the skill adds nothing, because `Δ` doesn't affect the code. Use the JSON report if you need a minimum improvement.
- Show the user the expected cost, permissions and publishing behavior before running evals. Use `--no-publish` for private content, and read scaffold scripts before allowing `--scaffold`.
- A bare skill folder may need a plugin manifest to use plugin eval. Adding one can make it load as a skills-directory plugin, so test the final layout.

### Gaps
- I didn't test whether the installed skill-creator's plugin eval command works on a bare skill folder. The plugin eval docs require a manifest or a skills-directory plugin.
- I didn't check whether the JSON report includes `Δ`, so confirm that before using it in CI.
- I found no launch dates for Enterprise content scanning or "Record a skill".
- The timeline covers skill-related entries found by filtering the changelog, so it may have missed changes described in other terms. I ran none of these commands.
- Detailed eval methodology and security research are covered by other researchers.
