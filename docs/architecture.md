# Architecture and design decisions

The lead owns the research question and the answer. A reviewer checks a limited copy of the evidence. The host supplies any browsing, file access and separate sessions. No service coordinates the roles in the background.

```mermaid
flowchart TD
    Q[Question and scope] --> P[Screened records with stable IDs]
    P --> L[Initial assessment]
    P --> R[Separate reader when authorized]
    L --> C[Check the strongest objection]
    R --> C
    C --> D{Material new evidence?}
    D -->|Yes| A[Append records and revisit affected claims]
    A --> F[Reconcile by scope and authority]
    D -->|No or blocked| F
    F --> O[Decision, citations, caveats and review status]
```

## One evidence set, two roles

A packet includes the question, audience, date, scope, rules and permitted observations. A record needs a stable ID, issuer, original source group, direct link or local locator, relevant dates and limitations. A mirror can have its own record ID and still share an origin. The lead records its first assessment separately before reading a review.

A separate reader receives only approved evidence and task rules. The reviewer cannot supply independent corroboration merely by agreeing with the lead. If there is no separate reader, the lead checks its own work, discloses that limitation and continues. A user who explicitly requires independent review gets a provisional assessment if the review cannot be completed.

## What happens when evidence changes

For a material claim, identify the strongest plausible reason it might fail. Search only within scope. Preserve the original record IDs, append new observations and revisit dependent findings. If a reviewer participated, request reassessment on the screened additions when possible. Keep disagreements that the evidence cannot resolve.

In the [job example](../examples/remote-jobs/answer.md), an index lists a future deadline. A later notice for the same requisition closes applications early. The later, specific notice controls. A fee waiver on a neighboring requisition cannot resolve the question of cost. The same logic keeps the [trail calculation](../examples/trailquest/answer.md) tied to one gate and one visitor category.

## Decisions that shaped the skill

| Recurring problem | Behavior in the consolidated edition |
|---|---|
| Two readers count the same syndicated listing twice | Compare stable identities and group records by origin before counting. |
| An authentic excerpt concerns a different fee or vacancy | Check subject, dates, units and applicability alongside the citation. |
| Reviewers cite different amounts of context | Ask whether the cited evidence supports each claim. Exact citation-set equality is unnecessary. |
| A rejected revision leaves an unsafe original answer | Withhold both versions when neither is defensible. |
| A blank field becomes a confident negative | Separate evidence that rules a claim out from evidence that leaves it unknown. |
| Repeated confirmations make routine research burdensome | Resolve what can be resolved from records. Escalate only consequential gaps or actions requiring actual authorization. |

Earlier development used fictional records and returned mixed results across readers. Those observations informed these rules. They do not establish an accuracy guarantee, prove that a second reader always helps, or certify the current package on any host. The workflow does not require quizzes, confidence scores or a human decision on every claim.

## Source layout

- [SKILL.md](../skills/evidence-research/SKILL.md) contains the operating instructions. [References](../skills/evidence-research/references/) supply the specialist rules and reviewer boundary.
- [build.py](../tools/build.py) assembles three archives from explicit lists. It inlines the specialist profiles and the [neutral handoff](../skills/evidence-research/references/handoff.md) into the lead prompt. The [reviewer instructions](../chat/reviewer.md) remain a separate file.
- [brief.py](../tools/brief.py) renders a packet without reading findings unless supplied separately. It checks record IDs, ratings and citation membership. It cannot determine whether a source is truthful, a reviewer was isolated or a fee applies today.

The native and chat editions contain the instructions, license and any client metadata. Both run without Python. The source archive also includes the worked examples, documentation, maintenance tools and offline tests.
