# This list stores each road and its distance in kilometres.
roads = [
    ("Islamabad", "Murree", 60),
    ("Islamabad", "Abbottabad", 120),
    ("Murree", "Abbottabad", 75),
    ("Abbottabad", "Mansehra", 25),
    ("Mansehra", "Besham", 120),
    ("Mansehra", "Naran", 130),
    ("Besham", "Chilas", 190),
    ("Naran", "Chilas", 150),
    ("Chilas", "Gilgit", 120),
    ("Gilgit", "Hunza", 100),
    ("Gilgit", "Skardu", 230),
]

# This dictionary stores the map position of every city.
coords = {
    "Islamabad": (33.68, 73.05),
    "Murree": (33.91, 73.39),
    "Abbottabad": (34.15, 73.21),
    "Mansehra": (34.33, 73.20),
    "Besham": (34.93, 72.88),
    "Naran": (34.91, 73.65),
    "Chilas": (35.41, 74.10),
    "Gilgit": (35.92, 74.31),
    "Hunza": (36.32, 74.66),
    "Skardu": (35.30, 75.63),
}

# This short loop turns the road list into a two-way graph.
graph = {}
for city1, city2, km in roads:
    if city1 not in graph:
        graph[city1] = {}
    if city2 not in graph:
        graph[city2] = {}
    graph[city1][city2] = km
    graph[city2][city1] = km


# This function copies the graph and removes blocked roads in both directions.
def remove_roads(graph, blocked):
    copied_graph = {
        city: neighbours.copy()
        for city, neighbours in graph.items()
    }
    for city1, city2 in blocked:
        copied_graph.get(city1, {}).pop(city2, None)
        copied_graph.get(city2, {}).pop(city1, None)
    return copied_graph
