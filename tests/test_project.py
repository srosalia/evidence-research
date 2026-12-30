"""Regression tests for the formatter, citation validation and distribution boundaries."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import brief
import build


class BriefTests(unittest.TestCase):
    def setUp(self):
        base = build.ROOT / "examples" / "remote-jobs"
        self.packet = brief.read(base / "packet.json")
        self.report = brief.read(base / "findings.json")
        self.claim = self.report["claims"][0]

    def test_neutral_packet(self):
        for domain in build.EXAMPLES:
            base = build.ROOT / "examples" / domain
            packet = brief.read(base / "packet.json")
            result = brief.render(packet)
            self.assertNotIn(brief.read(base / "findings.json")["headline"], result)
            self.assertNotIn("## Decision", result)
            for record in packet["records"]:
                self.assertIn(f'**{record["id"]}**', result)

    def test_withheld_origins(self):
        result = brief.render(brief.read(build.ROOT / "examples" / "trailquest" / "packet.json"))
        self.assertIn("2 stated origins · 1 with origin withheld", result)

    def test_duplicate_json_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "records.json"
            p.write_text('{"id":"A","id":"B"}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Duplicate field"):
                brief.read(p)

    def test_colliding_ids(self):
        self.packet["records"][1]["id"] = self.packet["records"][0]["id"].lower()
        with self.assertRaisesRegex(ValueError, "Duplicate ID"):
            brief.sources(self.packet)

    def test_missing_or_repeated_citations(self):
        for ids in ([], ["MISSING"], ["R1", "R1"], ["r1"]):
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                self.claim["refs"] = ids
                brief.validate(self.packet, self.report)

    def test_excluded_records(self):
        for excluded in (["MISSING"], [self.claim["refs"][0]]):
            with self.subTest(excluded=excluded), self.assertRaises(ValueError):
                self.claim["excluded"] = excluded
                brief.validate(self.packet, self.report)

    def test_ratings(self):
        for rating, answer in (("Conflicting", "Mixed"), ("Supported", "Unknown"), ("Maybe", "Yes")):
            with self.subTest(rating=rating), self.assertRaises(ValueError):
                self.claim.update(rating=rating, answer=answer, refs=["R1"])
                brief.validate(self.packet, self.report)
        self.claim.update(rating="Insufficient", answer="Unknown", refs=[])
        brief.validate(self.packet, self.report)

    def test_method_and_material_objection(self):
        for field in ("method", "challenge"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                brief.validate(self.packet, {**self.report, field: " "})

    def test_single_line_cells(self):
        self.claim["why"] = "A | B"
        self.assertIn(r"A \| B", brief.render(self.packet, self.report))
        self.claim["why"] = "A\nB"
        with self.assertRaises(ValueError):
            brief.render(self.packet, self.report)


class DistributionTests(unittest.TestCase):
    def test_single_message_and_separate_reviewer(self):
        files = build.native()
        chat = build.chat(files)
        lead = chat["evidence-research.md"]
        self.assertNotIn(b"references/", lead)
        self.assertFalse(lead.startswith(b"---"))
        self.assertEqual(chat["reviewer.md"], files["references/reviewer.md"])
        self.assertIn(b"Act as lead by default", lead)
        self.assertIn(b"explicit assignment", chat["reviewer.md"])
        self.assertNotIn(b"Stop after the assessment", lead)
        self.assertNotIn(chat["reviewer.md"].strip(), lead)
        self.assertNotIn(b"Act as lead", chat["reviewer.md"])
        for path in build.reference_paths(build.PROFILES):
            if path != build.REVIEWER:
                self.assertIn(files[path].strip(), lead)

    def test_extra_profile_needs_no_example(self):
        files = build.native()
        slug = "fixture-v2"
        while slug in build.PROFILES:
            slug += "-2"
        profiles = (*build.PROFILES, slug)
        path = f"references/{slug}.md"
        files["SKILL.md"] += f"\nUse the [pricing guide]({path}).\n".encode()
        files[path] = b"# Version two price rules"
        with self.assertRaisesRegex(ValueError, "Unresolved chat link"):
            build.chat(files)
        chat = build.chat(files, profiles)
        self.assertIn(b"Use the pricing guide.", chat["evidence-research.md"])
        self.assertIn(b"# Version two price rules", chat["evidence-research.md"])
        self.assertNotIn(b"Version two", chat["reviewer.md"])

    def test_invalid_or_duplicate_profiles(self):
        for invalid in (("x", "x"), ("handoff",), ("reviewer",), ("../test",), ("a--b",)):
            with self.subTest(profiles=invalid), self.assertRaises(ValueError):
                build.reference_paths(invalid)

    def test_mixed_checkout_line_endings(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            path = root / "file.md"
            path.write_bytes(b"one\r\ntwo\n")
            with patch.object(build, "ROOT", root):
                self.assertEqual(build.load_text(path), b"one\ntwo\n")

    def test_license_copies(self):
        license_text = build.load_text(build.ROOT / "LICENSE")
        self.assertTrue(license_text.startswith(b"MIT License\n"))
        self.assertIn(b"Permission is hereby granted", license_text)
        for folder in (build.SKILL, build.ROOT / "chat"):
            self.assertEqual(build.load_text(folder / "LICENSE"), license_text)

    def test_stale_generation(self):
        with patch.object(build, "generated", return_value={"chat/reviewer.md": b"stale"}):
            with self.assertRaisesRegex(ValueError, "Stale file"):
                build.verify_generated()

    def test_existing_archives_untouched(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            old = folder / "evidence-research-chat.zip"
            old.write_bytes(b"previous version")
            with self.assertRaises(ValueError):
                build.build(folder)
            self.assertEqual(old.read_bytes(), b"previous version")
            self.assertEqual(list(folder.iterdir()), [old])

    def test_archive_contents_and_reproducibility(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = build.build(Path(tmp) / "one")
            second = build.build(Path(tmp) / "two")
            expected = {
                "portfolio": {"evidence-research-portfolio/" + n: build.ROOT / n for n in build.SOURCE},
                "skill": {"evidence-research/" + n: build.SKILL / n for n in build.NATIVE},
                "chat": {"chat/" + n: build.ROOT / "chat" / n
                         for n in ("evidence-research.md", "reviewer.md", "LICENSE")},
            }
            self.assertEqual(first.keys(), expected.keys())
            for kind, files in expected.items():
                self.assertEqual(first[kind].read_bytes(), second[kind].read_bytes())
                with ZipFile(first[kind]) as archive:
                    self.assertIsNone(archive.testzip())
                    self.assertCountEqual(archive.namelist(), files.keys())
                    for name, original in files.items():
                        self.assertEqual(archive.read(name), build.load_text(original))
