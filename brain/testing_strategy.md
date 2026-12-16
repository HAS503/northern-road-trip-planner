# Testing Strategy

This strategy covers known-answer algorithm tests, blocked-road (landslide) tests, graph/heuristic checks, and UI smoke tests for the Northern Pakistan Road-Trip Planner.

## 1. Known-Answer Tests (`Islamabad` to `Hunza`)

Run the CLI demo or call each function in `algorithms.py` on the unblocked `graph` from `data.py`:

```bash
python algorithms.py
```

Expected results for `start = "Islamabad"`, `goal = "Hunza"`:

| Algorithm | Expected Route | Total Distance | Roads | Cities Explored |
| --- | --- | --- | --- | --- |
| **BFS** | `Islamabad -> Abbottabad -> Mansehra -> Besham -> Chilas -> Gilgit -> Hunza` | **675 km** | 6 | 9 |
| **DFS** | `Islamabad -> Abbottabad -> Mansehra -> Besham -> Chilas -> Gilgit -> Hunza` | **675 km** | 6 | 8 |
| **UCS** | `Islamabad -> Abbottabad -> Mansehra -> Naran -> Chilas -> Gilgit -> Hunza` | **645 km** | 6 | 9 |
| **A\*** | `Islamabad -> Abbottabad -> Mansehra -> Naran -> Chilas -> Gilgit -> Hunza` | **645 km** | 6 | 9 |

### Why These Answers Differ
- **BFS vs. UCS / A\*:** Both the Besham branch (`120 + 190 = 310 km`) and the Naran branch (`130 + 150 = 280 km`) take 6 roads from Islamabad to Hunza. Because `("Mansehra", "Besham", 120)` appears before `("Mansehra", "Naran", 130)` in `data.roads`, BFS reaches Hunza through Besham first (**675 km**). UCS and A\* evaluate km cost and select the Naran route (**645 km**), saving 30 km.
- **Exact exploration orders observed:**
  - `BFS`: `['Islamabad', 'Murree', 'Abbottabad', 'Mansehra', 'Besham', 'Naran', 'Chilas', 'Gilgit', 'Hunza']`
  - `DFS`: `['Islamabad', 'Murree', 'Abbottabad', 'Mansehra', 'Besham', 'Chilas', 'Gilgit', 'Hunza']`
  - `UCS`: `['Islamabad', 'Murree', 'Abbottabad', 'Mansehra', 'Besham', 'Naran', 'Chilas', 'Gilgit', 'Hunza']`
  - `A*`: `['Islamabad', 'Murree', 'Abbottabad', 'Mansehra', 'Naran', 'Besham', 'Chilas', 'Gilgit', 'Hunza']`

## 2. Blocked-Road (Landslide) Tests

Verify `remove_roads(graph, blocked)` in `data.py` and re-run searches on the returned `work` graph:

1. **Block `Naran - Chilas` (detour exists):**
   - Call `work = remove_roads(graph, [("Naran", "Chilas")])`.
   - **Expected:** `UCS` and `A*` can no longer use Naran and must reroute via Besham (`Islamabad -> Abbottabad -> Mansehra -> Besham -> Chilas -> Gilgit -> Hunza`, **675 km**, 6 roads, 9 cities explored). `BFS` (675 km, 9 explored) and `DFS` (675 km, 8 explored) continue to use Besham.
   - **Non-mutation check:** `graph["Naran"]["Chilas"] == 150` and `graph["Chilas"]["Naran"] == 150` remain intact in the original `graph`.
2. **Block `Chilas - Gilgit` (no route exists):**
   - Call `work = remove_roads(graph, [("Chilas", "Gilgit")])`.
   - **Expected:** For `Islamabad` to `Hunza`, all four algorithms (`bfs`, `dfs`, `ucs`, `astar`) return `route = None` and an `order` containing the 7 reachable cities (`Islamabad`, `Murree`, `Abbottabad`, `Mansehra`, `Besham`, `Naran`, `Chilas`).
   - In `app.py`, the `Route` tab shows `"No route is available."` and `Compare algorithms` shows `"-"` for distance/roads and `"No route"` for every algorithm.

## 3. Graph & Heuristic Invariant Checks

- **Graph size:** `len(coords) == 10`, `len(roads) == 11`, `len(graph) == 10`, and for every `(c1, c2, km)` in `roads`, `graph[c1][c2] == km` and `graph[c2][c1] == km`.
- **A\* heuristic admissibility and consistency:** `straight_line_km(u, v) <= km` holds for all 11 roads, and `straight_line_km(u, goal) <= km + straight_line_km(v, goal)` holds for all 10 goal cities and all 11 roads.

## 4. Streamlit UI Manual Smoke Checks

Launch `streamlit run app.py` and verify:
- **Same-city guard:** Setting `From` and `To` to the same city shows `"Choose two different cities."` without crashing.
- **Map color coding:** Blocked roads render as dashed red lines; the chosen route renders as a thick orange line.
- **Watch controls:** `Next` increments `Explored so far` one city at a time, `Reset` returns to step `0`, and changing any sidebar dropdown/multiselect resets `step` to `0`. *(Note: `Start` currently has a known duplicate-map rendering bug documented in `agents/review_report.md`.)*
