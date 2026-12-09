# Notes

- **What broke:**
  1. `normalize_city` looked up `CITY_ALIASES` before lowercasing, so `"Bangalore"` missed `"bangalore"`.
  2. `min_years` returned `nums[-1]` (the upper bound, e.g. `2` in `"0-2 yrs"`) instead of the minimum number.
  3. `dedupe` used raw `company`, `title`, and `city` strings, so case differences and city aliases bypassed deduplication.
- **What changed:**
  - Fixed `normalize_city`, `min_years`, and `dedupe` in `jobfeed/feed.py` without editing `tests/test_feed.py`.
  - Added `search(jobs, city=None, role_contains=None, fresher_only=True)` in `jobfeed/feed.py` (sorted newest first) and `GET /jobs` in `server.py`, plus tests in `tests/test_search_and_api.py`.
- **What we threw away / limits:** Skipped external web frameworks in favor of Python stdlib `http.server` for zero-dependency execution; not deployed to a public host yet.
