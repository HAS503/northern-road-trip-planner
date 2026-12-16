# Northern Pakistan Road-Trip Planner

A small Streamlit web application that finds, animates, and compares routes between 10 cities connected by 11 roads across Northern Pakistan, with support for blocking roads due to landslides.

## Problem Formulation

- **Initial state:** The start city chosen by the user.
- **Goal state:** The destination city chosen by the user.
- **Actions:** Drive along an unblocked road to a neighbouring city.
- **Path cost:** Total distance in kilometres (km).

## Algorithms

- **BFS (Breadth-First Search):** Explores cities layer by layer with a queue (`deque`) to find a route with the fewest roads, without considering km distance.
- **DFS (Depth-First Search):** Follows one branch as far as possible with a stack before backtracking, finding a valid route without guaranteeing fewest roads or shortest km.
- **UCS (Uniform-Cost Search):** Expands the city with the lowest total road distance so far using a min-heap (`heapq`), guaranteeing the shortest route in km.
- **A\* (A-Star Search):** Expands the city with the lowest `g(n) + h(n)` using a min-heap, combining road distance so far with straight-line Haversine distance to the goal to guarantee the shortest route in km.

## How to Run

1. Install the Python dependencies listed in `requirements.txt`:

```bash
pip install -r requirements.txt
```

2. Launch the Streamlit web app:

```bash
streamlit run app.py
```

3. *(Optional)* Run the command-line demo in `algorithms.py` to print the four search results from Islamabad to Hunza:

```bash
python algorithms.py
```

## How Agents and Skills Were Used

This project was built and reviewed using role-based agents governed by `brain/requirements.md` and `brain/agent_rules.md`, with activity recorded in `brain/decisions_log.md`:

- **Agents (`agents/`):**
  - `backend_agent.md` guided the graph data and search implementations in `data.py` and `algorithms.py` (authored by the Copilot agent).
  - `ui_agent.md` guided the Streamlit interface and map rendering in `app.py` (authored by the Copilot agent and refined by the UI agent).
  - `review_agent.md` guided the read-only code review and project documentation (`README.md`, `agents/review_report.md`, `brain/architecture.md`, and `brain/testing_strategy.md`), carried out by Antigravity.
- **Skills (`.agent/skills/`):**
  - `code-review-and-quality` structured the multi-axis review across correctness, readability, architecture, security, and performance, with severity-labeled findings.
  - `documentation` structured the user-facing `README.md`, architecture overview (`brain/architecture.md`), and verification plan (`brain/testing_strategy.md`).
