from targemly.history import HistoryStore


def test_add_list_newest_first_and_dedupe(tmp_path):
    store = HistoryStore(tmp_path / "history.json", limit=10)
    store.add("Hello", "مرحبا")
    store.add("Hello", "مرحبا")  # exact repeat of latest is skipped
    store.add("Goodbye", "وداعا")
    entries = store.list()
    assert [e.original for e in entries] == ["Goodbye", "Hello"]
    assert len(store) == 2


def test_history_persists_and_searches(tmp_path):
    path = tmp_path / "history.json"
    HistoryStore(path).add("The dragon awakens", "التنين يستيقظ")
    reopened = HistoryStore(path)
    assert len(reopened) == 1
    assert reopened.list("dragon")[0].translated == "التنين يستيقظ"
    assert reopened.list("تنين")[0].original == "The dragon awakens"
    assert reopened.list("nothing") == []


def test_history_limit_and_clear(tmp_path):
    store = HistoryStore(tmp_path / "h.json", limit=2)
    for i in range(4):
        store.add(f"line {i}", f"سطر {i}")
    assert [e.original for e in store.list()] == ["line 3", "line 2"]
    store.clear()
    assert len(store) == 0
    assert HistoryStore(tmp_path / "h.json").list() == []


def test_empty_entries_ignored(tmp_path):
    store = HistoryStore(tmp_path / "h.json")
    assert store.add("", "x") is None
    assert store.add("x", "  ") is None
    assert len(store) == 0
