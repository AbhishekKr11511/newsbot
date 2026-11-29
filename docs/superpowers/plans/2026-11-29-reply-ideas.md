# Reply Ideas (v1.5) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Each pick gets a ready-to-use reply and X search links ("Big accounts", "Top posts") shown on the page.

**Architecture:** Haiku returns `reply_idea {text, x_search}` per pick; `newsbot/replies.py` turns it into `{text, accounts_url, top_url}` using the category's `reply_accounts` from `topics.yaml`; `checks.check_reply` adds flags; the page renders it.

**Tech Stack:** Python 3.12, pydantic, vanilla JS.

**Spec:** `docs/superpowers/specs/2026-11-17-news-curation-bot-design.md`, section "v1.5 change: reply ideas".

## Global Constraints

- Reply text max 200 chars; flags `reply_too_long`, `reply_hashtag`, `reply_link`.
- Handles match `^[A-Za-z0-9_]{1,15}$` after stripping a leading `@`; otherwise `ConfigError`.
- Links: `https://x.com/search?q=` + `quote_plus(q)` + `&f=top`. Big accounts: `q = f"{x_search} (from:A OR from:B)"`; Top posts: `q = x_search`. No accounts → `accounts_url: None`. `x_search` empty or > 80 chars → both URLs `None`. Empty text → `reply_idea: None`.
- Page: `textContent` + `safeHref` only.

## Review Focus

1. **Old picks without `reply_idea`** render with no error. Task 2 sample data includes one.
2. **Haiku puts a URL or @handle in `x_search`** (e.g. `from:IGN` already inside): still a valid search link, no crash. Task 1 `test_reply_links_quote_specials`.
3. **A category with no `reply_accounts`**: only "Top posts" shown. Task 1 `test_reply_no_accounts`.
4. **A reply with a line break or emoji** counts characters like X does (Python `len`). Task 1 `test_check_reply`.
5. **A mistyped handle in topics.yaml** (`@Pirat Nation`): clear ConfigError naming it. Task 1 `test_bad_reply_account`.

---

### Task 1: Config, schema, links, flags

**Files:** Modify `newsbot/config.py`, `newsbot/curate.py`, `newsbot/checks.py`, `newsbot/run.py`, `prompts/curator.md`, `topics.yaml`; create `newsbot/replies.py`; tests in `tests/test_config.py`, `tests/test_checks.py`, `tests/test_claude_code.py`, `tests/test_curate.py`, `tests/test_run.py`, new `tests/test_replies.py`.

**Interfaces:**
- Produces: `Category.reply_accounts: tuple[str, ...] = ()`; pydantic `ReplyIdea(text: str, x_search: str)`, `Pick.reply_idea: ReplyIdea` (required); `replies.reply_idea(raw: dict | None, accounts: Sequence[str]) -> dict | None`; `checks.check_reply(text: str) -> list[str]`; `curate_all` pick dicts gain `reply_idea`, and `check_reply` flags join `flags`; `_print_summary` prints `    reply: <text>`.

- [ ] Failing tests: `test_load_reply_accounts` (`@Dexerto` → `"Dexerto"`; missing key → `()`), `test_bad_reply_account` (`"Pirat Nation"` → ConfigError mentioning it), `test_real_topics_have_reply_accounts` (gaming includes `Pirat_Nation`), `test_reply_links` (`{"text":" Rockstar hasn't commented. ","x_search":"GTA 6 review bomb"}`, accounts `["IGN","Dexerto"]` → text stripped; `top_url == "https://x.com/search?q=GTA+6+review+bomb&f=top"`; `accounts_url == "https://x.com/search?q=GTA+6+review+bomb+%28from%3AIGN+OR+from%3ADexerto%29&f=top"`), `test_reply_no_accounts`, `test_reply_bad_search` (empty / 81 chars → both URLs None, text kept), `test_reply_empty_text_is_none`, `test_reply_links_quote_specials` (`"from:IGN #GTA6 & more"` → URL contains no raw space, `#` or `&` inside the q value), `test_check_reply` (201 chars → `reply_too_long`; 200 chars incl. `\n` → no flag; `#x` → `reply_hashtag`; `https://a.b` → `reply_link`), `test_cli_schema_has_reply_idea`, `test_pick_has_reply_idea` (run with FakeClient extra; saved pick has `reply_idea` with urls), `test_old_fake_pick_without_reply_idea` (→ `None`), `test_summary_prints_reply`.
- [ ] Update fixtures that build full picks (test_curate, test_claude_code) with `reply_idea`.
- [ ] Implement; prompt gets a "## Reply idea" section (reply rules from the spec; `x_search` 2–5 plain keywords, no `from:`/hashtags). topics.yaml gets the spec's starting lists.
- [ ] `pytest -q` green. Commit `feat: reply idea and X search links per pick`.

### Task 2: Page

**Files:** Modify `site/app.js`, `site/style.css`, `scripts/sample_data.py`.

- [ ] `replyBlock(pick)`: when `pick.reply_idea?.text`, a `div.reply` with "Reply idea:" label, the text, a Copy button (copies the text), and "Find it on X:" with "Big accounts" (if `accounts_url`) and "Top posts" (if `top_url`) links (`target=_blank rel="noopener noreferrer"`, `safeHref`). Inserted after the post's Copy row, before the reason line.
- [ ] Sample data: one pick with a reply idea with both links, one with only `top_url`, old picks without it. Screenshot desktop + 375 px; `node --check site/app.js`; no new `innerHTML`.
- [ ] Restore `site/data`; commit `feat: reply ideas on the page`.

### Task 3: Live check, docs

- [ ] `python -m newsbot --dry-run --no-images`: every pick prints a `reply:` line, flags sensible.
- [ ] README (reply ideas, editing `reply_accounts`), CLAUDE.md (layout line for `replies.py`), PROGRESS.md (v1.5, log). Commit `docs: reply ideas`.
- [ ] Final review by a fresh reviewer; then merge/push only with the owner's OK.
