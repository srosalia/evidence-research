# Evidence Research

**A portable Agent Skill for checking whether a claim holds up.** Give it a question and records, or ask it to check public sources. It returns a decision, the evidence behind it, the strongest objection and the gaps that still matter.

> **Example** · A job board says “remote worldwide.” Can someone based in the Philippines do the entire job without traveling, including onboarding?

[Setup guide](docs/setup.md) · [How it works](docs/architecture.md) · [Worked examples](#see-the-result) · [MIT License](LICENSE)

## Start with one request

**Compatibility** · This edition has passed offline file and packaging checks. Live installation and use in Codex, Claude Code and Gemini CLI remain unverified. Browsing and separate review depend on the host.

1. **Choose your setup.** In a text chat, paste the [lead instructions](chat/evidence-research.md). For an agent client, follow the [skill setup guide](docs/setup.md) and invoke the skill by name.
2. **Add the evidence.** Append the entire [fictional job request and six records](examples/remote-jobs/request.md) in the same message. Send it once. The example needs no personal files, browsing or second chat.
3. **Compare the result.** Open the [worked answer](examples/remote-jobs/answer.md) afterward. Look for separate conclusions about eligibility, travel, closing dates and application fees.

For your own listings, attach the records and ask something like this.

```text
Use evidence-research to check the attached listings for fully remote work
from the Philippines. Group duplicates. Check mandatory travel, closing
dates and application fees against the employer's terms. Cite the records.
Use only what I supplied. Do not apply or contact anyone.
```

For a fresh check, replace the supplied-only instruction with the public sources and date you want checked. Current research needs host tools that can open those sources. The skill does not install a browser, call a model API or run a background service.

## See the result

These examples use fictional records. Each request stands alone. The worked answers show what changed after checking contrary evidence.

| Decision | Source packet | Worked answer |
|---|---|---|
| Remote jobs · Does this vacancy qualify, and is it still open? | [Employer terms and reposts](examples/remote-jobs/request.md) | [Shortlist decision](examples/remote-jobs/answer.md) |
| TrailQuest · What would two hikers pay, and can an interview be adapted? | [Tariffs and permissions](examples/trailquest/request.md) | [Cost breakdown and rights](examples/trailquest/answer.md) |

For another domain, provide a few decision rules with the question. The [software plan example](examples/software-plans.md) shows how to define tier, market and billing scope without changing the workflow.

## How a decision is made

1. **Collect once.** Separate the claims. Record who said what, when it applied and which sources are copies.
2. **Check independently when possible.** A separate authorized reader gets the same evidence without the lead’s conclusion. When a separate reader is unavailable, the lead discloses a self-check.
3. **Look for contradictions.** Inspect the detail most likely to reverse the decision, such as an amendment, country restriction, duplicate listing or different gate.
4. **Resolve and cite.** Explain which record controls. Keep missing evidence visible. Recalculate affected amounts and identify anything that still needs approval.

Read the [architecture and design decisions](docs/architecture.md) for the review boundary, failure modes and limits. A check never grants permission to apply, reuse community material or publish a result.

## For maintainers

The Markdown skill is the source of truth. A small Python tool builds portable prompts and ZIPs. A second tool checks source IDs and renders structured records as Markdown briefs. Both use the standard library. They are optional for research.

```sh
python3 -B tools/check.py
python3 -B tools/build.py
```

See [contributing](CONTRIBUTING.md) for the build, citation checks and packaging rules. The source package excludes personal research, participant responses, evaluation logs, credentials and model transcripts.

## Attribution and license

The coordination pattern was inspired by [ARTEX](https://github.com/BaaRai/ARTEX). This project uses original research instructions and local tooling. It has no runtime dependency on ARTEX.

Evidence Research is available under the [MIT License](LICENSE). Source material used in a research task retains its own terms and permissions.
