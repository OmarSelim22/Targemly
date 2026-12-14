from targemly.watcher import ChangeDetector, similarity, text_fingerprint


def test_similarity():
    assert similarity("hello world", "hello world") == 1.0
    assert similarity("hello world", "goodbye moon") == 0.0
    assert 0.5 < similarity("the dragon awakens now",
                            "the dragon awakens") < 1.0


def test_fingerprint_ignores_case_and_spacing():
    assert text_fingerprint("Hello   World") == text_fingerprint("hello world")


def test_detector_ignores_noise_and_repeats():
    d = ChangeDetector(debounce_ms=0, min_chars=3)
    assert d.feed("ab", now=0) is None
    assert d.feed("Hello traveler", now=0) == "Hello traveler"
    assert d.feed("Hello traveler", now=1) is None
    # OCR jitter on the same line does not retranslate
    assert d.feed("Hello traveler!", now=2) is None


def test_detector_debounce_waits_for_stable_text():
    d = ChangeDetector(debounce_ms=450, min_chars=3)
    assert d.feed("The dragon has", now=0.0) is None
    # text still typing -> resets the stability timer
    assert d.feed("The dragon has awakened", now=0.3) is None
    assert d.feed("The dragon has awakened", now=0.5) is None
    assert d.feed("The dragon has awakened", now=0.8) == \
        "The dragon has awakened"
    # and it does not fire again for the same line
    assert d.feed("The dragon has awakened", now=2.0) is None


def test_detector_empty_box_resets_pending():
    d = ChangeDetector(debounce_ms=450, min_chars=3)
    assert d.feed("A new quest begins", now=0.0) is None
    assert d.feed("", now=0.2) is None
    assert d.feed("A new quest begins", now=0.4) is None
    assert d.feed("A new quest begins", now=0.9) == "A new quest begins"
