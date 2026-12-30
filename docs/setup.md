# Use Evidence Research

Pick one route. The portable prompt works in a conversation. Native agent clients can load the same instructions from a project folder. You need the model or chat service of your choice. The skill itself requires no API key or Python installation.

## Choose the right files

| Archive | Extracted folder | Use |
|---|---|---|
| `evidence-research-portfolio.zip` | `evidence-research-portfolio/` | Includes the skill, chat prompts, examples, tests and tools. The GitHub Actions workflow is available only in the repository. Copy only the nested `skills/evidence-research/` folder for native use. |
| `evidence-research-skill.zip` | `evidence-research/` | Copy this whole folder to a discovery directory below. |
| `evidence-research-chat.zip` | `chat/` | Open `evidence-research.md` for the lead. Reserve `reviewer.md` for a separately assigned reviewer. |

Each archive includes the MIT License. The source tree also contains both ready-to-use editions.

## A single chat

Paste the contents of [evidence-research.md](../chat/evidence-research.md), then append your question and the material the model is allowed to inspect. The prompt includes both profiles and a custom profile guide. If a host cannot browse, supply the relevant text. A link alone is insufficient when the host cannot open it.

```text
Use the TrailQuest profile. From the attached notices, calculate the
North Gate day cost for two regular adults on the stated date.
Show entrance and registration separately. Flag anything unresolved.
Do not change app content or contact anyone.
```

This route also works as a text workflow for Claude, Gemini and other assistants without native skill installation. Tool access and context size depend on the host.

## Native skill

From the source, copy the entire [evidence-research folder](../skills/evidence-research) including its references. From the skill ZIP, extract its single top-level folder. Put it under **one discovery directory per client** in a project you control. Keep any existing installation intact until you have compared versions.

| Client | Expected project file | How to ask |
|---|---|---|
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/evidence-research/SKILL.md` | Start with `$evidence-research` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/evidence-research/SKILL.md` | Start with `/evidence-research` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `.gemini/skills/evidence-research/SKILL.md` or the shared `.agents/skills/` path | Ask Gemini to use the evidence-research skill by name |
| [Other Agent Skills hosts](https://agentskills.io/specification) | Follow the host’s discovery convention | Use the host’s skill selector or the text prompt |

Codex and Gemini CLI can share the same project copy under `.agents/skills/`. Claude Code uses its own path. The directory should contain `SKILL.md` directly. Avoid an extra nested folder. Start the client in that project. In Gemini CLI, use `/skills reload` and `/skills list` if needed. In Codex, check the skill picker. If discovery is unavailable or blocked by policy, use the standalone prompt.

### Example requests

**Codex**

```text
$evidence-research Check the attached employer notices. Can a worker
in Cebu do the job without travel? Show source IDs and any exceptions.
```

**Claude Code**

```text
/evidence-research Use TrailQuest to compare these two dated tariffs.
Which adult day fees apply at the named gate? Cite each component.
```

**Gemini CLI**

```text
Use the evidence-research skill to verify which features are included
in the listed plan. Check the exact tier, market and billing period.
```

## Optional independent review

One request is enough for the default workflow. When authorized and supported, a lead can ask a separate reader to inspect a neutral evidence packet. If the host has no separate context, the lead should finish with a disclosed self-check.

For a deliberate manual review, ask the lead to prepare the [neutral packet](../skills/evidence-research/references/handoff.md). Screen it for sensitive details. In a clean second context, give the following assignment along with [reviewer.md](../chat/reviewer.md) and the packet only.

```text
You are the independent reviewer. Assess only the attached neutral packet
under the reviewer instructions. Return your findings by claim ID.
```

Return the review to the lead for comparison. If material evidence changes, send only the screened additions back to the same reader. Sharing the lead’s answer, the full repository or a worked solution would compromise the review.

A separate session can share memory, project files or credentials. A prompt cannot guarantee isolation. Never relay sensitive content to a different provider without permission.

## Compatibility boundary

These setup paths follow the client documentation linked above. The source and generated packages are checked offline. The current edition has not been installed or exercised in live clients. Browsing, isolation, tool permissions, model quality and automatic selection vary by environment.
