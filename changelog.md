# pstack releases & upstream changelog

Latest version: v0.15.51
Source: https://github.com/cursor/plugins/tree/main/pstack
Last synced: 2026-12-17T09:07:58+00:00

## v0.15.51 (2026-12-04) — New /no-prose skill to cut bloated agent docs + stronger skill tests [New skill, Playbooks]

Helps you trim long instruction files (like AGENTS.md or rules) by turning enforceable rules into real code, types, lints, or tests — and deleting leftover text that doesn't actually improve agent behavior.

- New /no-prose skill: scans your agent instructions, moves rules into automated checks where possible, and cuts dead text.
- Upgraded Eval playbook: compares before/after skill changes fairly with control tasks and real automated checks before asking an AI judge.
- Added /no-prose to /poteto-help and added the missing /reframe prompt recipe.

Commits: [aa9d1df](https://github.com/cursor/plugins/commit/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb)

## v0.15.50 (2026-11-30) — Cleaner, shorter /statechart instructions [Verification, Polish]

Trimmed extra wording from /statechart so agents run visual state checks faster and use fewer tokens.

- Shortened /statechart instructions while keeping the exact same capabilities.

Commits: [eb55343](https://github.com/cursor/plugins/commit/eb55343ae3a4756eb49fee9367d1e870992414b4)

## v0.15.49 (2026-11-29) — Mathematical proofs (Lean 4) added to /statechart [Verification]

/statechart can now compile formal Lean 4 proofs in addition to drawing state diagrams — useful when you want hard mathematical proof that a tricky flow cannot break.

- Added Lean 4 proof compilation directly inside /statechart.
- Lets high-stakes workflows verify critical rules with real proofs instead of only sample tests.

Commits: [4d5593e](https://github.com/cursor/plugins/commit/4d5593ed7f5d978ab643800443aad3d8c131d289)

## v0.15.48 (2026-11-24) — /reframe handles vague ideas better [Update]

When your rough description could mean two or three different engineering problems, /reframe now lists the options and explains how to tell them apart before teaching you the right vocabulary.

- Lists 2–3 possible problem shapes when a prompt is ambiguous, with the exact name and clue for each.
- Picks the most likely one, explains why, and rewrites your brief with expert terms.

Commits: [9e278fe](https://github.com/cursor/plugins/commit/9e278fe4d4ecd8bfe98b1b79bf4be662efb338cc)

## v0.15.47 (2026-11-23) — New /reframe skill — learn the expert words for what you're building [New skill]

Describe your idea in plain everyday language and /reframe tells you the real technical terms, similar solved problems from other fields, and blind spots — then rewrites your prompt so agents build much better solutions.

- Gives you 8–12 high-leverage technical terms based on your actual code and description.
- Points out 2–3 neighboring domains that already solved the same pattern and rewrites your prompt using them.

Commits: [2dd5c0c](https://github.com/cursor/plugins/commit/2dd5c0ccc5b207dc23a69759871a35954082cbf7)

## v0.15.46 (2026-11-19) — Windows fix for /statechart [Verification, Fix]

Fixed /statechart so it works cleanly on native Windows without needing Unix shells or breaking on Windows line endings.

- Removed Unix /bin/sh dependency so process cleanup works natively on Windows.
- Fixed Windows line-ending parsing so broken rules are never silently skipped.

Commits: [0b46ec3](https://github.com/cursor/plugins/commit/0b46ec399d55f2829e88822998f53b84944837d3)

## v0.15.45 (2026-11-19) — Higher reasoning effort for Gemini in review panels [Models]

Multi-model reviews (/arena, /interrogate, /poteto-mode) now run the Gemini reviewer at higher reasoning effort (gemini-4-neon-xhigh) by default.

- Upgraded the default Gemini panel model from high to xhigh effort.
- Re-running /setup-pstack automatically updates older saved Gemini defaults.

Commits: [dd24b67](https://github.com/cursor/plugins/commit/dd24b6707267cd89c6621c4efc6fa91a1d0666ec)

## v0.15.44 (2026-11-19) — Switched Gemini review seat to Gemini 4 Neon [Models]

Multi-model panels now use Gemini 4 Neon as the default Gemini model.

- Updated /arena, /poteto-mode, and /setup-pstack to default the Gemini seat to Gemini 4 Neon.

Commits: [e58dd04](https://github.com/cursor/plugins/commit/e58dd043600587dbaf58ba315e7f2b38373eeb43)

## v0.15.43 (2026-11-16) — Faster skills, unified worker rules, and Opus-first model defaults [Models, Playbooks, Polish]

A big cleanup that saves tokens and improves consistency: 14 principle skills were shortened, subagent worker rules were unified, and default model routing moved to Opus-first (capped at xhigh effort).

- Shortened 14 principle skills plus /unslop and /technical-writing without losing any checks.
- Unified background subagent instructions into one worker.md guide.
- Switched default routing to Opus-first capped at xhigh so costs and latency stay predictable.

Commits: [2f87c85](https://github.com/cursor/plugins/commit/2f87c854fe3e2fcda44ca86b46ede35aad3c46b7)

## v0.15.42 (2026-11-15) — Simpler /how & /why, updated model defaults, and prototype-first /sharpen [Models, Playbooks, Verification]

Streamlined /how and /why into simpler single-file skills, refreshed model defaults, and taught /sharpen to make agents test choices with quick prototypes instead of asking you unnecessary questions.

- Simplified /how and /why into single-file skills for faster answers.
- /sharpen now nudges agents to prototype uncertain choices and recommend the best option.
- Added clearer line-and-column error messages in /statechart when a model file has a syntax error.

Commits: [bf0c7cd](https://github.com/cursor/plugins/commit/bf0c7cd80abdbf7fe47b634978a7d1b4071f71a7)

## v0.15.36 (2026-10-27) — Simpler multi-PR Orchestrate (no external scripts needed) [Playbooks]

Removed the custom orchestration shell scripts — the Orchestrate playbook now coordinates multi-PR projects directly using the agent's built-in tools.

- Deleted custom orchestration scripts in favor of native subagents and project tracking.
- Much easier to set up and less fragile on long multi-day projects.

Commits: [c742dd6](https://github.com/cursor/plugins/commit/c742dd61706fbacc1b95f1a20b7b988cf096ce6c)

## v0.15.35 (2026-10-27) — Agents now restate your goal upfront and carry it to the PR [Playbooks]

/poteto-mode now echoes your goal in its first message, subagent briefs, PR descriptions, and final report so long runs never lose sight of what you actually asked for.

- Goal restatement across opening messages, delegated tasks, PRs, and final summaries.
- Smoother mid-run steering and resuming of background tasks.

Commits: [ab1f702](https://github.com/cursor/plugins/commit/ab1f702ce8e8b6557edb56b09f52cde8bfb83f17), [519d36a](https://github.com/cursor/plugins/commit/519d36aa98955bf680db01bcde5fdfba686dc901)

## v0.15.34 (2026-10-27) — Clearer bug traces in /statechart [Verification, Fix]

Kept full action names in /statechart failure traces so you can immediately see which exact step broke a rule.

- Preserved full qualified action names in counterexample traces.

Commits: [164ced1](https://github.com/cursor/plugins/commit/164ced10fa576ddf91e1f03b4fa9d1183c8272fe), [740d2c0](https://github.com/cursor/plugins/commit/740d2c0786246cafac41906198f656b135194d3b)

## v0.15.33 (2026-10-27) — Faster /statechart + 8 reliability fixes across swarm, PR watching, and /reflect [Verification, Fix]

Ported the /statechart compiler and fixed several real-world rough edges when running parallel swarms, watching PRs, cleaning worktrees, or saving lessons with /reflect.

- Ported the /statechart compiler for faster diagram generation.
- Fixed /reflect so saved edits always go to your repo instead of the read-only plugin cache.
- Fixed PR watching for forks/timeouts, /swarm step numbering, and Linux disk-audit dates.

Commits: [7c7bde7](https://github.com/cursor/plugins/commit/7c7bde7033df2a83a23294571ef12c51cf560217), [34b1b7c](https://github.com/cursor/plugins/commit/34b1b7c96f09f81a21a6c78f65b7833f7dcb5b24), [e73df47](https://github.com/cursor/plugins/commit/e73df471cd4bd918367e99f3dd9c51bd53ddf5f0), [a0b0ad9](https://github.com/cursor/plugins/commit/a0b0ad99fc11efee2b18b50c33dc94abad4fd51e), [f83fbe6](https://github.com/cursor/plugins/commit/f83fbe695ee14badf3ac128d3718f9fb71a3a3f9), [3c596e7](https://github.com/cursor/plugins/commit/3c596e701b5ca3d213e072464eec36baf0dee3e7), [86c2448](https://github.com/cursor/plugins/commit/86c2448db179ad2f9193aecea549e664c5905895), [fe096ef](https://github.com/cursor/plugins/commit/fe096ef31c94c30997207ffb6e30c51f15a34f16), [96dec8e](https://github.com/cursor/plugins/commit/96dec8ee58deb7b388fa080fbceaba4460a7c9dd), [7054003](https://github.com/cursor/plugins/commit/7054003c3723e82d099fb7620e3bc8d7d63eebc6)

## v0.15.32 (2026-10-23) — New /ketchup-video skill for quick video recaps [New skill, Verification]

Turn the screenshots and artifacts from a long agent run into a short subtitled recap video so you can review visual work in seconds.

- Added /ketchup-video to stitch agent screenshots into a short subtitled video update.
- Project verification skills now inspect formal model checks through /statechart.

Commits: [b1a1298](https://github.com/cursor/plugins/commit/b1a129891c49f6b84d0613477f5d021a0782b5e0), [3c0fdb4](https://github.com/cursor/plugins/commit/3c0fdb4e76293ebcdaed16f0d096c788bd3b49b2), [00d5dec](https://github.com/cursor/plugins/commit/00d5decc6f05669044fd092dec73da9ef6f7eec0)

## v0.15.31 (2026-10-23) — Upgraded diagram renderer & 6 fixes for /statechart [Verification, Fix]

Switched /statechart to an improved diagram renderer and fixed six stability bugs.

- Added an upgraded diagram renderer for cleaner statecharts.
- Fixed six edge-case bugs and cleaned up internal helper code.

Commits: [642289e](https://github.com/cursor/plugins/commit/642289e6b1eb01c25b02ea041dccaf7b5864e131), [076f4b2](https://github.com/cursor/plugins/commit/076f4b2f57844ff9eb4ada914d4763884d40146e), [4ec7ffa](https://github.com/cursor/plugins/commit/4ec7ffa173eaa70d3d9467a627baf0954645a353), [7698375](https://github.com/cursor/plugins/commit/7698375f92a729f8bb89d113c633dce9ff9dc6db)

## v0.15.30 (2026-10-22) — New /statechart skill — visualize complex flows and spot edge-case bugs [New skill, Verification]

Draws a clear visual state diagram of your app's logic from a formal model and automatically highlights the shortest sequence of events that breaks your rules.

- Added /statechart to check complex state logic and render Mermaid diagrams of valid states and failing paths.

Commits: [eb4db2b](https://github.com/cursor/plugins/commit/eb4db2b55b2b7dec3d9282754cddf0a56bf4ff10)

## v0.15.29 (2026-10-20) — /sharpen now strictly returns your improved prompt [Fix]

Fixed /sharpen so it only hands back a clearer, stronger prompt for you to review — without jumping ahead and starting the coding task on its own.

- Ensured /sharpen returns only the rewritten prompt and leaves open choices for you.

Commits: [88d4751](https://github.com/cursor/plugins/commit/88d47514b82e7c44f00f2b2a72ff6dd12158038c)

## v0.15.28 (2026-10-19) — New /maintain-formal-verification-skill + simpler defaults [New skill, Verification]

Completed the formal verification toolkit: keeps your formal checks up to date as your code changes, uses TLA+ as the default checker, and offers setup right inside /setup-pstack.

- Added /maintain-formal-verification-skill to keep formal models synced with code edits.
- Added a safe fallback when no formal verification tool is installed locally.

Commits: [d457567](https://github.com/cursor/plugins/commit/d457567332aa6989e753ea289f30ea2bfbc80bc0), [7b353f7](https://github.com/cursor/plugins/commit/7b353f78f6ec193bdbe48ed8059444eb09b6878e), [6b78e9f](https://github.com/cursor/plugins/commit/6b78e9f4e46c75d1697d837e51f07c2692e60b24), [f9be7aa](https://github.com/cursor/plugins/commit/f9be7aa00c2b2bf4b13562143a6918445e06b99d)

## v0.15.27 (2026-10-18) — Fixed /sharpen output behavior [Fix]

Removed an overly strict rule that prevented /sharpen from outputting the rewritten prompt cleanly.

- Fixed /sharpen so it always shows the full improved prompt.

Commits: [0148b78](https://github.com/cursor/plugins/commit/0148b78c56c72a1b8412055913c79f767095b217), [75fabac](https://github.com/cursor/plugins/commit/75fabace38ce507ee044546eaca64167c8c1e21b)

## v0.15.26 (2026-10-18) — Official Claude Code support + /create-formal-verification-skill [New skill, Verification]

You can now install pstack directly in Claude Code! Also added a skill that builds formal checks for tricky race conditions normal tests miss, and improved /ketchup so it never hides waiting decisions.

- Added official Claude Code installation support via Cursor's plugin marketplace.
- Added /create-formal-verification-skill to catch subtle concurrency and ordering bugs.
- Guaranteed /ketchup lists every pending decision without cutting items short.

Commits: [0b8e952](https://github.com/cursor/plugins/commit/0b8e952052d482ee6de06deebf14d590d77b1b34), [4382e68](https://github.com/cursor/plugins/commit/4382e687a50b8d2c5ce4d141d001186589cff8d5), [bc14437](https://github.com/cursor/plugins/commit/bc1443790cc980d0ea857663260a831299884508), [16541c6](https://github.com/cursor/plugins/commit/16541c6bc1ed6c8d808b2f78a33364003e82b967), [019a6a2](https://github.com/cursor/plugins/commit/019a6a20592c10bf92869e5740368f578a9997fd), [1b80080](https://github.com/cursor/plugins/commit/1b800800583ee8ff7f2676caf7a5cb7f0804be85), [a968159](https://github.com/cursor/plugins/commit/a968159326d1fc6b7d483491ec5c457986a20af2), [0317eb8](https://github.com/cursor/plugins/commit/0317eb8b858c991c57721358daaee19dbe8c814d), [182f2ce](https://github.com/cursor/plugins/commit/182f2ce414e83224915c190d2f63239c1608d0a5), [99743e9](https://github.com/cursor/plugins/commit/99743e9c151c8537cbbf1f98bb38f34ef3368453), [e5136d8](https://github.com/cursor/plugins/commit/e5136d82418d2db3165ea1050d17577cd618cc05)

## v0.15.25 (2026-10-14) — Screenshots, videos, and diagrams inside /ketchup [Update]

Instead of walls of text, /ketchup now shows you what changed using real screenshots, short clips, and diagrams.

- Upgraded /ketchup summaries to lead with visual proof of changes.

Commits: [6ce45c5](https://github.com/cursor/plugins/commit/6ce45c59b9301a638c1fe1a7b8dc2a82b650898f), [afd51cf](https://github.com/cursor/plugins/commit/afd51cf66a3100a95f878d6c4b93a01f6508e3b0)

## v0.15.24 (2026-10-14) — New /sharpen skill + smarter model effort per task [New skill, Playbooks, Models]

Added /sharpen to turn a rough idea into a crisp, verifiable prompt before running an agent, wired /ketchup into autopilot loops, and matched subagent effort to each job's difficulty.

- Added /sharpen to upgrade your task prompt with clear finish checks before spending agent tokens.
- Autopilot runs now catch you up automatically using /ketchup.
- Matched subagent thinking effort to task difficulty and removed the hard Graphite requirement from Orchestrate.

Commits: [1e5c90a](https://github.com/cursor/plugins/commit/1e5c90a4b6f249917bd21fe361b3a2a7deb741b8), [79afd75](https://github.com/cursor/plugins/commit/79afd75d5bd51383fbb526b72f36db03180b8301), [8043881](https://github.com/cursor/plugins/commit/8043881e5cbb962f8948d1a1f8f8e28089d67c9a), [ce649c0](https://github.com/cursor/plugins/commit/ce649c03ac3b75b6ae80cbd15b7e2c536caedb5a), [c86f349](https://github.com/cursor/plugins/commit/c86f349b102feb91f1966f8a6a60882a4e601b50), [7d8d909](https://github.com/cursor/plugins/commit/7d8d9091e59a1fe9600bb317a1b7f69a31daa349), [b93e811](https://github.com/cursor/plugins/commit/b93e8117880f695bc49ef7b1ef72c09bfcc7c1de)

## v0.15.23 (2026-10-13) — Clearer goal check in /in-your-own-words [Polish]

Focused /in-your-own-words strictly on restating your goals and the core problem so misunderstandings get caught immediately.

- Refined /in-your-own-words around your goals and the problem you're trying to solve.

Commits: [dbf4981](https://github.com/cursor/plugins/commit/dbf49813a39c1a5389c5e28cb8e4c1c2379e2454)

## v0.15.22 (2026-10-13) — New /in-your-own-words skill + always-on debug signals [New skill, Update]

Ask the agent to explain your goal back to you before writing code, and after hard debugging sessions pstack now suggests a cheap automated check so the same bug stays caught.

- Added /in-your-own-words to confirm the agent understood your goal before touching code.
- After deep bug hunts, pstack proposes a lightweight check to catch future regressions.
- Shortened /ketchup replies and grounded them in visuals.

Commits: [3177dab](https://github.com/cursor/plugins/commit/3177dab5d4057724e6a02a198596664707795444), [36cecbf](https://github.com/cursor/plugins/commit/36cecbf2b5089b275254d59cb4612d6f96f00fbd), [d00ba6e](https://github.com/cursor/plugins/commit/d00ba6ee9b26ff3bb084b8a5051ff6436860cbdf)

## v0.15.21 (2026-10-12) — Fixed agents finding bundled helper skills [Fix]

Made sure agents reliably locate pstack's internal helper skills without guessing file paths.

- Added clear paths so agents always find bundled sub-skills on the first try.

Commits: [997ffc7](https://github.com/cursor/plugins/commit/997ffc7fe26bdaa6478a14e7f5b8d5f9ed747102), [364a77e](https://github.com/cursor/plugins/commit/364a77eb358f16292410a7295fd8d103fb7dd40e)

## v0.15.20 (2026-10-12) — Better app-readiness checks in generated verification skills [Verification, Fix]

Clarified that an app is only 'ready' to test when a real user can actually use it — not just when the server port opens.

- Updated /create-verification-skill so readiness checks verify real usability, not just process startup.

Commits: [1b6d44f](https://github.com/cursor/plugins/commit/1b6d44ff26d4e242f4e8f68c391e6d2f7ca16def), [c49b37a](https://github.com/cursor/plugins/commit/c49b37a2c0e7bede60a71ad7322e3f12c337a3da)

## v0.15.19 (2026-10-12) — Standard plugin manifest + smoother /poteto-mode and PR review fixes [Playbooks, Fix]

Added the standard Agent Plugins v1 manifest, made /poteto-mode run directly in your main chat while delegating heavy work, and fixed 6 bugs across PR reviews, worktrees, and Comment Sicko.

- Added root plugin.json (Agent Plugins v1 standard) for broader tool compatibility.
- Your /poteto-mode chat now stays in charge and delegates cleanly instead of losing context.
- Fixed PR review pagination past 100 comments, default-branch worktree checks, and shorter prompts across 7 skills.

Commits: [e5a02f8](https://github.com/cursor/plugins/commit/e5a02f8fb0409c2db7eb06eae9078b235a2b5009), [2bd5dd4](https://github.com/cursor/plugins/commit/2bd5dd4f22ef958435082c417c027079f8f4ddb7), [cf9a111](https://github.com/cursor/plugins/commit/cf9a111eaf1eda5724abb607ef4c446ced843d65), [bc697d0](https://github.com/cursor/plugins/commit/bc697d0a5a163cec979e362b601e36f5616083fd), [ff8f83d](https://github.com/cursor/plugins/commit/ff8f83da30af53de945acd0e1dc10a7b21a3187f), [87c8103](https://github.com/cursor/plugins/commit/87c810326a9a1dc727651b7d9bbfc5a116d68582), [de2dba6](https://github.com/cursor/plugins/commit/de2dba6ffa001bc3c97acf1f58bc7ab29d5fdc7a), [08bd59b](https://github.com/cursor/plugins/commit/08bd59b37834550f5e8fa0bb5e8852204a7534cf)

## v0.15.18 (2026-10-12) — Before-and-after visuals in /ketchup [Update]

Every decision waiting on you in /ketchup now shows a side-by-side before and after so you can approve or reject in seconds.

- Added side-by-side before/after screenshots or comparisons to /ketchup action items.

Commits: [ea32d95](https://github.com/cursor/plugins/commit/ea32d9562a1c9f077d7cdd3be53d07383eb18866)

## v0.15.17 (2026-10-10) — New /ketchup skill — catch up on any long chat in seconds [New skill]

Coming back to a busy thread or overnight run? Type /ketchup to see what happened and every decision still waiting on you.

- Added /ketchup for quick human catch-ups and a clear list of pending decisions.

Commits: [978ca6e](https://github.com/cursor/plugins/commit/978ca6e9c0e012047cd5058b8e829240336e704e)

## v0.15.16 (2026-10-10) — Lighter skill prompts to save tokens [Polish]

Trimmed repetitive phrasing across skill prompts so every pstack run uses less context window and costs fewer tokens.

- Distilled skill instructions to reduce prompt overhead without changing behavior.

Commits: [00b14f1](https://github.com/cursor/plugins/commit/00b14f1df36b32a8dd1529324a3a459f6563b127)

## v0.15.15 (2026-10-06) — Model default update: Opus xhigh and Grok [Models]

Replaced Sol in default model routing with Opus (xhigh) and Grok.

- Dropped Sol from default routes and switched defaults to Opus xhigh and Grok.

Commits: [df58112](https://github.com/cursor/plugins/commit/df581122cde17e6e27686b5a448bde23e4ad4318)

## v0.15.14 (2026-10-06) — /poteto-help reminds you to run /setup-pstack [Update]

If you haven't configured your models yet, /poteto-help now gently offers to walk you through /setup-pstack.

- /poteto-help detects missing model config and suggests running /setup-pstack.

Commits: [1e56b29](https://github.com/cursor/plugins/commit/1e56b2913469f05101e4ffd4d437c2e6fd2c1b8d)

## v0.15.13 (2026-10-05) — Updated guide with /correct, benchmarks, and prompting tips [Polish]

Refreshed the official 10-chapter guide to cover /correct, benchmark vetting, and practical prompting patterns.

- Added documentation for /correct, performance checklists, and better prompting habits.

Commits: [2cbf585](https://github.com/cursor/plugins/commit/2cbf58508f40de470d7490b55c51d71241928fa2)

## v0.15.12 (2026-10-05) — Built-in prompting tips inside /poteto-help [Update]

/poteto-help can now share concrete prompting advice and examples directly in chat.

- Added prompting reference guides to /poteto-help.

Commits: [807c031](https://github.com/cursor/plugins/commit/807c031086fcf71c88c863b4a4e6938b6785c58f)

## v0.15.11 (2026-10-05) — /poteto-help only runs when you explicitly type it [Fix]

Stopped agents from accidentally triggering /poteto-help on their own during normal coding tasks.

- Restricted /poteto-help to explicit user invocation.

Commits: [00b52d9](https://github.com/cursor/plugins/commit/00b52d954a99ff67802cad428ff19218659f76fd)

## v0.15.10 (2026-10-05) — New /poteto-help skill — ask how to use pstack anytime [New skill]

Not sure which playbook or skill fits your task? Type /poteto-help with a question to get an answer and a ready-to-paste prompt without starting an expensive coding run.

- Added /poteto-help to answer setup and workflow questions safely without touching your code.

Commits: [4e5b1cf](https://github.com/cursor/plugins/commit/4e5b1cf2ccb0ea3716f08c8ee0a5856b5ab93536)

## v0.15.9 (2026-10-04) — Clearer performance diagnosis step [Playbooks, Polish]

Simplified the performance-issue playbook so agents focus directly on finding the real bottleneck.

- Streamlined step 2 of the Perf issue playbook.

Commits: [e43c7ee](https://github.com/cursor/plugins/commit/e43c7ee26e0038c6c1fa8380dd34ce86ff94cb2a)

## v0.15.8 (2026-10-03) — /architect designs code that prevents future agent mistakes [Update]

Upgraded /architect to design cleaner boundaries and types so future AI agents working in the repo are much less likely to misuse your APIs.

- /architect now prioritizes mistake-proof interfaces and clear module boundaries.

Commits: [a586282](https://github.com/cursor/plugins/commit/a58628271271837ef5f386adca29c0812683a19a)

## v0.15.7 (2026-10-03) — New /correct skill — stop agents from repeating the same mistake [New skill]

Tired of correcting an agent twice for the same issue? Run /correct and it fixes the repo itself (architecture, types, lint rule, or test) so the mistake becomes impossible.

- Added /correct to turn repeated human corrections into permanent structural guardrails.

Commits: [9511e60](https://github.com/cursor/plugins/commit/9511e60321f7e533a187d62854a3d53a53752874)

## v0.15.6 (2026-10-03) — New Explain-the-Number principle, fresher subagents & hourly progress ticks [Playbooks, Verification]

Added the Explain-the-Number principle (never report a metric without context), fresher subagents for cleaner context windows, hourly status ticks during long autopilot runs, and clearer PR headings.

- Added Explain the Number principle so benchmark and latency claims include units and baselines.
- Improved subagent freshness, hourly autopilot status updates, and PR formatting.

Commits: [23e4138](https://github.com/cursor/plugins/commit/23e4138daa01c42d4969f7a5465f82704e64f798)

## v0.15.5 (2026-09-23) — Consistent model-rule reading across all skills [Models, Fix]

Fixed rule conflicts so every pstack skill reads your /setup-pstack model configuration the exact same way.

- Resolved conflicting rule behavior and standardized how skills load your model overrides.

Commits: [12d587d](https://github.com/cursor/plugins/commit/12d587dfb20741cafc376c42c696c5f6e2a64487)

## v0.15.4 (2026-09-23) — Cut 19 instructions modern models no longer need [Polish]

Removed outdated hand-holding instructions that Opus 5.5 handles natively, keeping prompts lean and focused.

- Deleted 19 unnecessary instructions and cleaned old model names out of upgrade help.

Commits: [b0b9c7a](https://github.com/cursor/plugins/commit/b0b9c7a0baf8b6aa1d00bf77d4101e577d4ba411), [b42effe](https://github.com/cursor/plugins/commit/b42effe0aa50f59c693d7e2924714e015e00bf7c)

## v0.15.3 (2026-09-23) — Budget picker in /setup-pstack + Opus 5.5 & Grok 4.7 defaults [Models]

/setup-pstack now lets you pick a reasoning budget (max / xhigh / high / medium) and updated default models to Opus 5.5 and Grok 4.7.

- Added a reasoning budget choice during /setup-pstack.
- Updated default models to Opus 5.5 and Grok 4.7.

Commits: [70b2dc8](https://github.com/cursor/plugins/commit/70b2dc8b4b85c8d5648624ca40d692c421fff32f), [5bf2b15](https://github.com/cursor/plugins/commit/5bf2b1544db739998121a306340631963c2ff3de), [889ec4b](https://github.com/cursor/plugins/commit/889ec4b68fa5aab0e867dad71ec3fdf386ae48f3)

## v0.15.2 (2026-09-11) — Live in-chat status updates during long runs [Update]

Added clean in-chat status ticks so you can tell at a glance what a long run is doing, plus neutral phrasing.

- Added periodic in-chat progress ticks and operator-neutral language.

Commits: [f5bdd68](https://github.com/cursor/plugins/commit/f5bdd6826fd0a0d9cbc4347134c3a74a200b9d9d)

## v0.15.1 (2026-09-09) — Every claim must show proof or say it's an assumption [Verification]

Tightened verification across pstack so agents never state guesses as facts — every claim is backed by evidence or clearly labeled.

- Required agents to attach real evidence to claims or explicitly label unverified assumptions.

Commits: [f8abedd](https://github.com/cursor/plugins/commit/f8abeddd1862dc73704e3d719dd73df0d51b8c71)

## v0.15.0 (2026-09-08) — Major 0.15.0 release: two new principles and cleaner skill prose [Playbooks, Polish]

Added two new engineering principles, tightened wording across all skills for better clarity, and synced documentation counts.

- Added two new principle skills and ran a density pass across the entire skill library.
- Replaced heavy punctuation with simpler, clearer sentences across skill prompts.

Commits: [71ed0d1](https://github.com/cursor/plugins/commit/71ed0d1076fec562c1b74ee353121a8d00f75382), [d7cde2b](https://github.com/cursor/plugins/commit/d7cde2b84eadbcd6fd890302c876f4436ccb6d82), [e8d856f](https://github.com/cursor/plugins/commit/e8d856f0273b42ebafe0ec3546bd645709e7c1b0)

## v0.14.8 (2026-09-03) — Optimized plugin logo size [Fix]

Compressed the pstack plugin icon under 512 KiB for faster installs.

- Shrank plugin logo asset under 512 KiB.

Commits: [7314f72](https://github.com/cursor/plugins/commit/7314f723a487ec406b6369fe5865ba034cfed166)

## v0.14.7 (2026-09-02) — Added official pstack plugin logo [Polish]

Added the visual icon shown in Cursor's plugin marketplace.

- Added plugin logo asset.

Commits: [efa2a53](https://github.com/cursor/plugins/commit/efa2a531985e0a8084d36ff3cf87233be8a9f34b)

## v0.14.6 (2026-09-01) — Git-host neutral playbooks & safer skill triggers [Playbooks, Models, Fix]

Playbooks now work cleanly regardless of git host (not tied to a single forge), updated Fable 5.1 defaults, and stopped five utility skills from firing accidentally.

- Made shipping and PR playbooks forge-neutral and updated Fable 5.1 defaults.
- Disabled accidental auto-invocation on five skills meant to be run manually.

Commits: [23a56e2](https://github.com/cursor/plugins/commit/23a56e2dac2efd54788056db8eced26e371d7b5e), [73f8be4](https://github.com/cursor/plugins/commit/73f8be4873ea4ba2b7378243a036d3360c69e04d)

## v0.14.5 (2026-08-27) — Fixed /make-bot-ui skill registration [Fix]

Moved /make-bot-ui to the top-level skills directory so slash-command autocomplete picks it up properly.

- Registered /make-bot-ui at the skills root.

Commits: [6fecddb](https://github.com/cursor/plugins/commit/6fecddba65801f9b9c08b8b328d998ee5b09d290)

## v0.14.4 (2026-08-27) — New /make-bot-ui skill for webhook dashboards [New skill]

Generates a clean web UI whose buttons trigger a bot over a webhook.

- Added /make-bot-ui to scaffold webhook-connected control pages.

Commits: [799151d](https://github.com/cursor/plugins/commit/799151d91b6e12ee7dbd09f708eec108d7de9b3b)

## v0.14.3 (2026-08-25) — Multi-PR plans now use a verified checklist [Playbooks]

Multi-phase work now tracks each PR in an explicit checklist where every unit must pass checks before the next starts.

- Turned multi-PR plans into a step-by-step verified checklist.

Commits: [bdf7aa3](https://github.com/cursor/plugins/commit/bdf7aa355337897f167153e05069aca505dae17c)

## v0.14.2 (2026-08-21) — Stronger workflow and system-boundary guidance [Playbooks]

Improved guidance on validating inputs at system edges while keeping internal business logic clean and pure.

- Updated workflow and boundary discipline documentation.

Commits: [4612556](https://github.com/cursor/plugins/commit/46125561306434d8a1d7745d540d8932ab0cd2a2)

## v0.14.1 (2026-08-13) — Updated Grok default to 4.6 & refreshed guide [Models, Polish]

Bumped the default Grok model from 4.5 to 4.6 and brought the official guide up to date with new playbooks and skills.

- Bumped Grok default from 4.5 to 4.6.
- Updated the official guide to cover recent skills and playbooks.

Commits: [63d938c](https://github.com/cursor/plugins/commit/63d938c2e4a165a0fec1bd0f61a8e325f0cb751e), [424829e](https://github.com/cursor/plugins/commit/424829e3e0f7e5a8b9181412ca04e84e026a0c02)

## v0.14.0 (2026-08-02) — Added /bro + Babysit, Shipping, Orchestrate, and Worktree cleanup playbooks [New skill, Playbooks]

A big everyday productivity release: added /bro to simplify dense replies, plus dedicated playbooks for getting PRs green, landing stacks, coordinating big projects, and freeing disk space.

- Added /bro to translate jargon-heavy replies into plain English.
- Added Babysit, Shipping, Orchestrate, and Worktree cleanup playbooks.

Commits: [99559f2](https://github.com/cursor/plugins/commit/99559f2f52047978602ef365589275831e76af07)

## v0.13.0 (2026-08-02) — Added Autopilot playbooks, /no-comments (Comment Sicko), and /technical-writing [New skill, Playbooks]

Introduced hands-off Autopilot PR queues, the Comment Sicko reviewer to hunt noisy comments, and /technical-writing for crisp docs.

- Added Autopilot-full and Autopilot-stack playbooks for managing PR queues.
- Added /no-comments (powered by the Comment Sicko agent) and /technical-writing.

Commits: [b047069](https://github.com/cursor/plugins/commit/b047069f4f3a73e87dd1f11f7913386d25876b91)

## v0.12.0 (2026-07-30) — Refreshed official guide for 0.12.0 [Polish]

Brought the pstack guide up to date with /swarm and verification workflows.

- Refreshed official guide documentation for v0.12.0.

Commits: [0b7ef5b](https://github.com/cursor/plugins/commit/0b7ef5b61f39d60645c54101ebac762fbb493494)

## v0.11.15 (2026-07-30) — New /swarm skill — run parallel workers and combine into one report [New skill]

Fan out independent slices of work (like auditing every package in a monorepo) across parallel subagents and collect one clean summary.

- Added /swarm for parallel slice-by-slice execution with a single aggregated report.

Commits: [b79f8ca](https://github.com/cursor/plugins/commit/b79f8ca89e36b8d4f2d51e51a77a83ef7d5b5c3a)

## v0.11.14 (2026-07-30) — Polished /swarm + feature maps in verification skills [Verification, Polish]

Refined /swarm after initial feedback and added feature maps to generated verification skills so agents know every user flow to check.

- Refined /swarm behavior from review feedback.
- Added feature-map references to /create-verification-skill.

Commits: [91dd7b7](https://github.com/cursor/plugins/commit/91dd7b7119883318831e54b00aea544fef96bc8d), [4483dcd](https://github.com/cursor/plugins/commit/4483dcd246c3212ff38890bd53977c16d7b54fb7)

## v0.11.13 (2026-07-29) — Deeper interface design guidance in /architect [Update]

Improved /architect so it focuses even more on how callers actually use your APIs before writing implementation code.

- Expanded /architect interface and caller-first design guidance.

Commits: [45c66fd](https://github.com/cursor/plugins/commit/45c66fde1f1681a902a30d1ae8bca1cc64465d6e)

## v0.11.12 (2026-07-27) — Constructive type modeling guidance [Update]

Taught pstack how to use types to make invalid states impossible instead of sprinkling defensive runtime checks everywhere.

- Added constructive type-modeling guidance to type-system principles.

Commits: [91be0f9](https://github.com/cursor/plugins/commit/91be0f994b5de7a75f4d6f2b3b00958126d9195e)

## v0.11.10 (2026-07-26) — Clearer handling of surprises during overnight runs [Playbooks]

Clarified how autonomous runs should log and handle unexpected issues they discover while you are away.

- Clarified ownership of discoveries made during autonomous runs.

Commits: [ba7b590](https://github.com/cursor/plugins/commit/ba7b5907843e1e21ec692418c180e1f912cbf7d3)

## v0.11.9 (2026-07-26) — Added Opus 5 to multi-model review panels [Models]

Included Opus 5 in pstack's multi-model review and design panels.

- Added Opus 5 as a seat in multi-model panels.

Commits: [d45ad02](https://github.com/cursor/plugins/commit/d45ad028b7d50fca8550a33e7b40842e67fea284)
