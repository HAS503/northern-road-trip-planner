# Project: Northern Pakistan Road-Trip Planner

## Goal
A small Streamlit web app that finds a route between two cities in
Northern Pakistan using BFS, DFS, UCS and A*.

## Problem formulation
- Initial state: the start city chosen by the user
- Goal state: the destination city chosen by the user
- Actions: drive along a road to a neighbouring city
- Path cost: total distance in km

## Must have
1. A graph of 10 cities and 11 roads (distances in km).
2. Dropdowns for start city, destination city and algorithm.
3. Show the route, total km, number of roads and cities explored.
4. Watch the search: Start, Next and Reset buttons that show the
   exploration order on a map.
5. A table comparing all four algorithms for the chosen trip.
6. Block a road (landslide) and search again.

## Will NOT build
Stopovers, day plans, fuel cost, seasons, travel-time mode,
tourist notes, accounts, databases.

## Code limits
- Python only, 3 files: data.py, algorithms.py, app.py
- Under 300 lines in total
- Every line must be explainable by a beginner