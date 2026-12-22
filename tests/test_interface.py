import pytest
from app.store import ROOT

AppTest=pytest.importorskip("streamlit.testing.v1").AppTest


@pytest.fixture
def ui(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY",raising=False)
    app=AppTest.from_file(str(ROOT/"streamlit_app.py"),default_timeout=15).run()
    assert not app.error and not app.exception
    return app


def test_analytics_and_suggestions(ui):
    assert len(ui.metric)==4
    for option in ui.selectbox[0].options:
        ui.selectbox[0].select(option).run()
        assert not ui.error and not ui.exception and ui.dataframe and not ui.warning,option
    ui.text_input[0].input("Delete all actions")
    ui.button[0].click().run()
    assert ui.warning and not ui.dataframe


def test_retrieval(ui):
    ui.radio[0].set_value("Knowledge assistant").run()
    for option in ui.selectbox[0].options:
        ui.selectbox[0].select(option).run()
        assert ui.expander and not ui.error and not ui.exception and not ui.warning
    assert not any("live selection" in b.label for b in ui.button)


def test_meeting_draft(ui):
    ui.radio[0].set_value("Meeting intelligence").run()
    ui.button[0].click().run()
    assert not ui.error and not ui.exception
    assert ui.get("download_button")[0].disabled
    ui.radio[1].set_value("Paste").run()
    ui.text_area[0].input("Question: Who will review this?")
    ui.button[0].click().run()
    assert not ui.get("download_button") and ui.info


def test_weekly(ui):
    ui.radio[0].set_value("Weekly reporting").run()
    assert not ui.get("download_button")
    ui.button[0].click().run()
    assert len(ui.get("download_button"))==2 and ui.success and not ui.exception and not ui.error


def test_meeting_review_required_again_after_edit(ui):
    ui.radio[0].set_value("Meeting intelligence").run()
    ui.button[0].click().run()
    assert len(ui.checkbox)==3
    for box in ui.checkbox:
        box.check()
    ui.run()
    assert not ui.get("download_button")[0].disabled
    ui.text_input[1].input("Engineer C").run()
    assert ui.get("download_button")[0].disabled and not ui.checkbox[0].value
