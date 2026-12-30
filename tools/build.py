"""Build the source, native and chat editions without network access."""
import argparse
from pathlib import Path
import re
from zipfile import ZIP_STORED, ZipFile, ZipInfo
from brief import read, render, require

ROOT = Path(__file__).resolve().parents[1]
NAME = "evidence-research"
SKILL = ROOT / "skills" / NAME
PROFILES = ("remote-jobs", "trailquest", "custom")
EXAMPLES = ("remote-jobs", "trailquest")
REVIEWER = "references/reviewer.md"
CHAT = ("evidence-research.md", "reviewer.md", "LICENSE")
SOURCE_BASE = (
    ".gitattributes", ".gitignore", "LICENSE", "README.md", "CONTRIBUTING.md",
    "docs/architecture.md", "docs/setup.md", "examples/software-plans.md",
    "tools/brief.py", "tools/build.py", "tools/check.py", "tests/test_project.py",
)


def reference_paths(profiles):
    names = (*profiles, "handoff", "reviewer")
    require(len(names) == len(set(names)), "Duplicate or reserved profile name")
    require(all(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", n) for n in names),
            "Use lowercase profile slugs with optional digits and hyphens")
    return tuple(f"references/{name}.md" for name in names)


NATIVE = ("SKILL.md", "agents/openai.yaml", "LICENSE", *reference_paths(PROFILES))
SOURCE = (
    *SOURCE_BASE,
    *(f"skills/{NAME}/{n}" for n in NATIVE),
    *(f"chat/{n}" for n in CHAT),
    *(f"examples/{folder}/{n}" for folder in EXAMPLES
      for n in ("packet.json", "findings.json", "request.md", "answer.md")),
)


def load_text(path):
    require(path.resolve() == path and path.is_file() and path.is_relative_to(ROOT),
            f"Missing or unsafe input {path}")
    # Normalize CRLF even for source copied outside a Git checkout.
    return path.read_text(encoding="utf-8").encode("utf-8")


def native():
    return {name: load_text(ROOT / "LICENSE" if name == "LICENSE" else SKILL / name)
            for name in NATIVE}


def chat(files, profiles=PROFILES):
    text = files["SKILL.md"].decode("utf-8")
    require(text.startswith("---\n") and "\n---\n" in text, "Missing skill metadata")
    lead = text.split("\n---\n", 1)[1].strip()
    # Inline only registered profiles and the lead handoff. Keep the reviewer separate.
    sections = []
    for path in reference_paths(profiles):
        require(f"]({path})" in lead, f"Missing link to {path}")
        link = r"\[([^\]]+)\]\(" + re.escape(path) + r"\)"
        if path == REVIEWER:
            lead = re.sub(link, "separate reviewer.md prompt (request it if unavailable)", lead)
        else:
            lead = re.sub(link, r"\1", lead)
            sections.append(files[path].decode("utf-8").strip())
    sections.append("## Begin the task\n\nApply only relevant profiles. Follow the accompanying "
                    "research request. If none was supplied, ask what decision the user needs.")
    combined = "\n\n".join([lead, *sections]) + "\n"
    require("references/" not in combined, "Unresolved chat link")
    return {NAME + ".md": combined.encode("utf-8"), "reviewer.md": files[REVIEWER],
            "LICENSE": files["LICENSE"]}


def generated():
    files = native()
    result = {"chat/" + n: data for n, data in chat(files).items()}
    result[f"skills/{NAME}/LICENSE"] = files["LICENSE"]
    for profile in EXAMPLES:
        folder = ROOT / "examples" / profile
        packet = read(folder / "packet.json")
        findings = read(folder / "findings.json")
        for file, report in [("request", None), ("answer", findings)]:
            text = render(packet, report, example=True)
            result[f"examples/{profile}/{file}.md"] = text.encode("utf-8")
    return result


def verify_generated():
    for name, data in generated().items():
        require(load_text(ROOT / name) == data, f"Stale file {name}. Run tools/build.py --refresh")


def write_zip(target, prefix, files):
    # Small text packages can use stored entries to avoid compressor version differences.
    with ZipFile(target, "x") as z:
        for name, data in sorted(files.items()):
            info = ZipInfo(f"{prefix}/{name}", (2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=ZIP_STORED)


def build(destination):
    verify_generated()
    source = {name: load_text(ROOT / name) for name in SOURCE}
    files = native()
    bundles = {"portfolio": (NAME + "-portfolio", source),
               "skill": (NAME, files), "chat": ("chat", chat(files))}
    destination.mkdir(parents=True, exist_ok=True)
    outputs = {kind: destination / f"{NAME}-{kind}.zip" for kind in bundles}
    for file in outputs.values():
        require(not file.exists() and not file.is_symlink(), f"Use an empty destination. Found {file}")
    for kind, (prefix, content) in bundles.items():
        write_zip(outputs[kind], prefix, content)
    return outputs


def refresh():
    data = generated()
    for name in data:
        path = ROOT / name
        require(path.resolve() == path and not path.is_symlink(), f"Refusing linked output {name}")
    for name, content in data.items():
        path = ROOT / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    modes = cli.add_mutually_exclusive_group()
    modes.add_argument("--out", type=Path, default=ROOT / "dist", help="New or empty destination")
    modes.add_argument("--refresh", action="store_true", help="Refresh chat, examples and license copies")
    args = cli.parse_args()
    if args.refresh:
        refresh()
    else:
        for path in build(args.out).values():
            print(path)
