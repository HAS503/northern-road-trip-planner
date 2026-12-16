from collections import deque
import heapq
import math

from data import graph, coords


# This haversine formula is the A* heuristic h(city, goal).
def straight_line_km(city1, city2):
    """Find the straight-line distance between two cities.
    It uses latitude and longitude coordinates.
    """
    lat1, lon1 = coords[city1]
    lat2, lon2 = coords[city2]
    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)
    lat_change = lat2 - lat1
    lon_change = lon2 - lon1
    a = (math.sin(lat_change / 2) ** 2
         + math.cos(lat1) * math.cos(lat2)
         * math.sin(lon_change / 2) ** 2)
    distance = 2 * 6371 * math.asin(math.sqrt(a))
    return distance


# This helper rebuilds a route after a search has found the goal.
def build_path(parent, node):
    """Build a route from a start city to a node.
    It follows links stored in a parent dictionary.
    """
    path = []
    while node is not None:
        path.append(node)
        node = parent.get(node)
    path.reverse()
    return path


# This helper adds the road distances along a complete route.
def path_cost(graph, path):
    """Calculate the total kilometres in a route.
    It adds edge weights from the graph.
    """
    total = 0
    for index in range(len(path) - 1):
        total += graph[path[index]][path[index + 1]]
    return total


# This search checks nearby cities before moving farther away.
def bfs(graph, start, goal):
    """Find a route using breadth-first search.
    It uses a deque as a queue and a visited set.
    """
    queue = deque([start])
    visited = {start}
    parent = {start: None}
    order = []
    while queue:
        city = queue.popleft()
        order.append(city)
        if city == goal:
            return build_path(parent, city), order
        for neighbour in graph[city]:
            if neighbour not in visited:
                visited.add(neighbour)
                parent[neighbour] = city
                queue.append(neighbour)
    return None, order


# This search follows one branch before trying another branch.
def dfs(graph, start, goal):
    """Find a route using depth-first search.
    It uses a list as a stack and a visited set.
    """
    stack = [start]
    visited = {start}
    parent = {start: None}
    order = []
    while stack:
        city = stack.pop()
        order.append(city)
        if city == goal:
            return build_path(parent, city), order
        neighbours = list(graph[city])
        for neighbour in reversed(neighbours):
            if neighbour not in visited:
                visited.add(neighbour)
                parent[neighbour] = city
                stack.append(neighbour)
    return None, order


# This search always expands the cheapest route found so far.
def ucs(graph, start, goal):
    """Find a lowest-distance route using uniform-cost search.
    It uses a heap, a cost dictionary, and an explored set.
    """
    heap = [(0, start)]
    best_cost = {start: 0}
    parent = {start: None}
    explored = set()
    order = []
    while heap:
        cost, city = heapq.heappop(heap)
        if city in explored:
            continue
        if cost != best_cost[city]:
            continue
        explored.add(city)
        order.append(city)
        if city == goal:
            return build_path(parent, city), order
        for neighbour, km in graph[city].items():
            new_cost = cost + km
            if new_cost < best_cost.get(neighbour, math.inf):
                best_cost[neighbour] = new_cost
                parent[neighbour] = city
                heapq.heappush(heap, (new_cost, neighbour))
    return None, order


# This search adds the straight-line goal estimate to road cost.
def astar(graph, start, goal):
    """Find a route using the A* search algorithm.
    It uses a heap, a cost dictionary, and an explored set.
    """
    heap = [(straight_line_km(start, goal), start)]
    best_cost = {start: 0}
    parent = {start: None}
    explored = set()
    order = []
    while heap:
        priority, city = heapq.heappop(heap)
        if city in explored:
            continue
        if priority != best_cost[city] + straight_line_km(city, goal):
            continue
        cost = best_cost[city]
        explored.add(city)
        order.append(city)
        if city == goal:
            return build_path(parent, city), order
        for neighbour, km in graph[city].items():
            new_cost = cost + km
            if new_cost < best_cost.get(neighbour, math.inf):
                best_cost[neighbour] = new_cost
                parent[neighbour] = city
                new_priority = new_cost + straight_line_km(neighbour, goal)
                heapq.heappush(heap, (new_priority, neighbour))
    return None, order


# This demo shows the route and road distance from every search.
if __name__ == "__main__":
    algorithms = [
        ("bfs", bfs),
        ("dfs", dfs),
        ("ucs", ucs),
        ("astar", astar),
    ]
    for name, search in algorithms:
        route, explored = search(graph, "Islamabad", "Hunza")
        route_text = " -> ".join(route) if route else "No route"
        km = path_cost(graph, route) if route else 0
        print(f"{name}: {route_text} — {km:.0f} km")
