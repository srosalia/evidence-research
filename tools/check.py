"""Check the source tree and run offline software tests. No model or network access."""
import re
import unittest
from build import NAME, NATIVE, ROOT, SKILL, SOURCE, native, verify_generated
from brief import require


def check_source():
    actual = {p.relative_to(SKILL).as_posix() for p in SKILL.rglob("*")
              if p.is_file() or p.is_symlink()}
    require(actual == set(NATIVE), f"Unexpected or missing skill paths: {actual ^ set(NATIVE)}")
    files = native()
    doc = files["SKILL.md"].decode("utf-8")
    # This project deliberately uses only two single-line metadata fields.
    header = re.match(r"^---\nname: ([a-z0-9-]+)\ndescription: ([^\n]+)\n---\n", doc)
    require(header and header[1] == NAME == SKILL.name, "Invalid skill name or header")
    require(0 < len(header[2].strip()) <= 1024, "Invalid description length")
    for name in NATIVE:
        if name.startswith("references/"):
            require(f"({name})" in doc, f"Unreachable reference {name}")
    verify_generated()
    paths = [ROOT / name for name in SOURCE if name.endswith(".md")]
    require(len(SOURCE) == len(set(SOURCE)), "Duplicate source entry")
    packaged = {ROOT / name for name in SOURCE}
    directories = {parent for path in packaged for parent in path.parents}
    require(all(path.is_file() and path.resolve() == path for path in packaged),
            "Missing or linked source file")
    for path in paths:
        text = path.read_text(encoding="utf-8")
        for link in re.findall(r"\]\(([^)]+)\)", text):
            if link.startswith(("https://", "#")):
                continue
            dest = (path.parent / link.split("#")[0]).resolve()
            boundary = SKILL if path.is_relative_to(SKILL) else ROOT
            require(dest.is_relative_to(boundary) and (dest in packaged or dest in directories), f"Broken link {path.name} -> {link}")


if __name__ == "__main__":
    check_source()
    print("Skill layout, local links and generated files checked.", flush=True)
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
    require(suite.countTestCases(), "No software tests found")
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    raise SystemExit(0 if result.wasSuccessful() else 1)
