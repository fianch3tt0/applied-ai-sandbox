"""Tests for the tags feature."""


# ---------------------------------------------------------------------------
# Step 1 – data model: tags key is stored on every note
# ---------------------------------------------------------------------------

def test_note_always_has_tags_key(client, app):
    app.notes.clear()
    client.post("/notes/new", data={"title": "T", "body": "B"})
    assert "tags" in app.notes[0]
    assert isinstance(app.notes[0]["tags"], list)


def test_no_tags_gives_empty_list(client, app):
    app.notes.clear()
    client.post("/notes/new", data={"title": "T", "body": "B"})
    assert app.notes[0]["tags"] == []


def test_custom_tags_stored(client, app):
    app.notes.clear()
    client.post("/notes/new", data={"title": "T", "body": "B", "custom_tags": "coding, python"})
    assert app.notes[0]["tags"] == ["coding", "python"]


# ---------------------------------------------------------------------------
# Step 2 – predefined tags via checkboxes and mixed combinations
# ---------------------------------------------------------------------------

def test_predefined_tag_work(client, app):
    app.notes.clear()
    client.post("/notes/new", data={"title": "T", "body": "B", "tags": "work"})
    assert "work" in app.notes[0]["tags"]


def test_predefined_tag_personal(client, app):
    app.notes.clear()
    client.post("/notes/new", data={"title": "T", "body": "B", "tags": "personal"})
    assert "personal" in app.notes[0]["tags"]


def test_mixed_predefined_and_custom(client, app):
    app.notes.clear()
    client.post(
        "/notes/new",
        data={"title": "T", "body": "B", "tags": ["work", "personal"], "custom_tags": "family"},
    )
    note_tags = app.notes[0]["tags"]
    assert "work" in note_tags
    assert "personal" in note_tags
    assert "family" in note_tags


def test_duplicate_tags_deduplicated(client, app):
    app.notes.clear()
    client.post(
        "/notes/new",
        data={"title": "T", "body": "B", "tags": "work", "custom_tags": "work"},
    )
    assert app.notes[0]["tags"].count("work") == 1


# ---------------------------------------------------------------------------
# Step 4 – tags appear in the home page HTML next to the note title
# ---------------------------------------------------------------------------

def test_tags_visible_on_home(client, app):
    app.notes.clear()
    client.post("/notes/new", data={"title": "My Note", "body": "B", "custom_tags": "urgent"})
    r = client.get("/")
    assert b"urgent" in r.data


def test_predefined_tags_visible_on_home(client, app):
    app.notes.clear()
    client.post("/notes/new", data={"title": "Work Note", "body": "B", "tags": "work"})
    r = client.get("/")
    assert b"work" in r.data
