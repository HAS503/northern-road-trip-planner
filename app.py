import streamlit as st
import matplotlib.pyplot as plt
import time

from data import roads, coords, graph, remove_roads
from algorithms import bfs, dfs, ucs, astar, path_cost
st.set_page_config(page_title="Northern Pakistan Road-Trip Planner", layout="wide", initial_sidebar_state="expanded")
css = "<style>#MainMenu {display: none !important;} [data-testid='stMainMenu'] {display: none !important;} [data-testid='stAppDeployButton'] {display: none !important;} footer {display: none !important;}</style>"
st.markdown(css, unsafe_allow_html=True)
# This title and short introduction explain the planner to the user.
st.title("Northern Pakistan Road-Trip Planner")
st.write("Find and compare routes across Northern Pakistan.")
# These controls let the user choose a trip and block a landslide road.
city_names = list(coords)
road_labels = [f"{city1} - {city2}" for city1, city2, km in roads]
with st.sidebar:
    start = st.selectbox("From", city_names, index=city_names.index("Islamabad"))
    goal = st.selectbox("To", city_names, index=city_names.index("Hunza"))
    algorithm_name = st.selectbox("Algorithm", ["BFS", "DFS", "UCS", "A*"])
    selected_roads = st.multiselect("Block roads (landslide)", road_labels)

blocked = [
    (city1, city2)
    for city1, city2, km in roads
    if f"{city1} - {city2}" in selected_roads
]
work = remove_roads(graph, blocked)
if start == goal:
    st.warning("Choose two different cities.")
    st.stop()
# Sidebar changes reset the watch step so old exploration data is not reused.
setting = (start, goal, algorithm_name, tuple(selected_roads))
if "setting" not in st.session_state:
    st.session_state.setting = setting
if st.session_state.setting != setting:
    st.session_state.setting = setting
    st.session_state.step = 0
if "step" not in st.session_state:
    st.session_state.step = 0
searches = {"BFS": bfs, "DFS": dfs, "UCS": ucs, "A*": astar}
chosen_search = searches[algorithm_name]
# This map shows roads, cities, explored areas, and the chosen route.
def draw_map(route, explored, current):
    fig, ax = plt.subplots(figsize=(9, 6))
    fig.patch.set_facecolor("#0b1d2a")
    ax.set_facecolor("#0b1d2a")
    route_pairs = set()
    if route:
        route_pairs = {(route[i], route[i + 1]) for i in range(len(route) - 1)}
    blocked_pairs = set(blocked)
    city_offsets = {
        "Islamabad": (32, 8, "left", "center"),
        "Murree": (40, 40, "left", "bottom"),
        "Abbottabad": (9, 0, "left", "center"),
        "Mansehra": (-9, 0, "right", "center"),
        "Besham": (10, 8, "left", "bottom"),
        "Naran": (10, 8, "left", "bottom"),
        "Chilas": (-12, 9, "right", "bottom"),
        "Gilgit": (10, 0, "left", "center"),
        "Hunza": (12, -10, "left", "top"),
        "Skardu": (-12, -9, "right", "top"),
    }
    road_offsets = {
        ("Islamabad", "Murree"): (0, 11),
        ("Islamabad", "Abbottabad"): (-12, 7),
        ("Murree", "Abbottabad"): (12, 0),
        ("Abbottabad", "Mansehra"): (24, 18),
        ("Mansehra", "Besham"): (0, 12),
        ("Mansehra", "Naran"): (0, -12),
        ("Besham", "Chilas"): (0, 12),
        ("Naran", "Chilas"): (12, 0),
        ("Chilas", "Gilgit"): (0, 12),
        ("Gilgit", "Hunza"): (0, 12),
        ("Gilgit", "Skardu"): (0, -12),
    }
    for city1, city2, km in roads:
        lon1, lat1 = coords[city1][1], coords[city1][0]
        lon2, lat2 = coords[city2][1], coords[city2][0]
        pair = (city1, city2)
        reverse_pair = (city2, city1)
        if pair in blocked_pairs or reverse_pair in blocked_pairs:
            color, style, width = "red", "--", 1.5
        elif pair in route_pairs or reverse_pair in route_pairs:
            color, style, width = "orange", "-", 4
        else:
            color, style, width = "grey", "-", 1
        ax.plot([lon1, lon2], [lat1, lat2], color=color,
                linestyle=style, linewidth=width)
        ax.annotate(
            str(km), xy=((lon1 + lon2) / 2, (lat1 + lat2) / 2),
            xytext=road_offsets[(city1, city2)], textcoords="offset points",
            color="white", fontsize=9, ha="center", va="center",
            bbox={"facecolor": "#0b1d2a", "alpha": 0.85,
                  "edgecolor": "none", "pad": 1},
        )
    for city, (lat, lon) in coords.items():
        if city == start:
            color = "green"
        elif city == goal:
            color = "red"
        elif city == current:
            color = "yellow"
        elif city in explored:
            color = "lightblue"
        else:
            color = "darkblue"
        ax.scatter(lon, lat, s=90, color=color, zorder=3)
        dx, dy, ha, va = city_offsets[city]
        ax.annotate(
            city, xy=(lon, lat), xytext=(dx, dy),
            textcoords="offset points", color="white", fontsize=12,
            ha=ha, va=va,
            bbox={"facecolor": "#0b1d2a", "alpha": 0.85,
                  "edgecolor": "none", "pad": 1.2},
        )
    ax.axis("off")
    return fig

route_tab, watch_tab, compare_tab = st.tabs(
    ["Route", "Watch the search", "Compare algorithms"]
)
# The route tab runs the chosen search and draws its final route.
with route_tab:
    route, order = chosen_search(work, start, goal)
    if route is None:
        st.error("No route is available.")
    else:
        col1, col2, col3 = st.columns(3)
        col1.metric("Distance in km", f"{path_cost(work, route):.0f}")
        col2.metric("Roads", len(route) - 1)
        col3.metric("Cities explored", len(order))
        st.write(" -> ".join(route))
        fig = draw_map(route, order, None)
        st.pyplot(fig)
        plt.close(fig)
# The watch tab lets the user move through or play the exploration order.
with watch_tab:
    if route is None:
        st.error("No route is available.")
    else:
        button1, button2, button3 = st.columns(3)
        if button1.button("Start"):
            player = st.empty()
            for step in range(1, len(order) + 1):
                st.session_state.step = step
                box = player.container()
                box.write("Explored so far: " + ", ".join(order[:step]))
                fig = draw_map(route if step == len(order) else None,
                               order[:step], order[step - 1])
                box.pyplot(fig)
                plt.close(fig)
                time.sleep(0.7)
        if button2.button("Next"):
            st.session_state.step = min(st.session_state.step + 1, len(order))
        if button3.button("Reset"):
            st.session_state.step = 0
        step = st.session_state.step
        explored = order[:step]
        current = explored[-1] if explored else None
        final_route = route if step == len(order) else None
        st.write("Explored so far: " + ", ".join(explored))
        fig = draw_map(final_route, explored, current)
        st.pyplot(fig)
        plt.close(fig)

# The compare tab summarizes every search on the same blocked graph.
with compare_tab:
    rows = []
    for name, search in searches.items():
        result, result_order = search(work, start, goal)
        if result is None:
            distance, road_count, route_text = "-", "-", "No route"
        else:
            distance = f"{path_cost(work, result):.0f}"
            road_count = len(result) - 1
            route_text = " -> ".join(result)
        rows.append({
            "Algorithm": name,
            "Distance (km)": distance,
            "Roads": road_count,
            "Cities explored": len(result_order),
            "Route": route_text,
        })
    st.table(rows)
