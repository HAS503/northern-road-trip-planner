# Code Review Report

- **Reviewer:** Antigravity (`agents/review_agent.md`)
- **Date:** 17 Dec, 2026
- **Scope:** Read-only review of `data.py`, `algorithms.py`, and `app.py` against `brain/requirements.md`, `brain/agent_rules.md`, `agents/backend_agent.md`, and `agents/ui_agent.md`, following `.agent/skills/code-review-and-quality/SKILL.md`.
- **No `.py` files were modified.**

## 1. What Was Checked

### Files Read
- `brain/requirements.md`, `brain/agent_rules.md`, `brain/decisions_log.md`
- `agents/backend_agent.md`, `agents/ui_agent.md`, `agents/review_agent.md`
- `data.py` (50 lines), `algorithms.py` (169 lines), `app.py` (184 lines)

### Verification Commands Run
1. `python -m py_compile data.py algorithms.py app.py` — exited `0` (all three files compile cleanly).
2. `python algorithms.py` — exited `0`, printing:
   - `bfs: Islamabad -> Abbottabad -> Mansehra -> Besham -> Chilas -> Gilgit -> Hunza — 675 km`
   - `dfs: Islamabad -> Abbottabad -> Mansehra -> Besham -> Chilas -> Gilgit -> Hunza — 675 km`
   - `ucs: Islamabad -> Abbottabad -> Mansehra -> Naran -> Chilas -> Gilgit -> Hunza — 645 km`
   - `astar: Islamabad -> Abbottabad -> Mansehra -> Naran -> Chilas -> Gilgit -> Hunza — 645 km`
3. Read-only Python verification script checking graph counts (`10` cities, `11` roads), heuristic admissibility (`straight_line_km(u, v) <= km` for all 11 roads) and consistency (`h(u, goal) <= km + h(v, goal)` across all 10 goals and 11 roads: `True`), and blocked-road behavior (`Naran - Chilas` and `Chilas - Gilgit`).
4. Note on UI verification: `app.py` was reviewed by static code inspection; an interactive Streamlit browser session was not launched.

## 2. Requirements & Agent Rules Compliance

| Check | Requirement / Rule | Status | Notes |
| --- | --- | --- | --- |
| 10 cities and 11 roads | `requirements.md` Must have #1 | Pass | `coords` has 10 cities, `roads` has 11 edges, `graph` has 10 nodes. |
| Start, goal, algorithm dropdowns | `requirements.md` Must have #2 | Pass | `app.py:17-19` provides `From`, `To`, `Algorithm`. |
| Route, total km, roads, cities explored | `requirements.md` Must have #3 | Pass | `app.py:128-132` shows metrics and route text. |
| Watch the search (Start, Next, Reset) | `requirements.md` Must have #4 | Partial (Bug) | Buttons exist (`app.py:141-156`), but `Start` renders duplicate maps (see Finding #1). |
| Compare all 4 algorithms table | `requirements.md` Must have #5 | Pass | `app.py:167-184` renders a comparison table across all 4 searches. |
| Block a road (landslide) and re-search | `requirements.md` Must have #6 | Pass | `app.py:20-27` + `data.py:42-50` `remove_roads()`. |
| Excluded features ("Will NOT build") | `requirements.md` Will NOT build | Pass | No stopovers, fuel cost, day plans, accounts, or databases added. |
| Python only, 3 `.py` files | `requirements.md` Code limits | Pass | Only `data.py`, `algorithms.py`, `app.py` exist. |
| **Under 300 lines in total** | `requirements.md` Code limits | **Fail** | **403 lines total** (`data.py` 50 + `algorithms.py` 169 + `app.py` 184), 103 lines over limit. |
| `app.py` under 150 lines | `agents/ui_agent.md` | **Fail** | `app.py` is **184 lines** (34 lines over limit). |
| Plain functions, no classes | `agent_rules.md` Rule 2 | Pass | Plain functions and module-level dicts/lists only. |
| Comment above every block explaining why | `agent_rules.md` Rule 3 | **Fail** | Several blocks in `app.py` lack `#` why-comments (lines 7-9, 22-30, 40-41, 119-121). |
| City/road data from `data.py` only | `agent_rules.md` Rule 5 | **Partial** | `app.py:51-75` duplicates all 10 city names and 11 road tuples in `city_offsets` and `road_offsets`. |

## 3. Five-Axis Review Findings

### Correctness & Requirements

1. **Required (Bug) — Duplicate maps rendered when clicking `Start` in `Watch the search` (`app.py:142-164`):**
   - `if button1.button("Start"):` writes frames into `player = st.empty()` (`app.py:143-152`). Immediately afterward, lines `157-164` always execute and draw a second `"Explored so far:"` line and map below `player`, while `player` itself is never cleared. During and at the end of playback, two identical maps appear stacked in the tab. Also, `time.sleep(0.7)` blocks the Streamlit script thread for ~6 seconds while animating.
   - **Remedy:** Render the static view inside the same `player` placeholder (or render `st.empty()` once before the `if button1.button("Start"):` branch and update that single placeholder in both animated and stepped modes).

2. **Required (Breaks `requirements.md`) — Total line count exceeds 300 lines (`data.py`, `algorithms.py`, `app.py`):**
   - The three files total **403 lines** (`50 + 169 + 184`), violating `brain/requirements.md` (`Under 300 lines in total`) and `agents/ui_agent.md` (`app.py` under 150 lines).
   - **Remedy:** Trim redundant blank lines/multi-line formatting, remove the `css` override block (`app.py:8-9`) if unnecessary with `.streamlit/config.toml`, simplify `draw_map()` offset tables or share defaults, and condense docstrings/demo formatting in `algorithms.py` while keeping beginner readability and why-comments.

3. **Required (Brittle Coupling / Rule 5) — Hard-coded city and road offset tables in `draw_map()` (`app.py:51-75, 91, 108`):**
   - `road_offsets[(city1, city2)]` and `city_offsets[city]` use direct `[]` indexing on hard-coded keys copied from `data.py`. If a road in `data.py` is added, renamed, or reversed to `(city2, city1)`, `app.py` crashes with `KeyError`.
   - **Remedy:** Use `.get((city1, city2)) or road_offsets.get((city2, city1), (0, 10))` and `city_offsets.get(city, (8, 8, "left", "bottom"))` as safe fallbacks (or store label offsets alongside coordinates if allowed).

4. **Consider — `Watch the search` hides exploration when `route is None` (`app.py:138-139`):**
   - When a landslide disconnects the destination (for example, blocking `Chilas - Gilgit` on `Islamabad -> Hunza`), `route` is `None`, yet `order` still contains the 7 explored cities. Hiding the controls and map prevents the user from watching why the search failed.
   - **Remedy:** Keep the `Start` / `Next` / `Reset` controls and map visible when `route is None`, showing an info/error banner alongside the explored cities.

5. **Consider — `dfs()` marks `visited` on push rather than on pop (`algorithms.py:75-94`):**
   - Marking `visited.add(neighbour)` when pushing onto `stack` means `"Islamabad"` marks `"Abbottabad"` visited before `"Murree"` is popped. When `"Murree"` is popped, its link to `"Abbottabad"` is skipped, so `"Murree"` appears in `order` (`['Islamabad', 'Murree', 'Abbottabad', ...]`) even though the final route skips `"Murree"` (`Islamabad -> Abbottabad -> ...`).
   - **Remedy:** Document this clearly for beginners (or track `(city, parent)` on the stack and mark `visited` on pop if true deep-branch exploration from `"Murree"` is desired).

6. **Consider — Exact float equality checks in `ucs()` and `astar()` (`algorithms.py:111, 140`):**
   - `if cost != best_cost[city]:` and `if priority != best_cost[city] + straight_line_km(city, goal):` compare floats using `!=` to skip stale heap entries. While consistent in Python on this graph, exact float `!=` is fragile in general; `city in explored` already filters expanded nodes when the heuristic is consistent, and `>` (`cost > best_cost[city]`) is safer than `!=`.

7. **Consider — Unclamped `math.sqrt(a)` in `straight_line_km()` (`algorithms.py:24`):**
   - `math.asin(math.sqrt(a))` works cleanly for all Northern Pakistan coordinates (`h <= road_km` on every road and consistent for every goal), but `min(1.0, math.sqrt(a))` avoids floating-point domain errors on near-antipodal coordinates in general Haversine helpers.

8. **Consider — Missing map legend and current-city highlight on first/last step (`app.py:97-106`):**
   - `start` (`"green"`) and `goal` (`"red"`) take priority over `current` (`"yellow"`), so step 1 (`start`) and the final step (`goal`) do not turn yellow. In addition, the UI has no legend explaining the city and road colors (`green`, `red`, `yellow`, `lightblue`, `darkblue`, `orange`, dashed `red`).

### Readability, Architecture, Security, and Performance

- **Required (Rule 3) — Missing `#` why-comments in `app.py`:** `app.py:7-9` (page config and CSS), `app.py:22-30` (building `blocked`, `work`, and same-city check), `app.py:40-41` (`searches` dict), and `app.py:119-121` (`st.tabs`) have no block comments explaining why they exist.
- **Nit — Implicit cross-tab variable dependency (`app.py:124, 138`):** `watch_tab` reads `route` and `order` assigned inside `with route_tab:`. Computing `route, order = chosen_search(work, start, goal)` once before `st.tabs(...)` makes the data flow clearer.
- **Nit — Duplicate search execution (`app.py:124, 170`):** `compare_tab` re-runs the algorithm already run for `route_tab`; harmless for a 10-city graph, but worth noting.
- **FYI — Architecture & Dependencies:** Module boundaries are clean (`data.py` -> `algorithms.py` -> `app.py` with no circular imports, and no `app.py` dependencies in `data.py`/`algorithms.py`).
- **FYI — Security:** `st.markdown(css, unsafe_allow_html=True)` (`app.py:9`) uses a static constant string with no user input, so there is no injection/XSS risk; however, `.streamlit/config.toml` already sets `toolbarMode = 'minimal'`, and hiding `[data-testid='stMainMenu']` / `[data-testid='stAppDeployButton']` relies on Streamlit internal DOM attributes.
- **FYI — Performance:** With 10 cities and 11 roads, all four algorithms complete in sub-millisecond time.

## 4. Lines a Beginner Would Find Hard to Understand

| File & Lines | Code Pattern | Why It Is Hard for a Beginner |
| --- | --- | --- |
| `data.py:43-46` | `{city: neighbours.copy() for city, neighbours in graph.items()}` | Combines a nested dictionary comprehension with shallow `.copy()` on inner dicts. |
| `data.py:48-49` | `copied_graph.get(city1, {}).pop(city2, None)` | Chains `.get(..., {})` with two-argument `.pop(..., None)` in one expression. |
| `algorithms.py:21-24` | `a = math.sin(...) ** 2 + ...; 2 * 6371 * math.asin(math.sqrt(a))` | Haversine trigonometry with unexplained constants (`6371`, intermediate `a`). |
| `algorithms.py:89` | `for neighbour in reversed(neighbours):` | Non-obvious why reversing neighbours makes a LIFO stack visit roads in original order. |
| `algorithms.py:109-112, 138-141` | `if city in explored: continue` + `if priority != ...: continue` | Stale priority-queue entry pattern needed because Python's `heapq` has no `decrease-key`. |
| `algorithms.py:119, 149` | `best_cost.get(neighbour, math.inf)` | Uses `math.inf` as a sentinel fallback in `.get()`. |
| `app.py:8-9` | `css = "<style>#MainMenu ... [data-testid=...] ...</style>"` + `unsafe_allow_html=True` | Raw HTML/CSS selectors and `!important` inside Python, with no comment explaining why. |
| `app.py:22-26` | `[(c1, c2) for c1, c2, km in roads if f"{c1} - {c2}" in selected_roads]` | List comprehension with 3-tuple unpacking and formatted string matching. |
| `app.py:32-39` | `setting = (start, goal, algorithm_name, tuple(selected_roads))` in `st.session_state` | Requires understanding Streamlit's full-script rerun model and why `selected_roads` is cast to a `tuple`. |
| `app.py:49` | `{(route[i], route[i + 1]) for i in range(len(route) - 1)}` | Set comprehension indexing adjacent elements `i` and `i + 1`. |
| `app.py:77-78` | `lon1, lat1 = coords[city1][1], coords[city1][0]` | Swaps `(lat, lon)` into `(x=lon, y=lat)` for Matplotlib without an explanatory comment. |
| `app.py:89-95, 108-115` | `ax.annotate(..., xytext=..., textcoords="offset points", bbox={...})` | Matplotlib annotation coordinate modes and nested styling dictionary. |
| `app.py:143-152` | `player = st.empty()` / `box = player.container()` | Streamlit placeholder + container replacement inside a `time.sleep(0.7)` loop. |

## 5. Verdict

**Request changes** before calling the codebase spec-compliant:
1. Reduce total Python lines from **403** to **under 300** (`brain/requirements.md`, and `app.py` under 150 per `agents/ui_agent.md`).
2. Fix the duplicate-map bug in `Watch the search` when clicking **Start** (`app.py:142-164`).
3. Add missing `#` why-comments above unmarked blocks in `app.py` (`brain/agent_rules.md` Rule 3) and add safe `.get()` fallbacks for `city_offsets` / `road_offsets` (`app.py:51-75`).
