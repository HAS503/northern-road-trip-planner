# Architecture

The Northern Pakistan Road-Trip Planner is organized into three Python modules with one-way dependencies: `data.py` -> `algorithms.py` -> `app.py`.

## File Responsibilities

| File | Layer | What It Does |
| --- | --- | --- |
| `data.py` | Data | Defines the 11 road edges in `roads` and the 10 city coordinates `(lat, lon)` in `coords`. Builds the two-way adjacency dictionary `graph` (`graph[city1][city2] = km`) and provides `remove_roads(graph, blocked)` to return a copied graph without blocked roads. |
| `algorithms.py` | Search | Imports `graph` and `coords` from `data.py`. Implements the Haversine distance heuristic `straight_line_km(city1, city2)`, `build_path(parent, node)`, `path_cost(graph, path)`, and the four search functions `bfs`, `dfs`, `ucs`, and `astar`. Each search returns `(route, order)`. Also provides a CLI demo under `if __name__ == "__main__":`. |
| `app.py` | Presentation (Streamlit UI) | Imports `roads`, `coords`, `graph`, and `remove_roads` from `data.py`, plus `bfs`, `dfs`, `ucs`, `astar`, and `path_cost` from `algorithms.py`. Renders sidebar controls, constructs the working graph `work`, tracks `st.session_state.step`, draws the Matplotlib map via `draw_map(route, explored, current)`, and populates the `Route`, `Watch the search`, and `Compare algorithms` tabs. |
| `.streamlit/config.toml` | Configuration | Sets the dark UI theme (`#0b1d2a` background, `#f4a261` primary accent) and minimal toolbar mode. |
| `requirements.txt` | Dependencies | Lists `streamlit` and `matplotlib`. |

## Module Dependencies and Data Flow

```mermaid
flowchart LR
    D["data.py (roads, coords, graph, remove_roads)"] --> A["algorithms.py (bfs, dfs, ucs, astar, path_cost)"]
    D --> U["app.py (sidebar, draw_map, 3 tabs)"]
    A --> U
```

### Runtime Flow (per Streamlit rerun)

1. **Static data initialization (`data.py`):**
   - `roads` and `coords` are loaded once on import and converted into the symmetric nested dictionary `graph`.
2. **User input & landslide filtering (`app.py` -> `data.py`):**
   - Sidebar widgets collect `start` (`From`), `goal` (`To`), `algorithm_name` (`BFS`, `DFS`, `UCS`, `A*`), and `selected_roads` (`Block roads (landslide)`).
   - `selected_roads` is converted into `(city1, city2)` tuples in `blocked`.
   - `work = remove_roads(graph, blocked)` creates a fresh working graph without mutating `graph`.
   - If `start == goal`, `app.py` displays a warning and stops before running searches.
   - Any change to `(start, goal, algorithm_name, tuple(selected_roads))` resets `st.session_state.step` to `0`.
3. **Route search (`app.py` -> `algorithms.py`):**
   - `searches[algorithm_name]` maps the selected label to `bfs`, `dfs`, `ucs`, or `astar`.
   - Inside `algorithms.py`, `astar` calls `straight_line_km(city, goal)` using `coords` from `data.py`, and all four algorithms use `build_path(parent, city)` to return `(route, order)`.
   - `path_cost(work, route)` sums the edge distances along `route` on the working graph `work`.
4. **Rendering (`app.py`):**
   - **Route tab:** Displays distance (`km`), road count (`len(route) - 1`), cities explored (`len(order)`), route text, and the final map from `draw_map(route, order, None)`.
   - **Watch the search tab:** Slices `order[:step]` via `Start`, `Next`, and `Reset` buttons and passes `(final_route, explored, current)` to `draw_map()`.
   - **Compare algorithms tab:** Loops over all four functions in `searches` on `work` and renders a summary table with `st.table(rows)`.
