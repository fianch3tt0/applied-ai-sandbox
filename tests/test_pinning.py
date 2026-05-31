import pytest


def _seed(app, n=2):
    app.notes.clear()
    for i in range(n):
        app.notes.append({"title": f"Note {i}", "body": f"Body {i}", "pinned": False})


def test_pin_sets_pinned_true(client, app):
    _seed(app)
    client.post("/notes/0/pin")
    assert app.notes[0]["pinned"] is True


def test_pin_toggles_back_to_false(client, app):
    _seed(app)
    client.post("/notes/0/pin")
    client.post("/notes/0/pin")
    assert app.notes[0]["pinned"] is False


def test_pin_redirects_to_home(client, app):
    _seed(app)
    r = client.post("/notes/0/pin")
    assert r.status_code in (302, 303)


def test_pinned_note_appears_first_in_html(client, app):
    _seed(app)
    # Pin Note 1 (second note); it should float above Note 0
    client.post("/notes/1/pin")
    r = client.get("/")
    body = r.data.decode()
    assert body.index("Note 1") < body.index("Note 0")


def test_out_of_bounds_does_not_crash(client, app):
    _seed(app)
    r = client.post("/notes/999/pin")
    assert r.status_code in (302, 303)
