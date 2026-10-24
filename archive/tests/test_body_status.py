"""Tests for body_status calculation and parsing in VaultStore."""

from hypersearch.vault.store import VaultStore


def test_short_content_body_status(store, tmp_vault):
    content = " ".join(["word"] * 10)
    note_id = store.add_note("Short Note", content)
    md_file = tmp_vault / "notes" / f"{note_id}.md"
    file_text = md_file.read_text(encoding="utf-8")
    assert 'body_status: "empty"' in file_text


def test_partial_content_body_status(store, tmp_vault):
    content = " ".join(["word"] * 200)
    note_id = store.add_note("Partial Note", content)
    md_file = tmp_vault / "notes" / f"{note_id}.md"
    file_text = md_file.read_text(encoding="utf-8")
    assert 'body_status: "partial"' in file_text


def test_full_content_body_status(store, tmp_vault):
    content = " ".join(["word"] * 600)
    note_id = store.add_note("Full Note", content)
    md_file = tmp_vault / "notes" / f"{note_id}.md"
    file_text = md_file.read_text(encoding="utf-8")
    assert 'body_status: "full"' in file_text


def test_explicit_body_status_override(store, tmp_vault):
    content = " ".join(["word"] * 10)
    note_id = store.add_note("Paywall Note", content, body_status="paywall")
    md_file = tmp_vault / "notes" / f"{note_id}.md"
    file_text = md_file.read_text(encoding="utf-8")
    assert 'body_status: "paywall"' in file_text


def test_round_trip_parse_frontmatter(store, tmp_vault):
    content = " ".join(["word"] * 200)
    note_id = store.add_note("Roundtrip Note", content)
    md_file = tmp_vault / "notes" / f"{note_id}.md"
    file_text = md_file.read_text(encoding="utf-8")
    parsed = VaultStore._parse_frontmatter(file_text)
    assert parsed.get("body_status") == "partial"
    assert parsed.get("body") == content
