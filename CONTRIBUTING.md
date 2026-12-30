# Maintaining Evidence Research

Use Python 3.9 or newer for maintenance. The tools use the standard library and make no model calls. Research itself needs only the instructions.

## Change the workflow once

Edit [SKILL.md](skills/evidence-research/SKILL.md) or its references. Keep the portable body free of client-specific commands. Edit [the source records](examples/remote-jobs/packet.json) and [the findings](examples/remote-jobs/findings.json) separately when changing a worked example. The generated Markdown files are derived copies.

```sh
python3 -B tools/build.py --refresh
python3 -B tools/check.py
python3 -B tools/build.py --out dist
```

The refresh command replaces the two chat prompts, four example Markdown files and two copies of the root [MIT License](LICENSE). The checks run in temporary directories. The build produces the [three documented archives](docs/setup.md) from explicit file lists in [tools/build.py](tools/build.py). Use a new destination if an archive already exists. To reproduce the artifacts, extract the portfolio ZIP and run the check and build commands from its top-level folder.

All packaged files are UTF-8 text. [.gitattributes](.gitattributes) requests LF checkouts. The build also normalizes line endings, sorts entries and fixes ZIP metadata. Add any new source-only files to `SOURCE_BASE` deliberately. Runtime files are selected through `NATIVE` and `CHAT`. Keep the root license authoritative.

## CI and releases

GitHub Actions runs `tools/check.py` on Python 3.9 and 3.14 for pull requests to `main`, pushes to `main`, new version tags and manual runs. It builds all three ZIPs, tests the extracted portfolio and checks that rebuilding from it produces byte-identical archives. Download the `evidence-research` artifact from a successful package job. After extracting the artifact, run `sha256sum --check SHA256SUMS` or `shasum -a 256 -c SHA256SUMS` in the folder containing the ZIPs.

Pushing a **new** tag matching `vMAJOR.MINOR.PATCH` (three numeric components) triggers publication. Tag the reviewed commit on `main` only when ready to publish. Review the package contents and license copies first. The release job checks that the tag still points to the tested commit and that the commit is in the history of `main`. It publishes the same three ZIPs and `SHA256SUMS` as a GitHub Release with generated notes. Use a new version for corrections.

Only the release job has write permission. Pull requests, branch pushes and manual runs never publish a release. The workflow uses GitHub's built-in token and needs no model credentials.

## Add a domain

For occasional use, append rules from the [custom profile](skills/evidence-research/references/custom.md) to your question. To ship a permanent profile, follow these steps.

1. Create `skills/evidence-research/references/pricing-v2.md` using your own unique name. Use lowercase letters or digits separated by optional single hyphens. The names `handoff` and `reviewer` are reserved.
2. In `SKILL.md`, add a routing instruction with a direct relative Markdown link to `references/pricing-v2.md`. Register the same slug `pricing-v2` in `PROFILES` in `tools/build.py`.
3. Run the refresh, check and build commands above. The profile is included in the native skill and lead chat prompt. Keep the independent reviewer separate.

Worked examples are optional. To add one, register its folder in `EXAMPLES` and provide `packet.json` and `findings.json` under that folder in `examples/`. Refresh to generate the request and answer.

## Render a cited brief

The optional renderer takes UTF-8 JSON and writes Markdown to standard output. A packet alone produces a record list. Before using it for independent review, screen the records and complete the [handoff template](skills/evidence-research/references/handoff.md) with claim IDs, dependencies, scope, applicable rules and gaps. Keep the second input and any rendered conclusions with the lead.

```sh
python3 -B tools/brief.py examples/remote-jobs/packet.json --example
python3 -B tools/brief.py examples/trailquest/packet.json examples/trailquest/findings.json --example
```

For your own local data, omit `--example`. Use trusted, screened text. The renderer formats Markdown and does not sanitize arbitrary HTML or verify facts. Do not commit private records. Keep draft data outside the source tree.

| Input | Fields |
|---|---|
| Packet | `profile`, `question`, `as_of`, `scope`, `records` |
| Record | Unique `id`, shared `origin` where applicable (use `Withheld` for redactions), `locator`, `text` |
| Findings | `headline`, `method`, `challenge`, `claims` |
| Claim | `claim`, `answer`, `rating`, `why`, `refs` and optional `excluded` |

Use the four evidence ratings from the skill. Reference arrays contain record IDs. An insufficient finding may have no supporting records. A conflict must name at least two records. Keep out-of-scope records separate from evidence used to reach a decision.

## Review before sharing

Use fictional examples. Check that a neutral packet contains no recommendations or personal material. Review generated diffs and all three archive inventories. Confirm the license copies match the root file. Exclude private research, credentials and provider transcripts from every distribution.
