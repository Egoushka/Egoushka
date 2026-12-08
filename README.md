<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/readme/banner-dark.svg">
  <img alt="Yehor-Hrabovskyi: Yehor Hrabovskyi, a backend-leaning full-stack developer in Kyiv: payment and trade flows in .NET at work, tools for coding agents in my own time." src=".github/readme/banner-light.svg" width="100%">
</picture>

Yehor Hrabovskyi, a backend-leaning full-stack developer in Kyiv: payment and trade flows in .NET at work, tools for coding agents in my own time.

<p><a href="https://hrabovskyi.online">hrabovskyi.online</a> &nbsp;·&nbsp; <a href="https://hrabovskyi.online/writing/">Writing</a> (<a href="https://hrabovskyi.online/feed.xml">RSS</a>) &nbsp;·&nbsp; <a href="https://www.linkedin.com/in/yehor-hrabovskyi">LinkedIn</a></p>

<!-- plainsight:intro:start -->
I'm a backend-first .NET developer in Kyiv. I build trade and payment flows, reconciliation and third-party integrations for a European crypto brokerage. I run everything I make on one Hetzner server, deployed from Git. I maintain Attest, a C# library that validates national identification numbers, tax identification numbers, VAT codes and postal codes for 87 countries. I work with C#, .NET, Angular and TypeScript at work, and Python, Kotlin, Postgres and Next.js on my own projects.
<!-- plainsight:intro:end -->

## What I build

Every public project, with its latest release and the last CI run on its main branch, read from GitHub at each redraw.

<!-- products:start -->
### For coding agents

- [**chargehand**](https://github.com/Egoushka/chargehand): Ask a question about your code from Claude Code or any MCP client and get back claims that each cite a file at a pinned commit, checked before you see them <sub>v0.19.41 · ci passing</sub>
- [**switchboard**](https://github.com/Egoushka/switchboard): One MCP front door to every tool behind your gateway: agents see five tools instead of hundreds, and every write waits for a tap on your phone <sub>no release yet · ci passing</sub>
- [**agent-checks**](https://github.com/Egoushka/agent-checks): Fast commit and CI checks that catch what coding agents get wrong and tell the agent how to fix it <sub>v0.1.6 · ci passing</sub>
- [**agent-skills**](https://github.com/Egoushka/agent-skills): Agent skills for Claude Code, OpenCode and Codex: my own plus reviewed upstream ones, each pinned to a commit and showing what it costs in context <sub>no release yet · ci passing</sub>
- [**claude-mods**](https://github.com/Egoushka/claude-mods): Fifteen Claude Code mods you install one at a time: guardrails, a model router, a slop filter, memory recall, a live pane and more <sub>no release yet · ci passing</sub>
- [**brickyard**](https://github.com/Egoushka/brickyard): Ask your repository whether a part that does X already exists, and get one line per match: file, lines, kind, signature <sub>no release yet · ci failing</sub>
- [**ghgate**](https://github.com/Egoushka/ghgate): GitHub gateway for AI agents: a forward proxy that caches, coalesces and ETag-revalidates reads, spends them on a GitHub App bucket, and keeps real tokens away from agents <sub>no release yet · ci passing</sub>
- [**subgate**](https://github.com/Egoushka/subgate): A self-hosted ledger that gives each of your programs a paced weekly share of your own AI subscription <sub>v0.1.0 · ci passing</sub>
- [**periscope**](https://github.com/Egoushka/periscope): A browser for AI agents and people: one shared session, any engine, live view and take-over <sub>no release yet</sub>
- [**tin**](https://github.com/Egoushka/tin): Lets AI agents use an Android phone's apps through MCP: every app's AppFunctions become typed tools, nothing runs unless you allow it, and payments never do <sub>v0.1.80 · ci passing</sub>
- [**implock**](https://github.com/Egoushka/implock): Write a C# method signature and a doc comment once; a model writes the body once, and a committed lock file keeps it, so builds never call a model <sub>no release yet · ci passing</sub>

### Libraries

- [**attest**](https://github.com/Egoushka/attest): Validates national identification numbers, tax identification numbers, VAT codes and postal codes for 87 countries, against the rule each country publishes <sub>v1.2.1 · ci passing</sub>
- [**switchknife**](https://github.com/Egoushka/switchknife): Small .NET libraries for services that run on their own: a step journal that survives a crash, bi-temporal facts, safe URL fetching, polling and test kits. Each does one job and works with Native AOT <sub>facts/v0.2.1 · ci failing</sub>
- [**x402-mcp-dotnet**](https://github.com/Egoushka/x402-mcp-dotnet): Paid MCP tools for .NET: mark a tool [PaidTool] and an AI agent pays for each call in USDC before it runs <sub>no release yet · ci passing</sub>

### Self-hosted

- [**chronicle**](https://github.com/Egoushka/chronicle): Self-hosted memory for one person's chat archive and activity streams, indexed by conversation instead of by message and served to AI assistants over MCP <sub>v0.8.0 · ci passing</sub>
- [**oura-platform**](https://github.com/Egoushka/oura-platform): Self-hosted personal health warehouse: pulls Oura Ring data into Postgres/TimescaleDB to join against calendar, training and environment data <sub>no release yet · ci failing</sub>
- [**oura-mcp-app**](https://github.com/Egoushka/oura-mcp-app): MCP App: interactive Oura Ring trend charts from a self-hosted warehouse <sub>no release yet · ci passing</sub>
- [**recipes**](https://github.com/Egoushka/recipes): Cooking journal: recipes, techniques, own creations and configs (oven dial) as a shell integration and MCP service <sub>no release yet · ci passing</sub>

### Other

- [**ci**](https://github.com/Egoushka/ci): Reusable GitHub Actions workflows for CI, releases and the README check, called by every repo of mine from one pinned tag <sub>v1.2.1</sub>
- [**handdesk**](https://github.com/Egoushka/handdesk): Use your Mac on a Meta Quest 3 with your hands: pinch to click, two fingers to scroll, three-finger swipes for Spaces, and a virtual keyboard you type on at your real desk <sub>v0.4.0 · ci passing</sub>
- [**lab**](https://github.com/Egoushka/lab): A public playground of small experiments, each with a question, a check, a stop rule and a cost, and an honest result when it ends <sub>no release yet</sub>
- [**personal-website**](https://github.com/Egoushka/personal-website): The source of hrabovskyi.online, my portfolio and blog: a static Next.js site that I test, deploy and host myself <sub>no release yet · ci passing</sub>
- [**warp-swiftbar**](https://github.com/Egoushka/warp-swiftbar): A SwiftBar menu-bar plugin that shows the Cloudflare WARP client's state and controls it, so you can quit the WARP app and keep the tunnel <sub>no release yet</sub>
<!-- products:end -->

## Latest writing

<!-- posts:start -->
- `27 Nov` [Commit the answer, not the prompt: a lock file for model-written C#](https://hrabovskyi.online/writing/implock/?utm_source=feed&utm_medium=rss)
- `17 Oct` [My prompt enhancer's acceptance rate is zero, by design](https://hrabovskyi.online/writing/rewrite-nobody-can-accept/?utm_source=feed&utm_medium=rss)
- `10 Oct` [HTTP 402 waited 29 years for a payer. An AI agent fits.](https://hrabovskyi.online/writing/paid-mcp-tools/?utm_source=feed&utm_medium=rss)
- `29 Sep` [My orchestrator lost its first blind test, 0.333 to 0.667](https://hrabovskyi.online/writing/chargehand-blind-test/?utm_source=feed&utm_medium=rss)
- `29 Sep` [My search scored 48.2% on its first eval. Then I found the scoreboard was wrong twice.](https://hrabovskyi.online/writing/chronicle-vs-grep/?utm_source=feed&utm_medium=rss)
<!-- posts:end -->

## Live from the box

<!-- box:start -->
181 containers running, 1 unhealthy · 63 hours coded in the last 30 days · 13 posts, latest 27 Nov. Most typed: Markdown 41%, Text 14%, C# 13%, Typescript 9%. <sub>Read 8 Dec, 13:23 UTC from <a href="https://hrabovskyi.online/status.json">status.json</a>.</sub>
<!-- box:end -->

## Help and feedback

A question or a bug in one of the projects: open an issue in its repo ([chargehand](https://github.com/Egoushka/chargehand/issues), [Attest](https://github.com/Egoushka/attest/issues), [switchboard](https://github.com/Egoushka/switchboard/issues), [Chronicle](https://github.com/Egoushka/chronicle/issues)). Anything else: write to me through [hrabovskyi.online](https://hrabovskyi.online).

<sub>The lists above redraw daily from the GitHub API and <a href="https://hrabovskyi.online/status.json">status.json</a>. <a href="https://github.com/Egoushka/Egoushka/blob/main/scripts/render.py">How</a>.</sub>
