from targemly.textutil import clean_ocr_text, join_wrapped_lines, prepare_for_translation


def test_clean_removes_junk_lines():
    raw = "Hello   world\n|_~\n12345\nWelcome, traveler!"
    assert clean_ocr_text(raw) == "Hello world\nWelcome, traveler!"


def test_join_wrapped_lines():
    text = "The dragon has\nawakened from its sleep."
    assert join_wrapped_lines(text) == "The dragon has awakened from its sleep."


def test_prepare_pipeline():
    assert prepare_for_translation("  Press   E\nto interact. ") == "Press E to interact."


def test_empty_input():
    assert prepare_for_translation("") == ""
    assert prepare_for_translation("|||\n---") == ""
