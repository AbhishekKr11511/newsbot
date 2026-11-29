from newsbot.checks import check_reply
from newsbot.replies import reply_idea


def test_reply_links():
    r = reply_idea({"text": " Rockstar hasn't commented. ", "x_search": "GTA 6 review bomb"}, ["IGN", "Dexerto"])
    assert r["text"] == "Rockstar hasn't commented."
    assert r["top_url"] == "https://x.com/search?q=GTA+6+review+bomb&f=top"
    assert r["accounts_url"] == ("https://x.com/search?q=GTA+6+review+%28from%3AIGN+OR+from%3ADexerto%29&f=top")


def test_reply_no_accounts():
    r = reply_idea({"text": "t", "x_search": "Outlook outage"}, [])
    assert r["accounts_url"] is None and r["top_url"].endswith("q=Outlook+outage&f=top")


def test_reply_bad_search():
    for search in ("", "  ", "a" * 81):
        r = reply_idea({"text": "keep me", "x_search": search}, ["IGN"])
        assert r == {"text": "keep me", "accounts_url": None, "top_url": None}


def test_reply_empty_text_is_none():
    assert reply_idea({"text": "  ", "x_search": "x"}, ["IGN"]) is None
    assert reply_idea(None, ["IGN"]) is None
    assert reply_idea("junk", ["IGN"]) is None


def test_reply_links_quote_specials():
    r = reply_idea({"text": "t", "x_search": "from:IGN #GTA6 & more"}, ["IGN"])
    q = r["top_url"].split("q=", 1)[1].rsplit("&f=top", 1)[0]
    assert " " not in q and "#" not in q and "&" not in q


def test_check_reply():
    assert check_reply("a" * 201) == ["reply_too_long"]
    assert check_reply("a" * 199 + "\n") == []
    assert check_reply("so true #x") == ["reply_hashtag"]
    assert check_reply("see https://a.b") == ["reply_link"]
    assert check_reply("") == []


def test_accounts_search_uses_first_three_keywords():
    # big accounts rarely use every keyword; X requires all of them, so keep the accounts search short
    r = reply_idea({"text": "t", "x_search": "Xbox Game Pass price rise backlash"}, ["IGN"])
    assert r["accounts_url"] == "https://x.com/search?q=Xbox+Game+Pass+%28from%3AIGN%29&f=top"
    assert r["top_url"] == "https://x.com/search?q=Xbox+Game+Pass+price+rise+backlash&f=top"


def test_check_reply_counts_inner_newline_and_emoji():
    assert check_reply("a" * 98 + "\n" + "b" * 100) == []          # 199 chars incl. line break
    assert check_reply("a" * 199 + "😀") == []                       # 200 code points
    assert check_reply("a" * 200 + "😀") == ["reply_too_long"]
