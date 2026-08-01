from hypersearch.vault.store import VaultStore


def test_triple_dashes_in_body():
    text = (
        "---\n"
        "title: Test Title\n"
        "url: https://example.com\n"
        "---\n"
        "Some body text before HR\n"
        "---\n"
        "Some body text after HR"
    )
    result = VaultStore._parse_frontmatter(text)
    assert result["title"] == "Test Title"
    assert result["url"] == "https://example.com"
    assert "---" in result["body"]
    assert result["body"] == "Some body text before HR\n---\nSome body text after HR"


def test_triple_dashes_inside_value():
    text = (
        "---\n"
        'title: "quantum --- error correction"\n'
        "---\n"
        "Body content"
    )
    result = VaultStore._parse_frontmatter(text)
    assert result["title"] == "quantum --- error correction"
    assert result["body"] == "Body content"


def test_no_frontmatter():
    text = "# Heading\n\nThis is a note without frontmatter."
    result = VaultStore._parse_frontmatter(text)
    assert result["body"] == text
    assert "title" not in result


def test_unclosed_frontmatter():
    text = (
        "---\n"
        "title: Unclosed Title\n"
        "url: https://example.com\n"
        "No closing dashes line here."
    )
    result = VaultStore._parse_frontmatter(text)
    assert result["body"] == text
    assert "title" not in result


def test_regular_valid_frontmatter():
    text = (
        "---\n"
        "title: Regular Title\n"
        "author: Alice\n"
        "---\n"
        "Content goes here."
    )
    result = VaultStore._parse_frontmatter(text)
    assert result["title"] == "Regular Title"
    assert result["author"] == "Alice"
    assert "title:" not in result["body"]
    assert "author:" not in result["body"]
    assert "---" not in result["body"]
    assert result["body"] == "Content goes here."
