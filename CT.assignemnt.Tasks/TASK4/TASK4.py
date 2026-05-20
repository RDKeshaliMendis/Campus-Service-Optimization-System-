import pandas as pd
import math
import heapq
import matplotlib.pyplot as plt
import os
import time
import tracemalloc

import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s'
)




# Read locations from locations.csv.xlzx file
def read_locations(file_path):
    """
    Reads location data from the excel file and validate required columns
    """
   
    try:
        df = pd.read_excel(file_path)
    except FileNotFoundError:
        raise FileNotFoundError(f"Location file not found: {file_path}")
    except Exception as e:
        raise RuntimeError(f"Error reading location file: {e}")
    #error handling if the file is not found

    required_columns = {'LocationID', 'Name', 'Building', 'X', 'Y'}
    if not required_columns.issubset(df.columns):
        raise ValueError(f"Missing required columns: {required_columns - set(df.columns)}")

    if df.empty:
        raise ValueError("Location file is empty.")
    #error handling if theres nothing on the file

    locations = []
    for _, row in df.iterrows():
        locations.append({
            "LocationID": row['LocationID'],
            "Name": row['Name'],
            "Building": row['Building'],
            "X": row['X'],
            "Y": row['Y']
        })

    return locations



# Build distance matrix
def build_distance_matrix(locations, max_distance=50):
    """
    This builds an adjacency matrix using Euclidean distance.
    """
    if not locations or len(locations) < 2:
        raise ValueError("At least two locations are required to build a distance matrix.")

    if max_distance <= 0:
        raise ValueError("max_distance must be a positive number.")

    n = len(locations)
    matrix = [[float('inf')] * n for _ in range(n)]

    for i in range(n):
        matrix[i][i] = 0
        for j in range(n):
            try:
                x1, y1 = locations[i]["X"], locations[i]["Y"]
                x2, y2 = locations[j]["X"], locations[j]["Y"]
            except KeyError:
                raise KeyError("Location data missing (X or Y coordinates.)")

            #euclidean distance calculation
            dist = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)

            #only allow edges within the max_distance
            if dist <= max_distance:
                matrix[i][j] = dist

    return matrix




# Greedy Nearest-Neighbour
def greedy_route(matrix, start=0):
    """
    Generate a route using the greedy nearest-neighbour heuristics.
    """
    logging.info("Starting Greedy Nearest-Neighbour algorithm")
    

    #validate inputs
    if not matrix or len(matrix) == 0:
        logging.error("Distance matrix is empty in greedy_route")
        raise ValueError("Distance matrix is empty.")

    n = len(matrix)
    if start < 0 or start >= n:
        logging.error("Invalid start index %d in greedy route", start)
        raise IndexError("Start index out of range.")

    visited = [False] * n #track visited nodes
    route = [start]
    visited[start] = True
    total_distance = 0
    comparisons = 0 #used for algorithm performance analysis

    #start performance tracking
    tracemalloc.start()
    start_time = time.time()

    current = start
    for _ in range(n - 1):
        nearest = None
        min_dist = float('inf')

        #search all unvisited neighbours
        for j in range(n):
            comparisons += 1
            if not visited[j] and matrix[current][j] < min_dist:
                min_dist = matrix[current][j]
                nearest = j

        #check for disconected graphs
        if nearest is None:
            raise ValueError("No reachable unvisited nodes found. Graph might be disconnected.")

        visited[nearest] = True
        route.append(nearest)
        total_distance += min_dist
        current = nearest

    #return to start to complete tour
    total_distance += matrix[current][start]
    route.append(start)

    #stop performance tracking
    execution_time = (time.time() - start_time) * 1000
    _, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    logging.info(
       "Greedy NN completed | Distance=%.2f | Comparisons=%d",
       total_distance, comparisons )

    return {
        'route': route,
        'total_distance': total_distance,
        'execution_time': execution_time,
        'memory_kb': peak_mem / 1024,
        'comparisons': comparisons
    }


# ----------------------------
# Dijkstra's Algorithm
# ----------------------------
def dijkstra(matrix, start=0):
    """
    Computes shortest paths from the start location using Dijkstra's algorithm.
    """
    logging.info("Starting Dijkstra's algorithm from node %d", start)

    n = len(matrix)
    dist = [float('inf')] * n
    dist[start] = 0
    prev = [None] * n
    visited = set() #priority queue (distance, node)
    pq = [(0, start)]
    comparisons = 0

    tracemalloc.start()
    start_time = time.time()

    while pq:
        current_dist, u = heapq.heappop(pq)

        if u in visited:
            continue

        visited.add(u)

        #relax edges from u
        for v in range(n):
            comparisons += 1
            if matrix[u][v] != float('inf') and v not in visited:
                new_dist = current_dist + matrix[u][v]
                if new_dist < dist[v]:
                    dist[v] = new_dist
                    prev[v] = u
                    heapq.heappush(pq, (new_dist, v))

    execution_time = (time.time() - start_time) * 1000
    _, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    logging.info(
        "Dijkstra completed | Comparisons=%d | Time=%.2f ms",
        comparisons, execution_time
    )


    return {
        'distances': dist,
        'predecessors': prev,
        'execution_time': execution_time,
        'memory_kb': peak_mem / 1024,
        'comparisons': comparisons
    }



# Reconstruct path from predecessors
def reconstruct_path(prev, start, end):
    path = []
    current = end
    while current is not None:
        path.append(current)
        current = prev[current]
    path.reverse()
    return path


# Plot route on 2D campus map
def plot_route(locations, route, title='Route', color='blue', show_labels=True):
    x = [locations[i]['X'] for i in route]
    y = [locations[i]['Y'] for i in route]
    labels = [locations[i]['LocationID'] for i in route]

    plt.figure(figsize=(8,6))
    plt.plot(x, y, marker='o', color=color, linestyle='-')
    if show_labels:
        for i, label in enumerate(labels):
            plt.text(x[i]+0.2, y[i]+0.2, label, fontsize=9)
    plt.title(title)
    plt.xlabel('X Coordinate')
    plt.ylabel('Y Coordinate')
    plt.grid(True)
    plt.show()


# Plot Dijkstra shortest paths
def plot_all_dijkstra_paths(locations, pre, start=0):
    plt.figure(figsize=(9,7))
        
    #plots all locations as points
    for i, loc in enumerate(locations):
        plt.scatter(loc['X'], loc['Y'], color='black')
        plt.text(loc['X'] + 0.2, loc['Y'] + 0.2, loc['LocationID'], fontsize=9)

    # highlight the starting point
    plt.scatter(
        locations[start]['X'],
        locations[start]['Y'],
        color='red',
        s=120,
        label='Start'
    )

    # draw shortest path from start to every other node
    for end in range(len(locations)):
        if end == start:
            continue

        path = reconstruct_path(pre, start, end)

        x = [locations[i]['X'] for i in path]
        y = [locations[i]['Y'] for i in path]

        plt.plot(
            x, y,
            linestyle='-',
            marker='o',
            alpha=0.6
        )

    plt.title('Dijkstra Shortest Paths from Start')
    plt.xlabel('X Coordinate')
    plt.ylabel('Y Coordinate')
    plt.grid(True)
    plt.legend()
    plt.show()


# plot performance comparison
def plot_comparison(metric_name, greedy_val, dijkstra_val, use_log=False):
    plt.figure(figsize=(6,4))
    plt.bar(['Greedy NN','Dijkstra'], [greedy_val,dijkstra_val], color=['orange','green'])
    plt.title(f'{metric_name} Comparison')
    plt.ylabel(metric_name)
    if use_log:
        plt.yscale('log')
    plt.show()


# ----------------------------
# Main Execution
#------------------------------
if __name__ == '__main__':
    try:
        logging.info("Program Started")

        folder = os.getcwd()
        location_file = os.path.join(folder, 'locations.csv.xlsx')

        locations = read_locations(location_file)
        print(f'Total locations: {len(locations)}')

        matrix = build_distance_matrix(locations)

        # Greedy NN
        greedy_results = greedy_route(matrix, start=0)
        print('\n-------------------------------')
        print('Greedy Nearest-Neighbour Algorithm:')
        print('\n-------------------------------')

        print(f"Route: {[locations[i]['LocationID'] for i in greedy_results['route']]}")
        print(f"Total Distance: {greedy_results['total_distance']:.2f}")
        print(f"Execution Time: {greedy_results['execution_time']:.3f} ms")
        print(f"Memory Usage: {greedy_results['memory_kb']:.2f} KB")
        print(f"Number of Comparisons: {greedy_results['comparisons']}")
        plot_route(locations, greedy_results['route'],
                   title='Greedy NN Route', color='blue')

        # Dijkstra
        dijkstra_results = dijkstra(matrix, start=0)
        print('\n-------------------------------')
        print('Dijkstra Algorithm:')
        print('\n-------------------------------')
        print('\nShortest Distances:')

        for i, d in enumerate(dijkstra_results['distances']):
            print(f"{locations[i]['LocationID']}: {d:.2f}")
        print(f"Number of Comparisons: {dijkstra_results['comparisons']}")

        # Reconstruct all paths
        print('\nDijkstra Paths from Start:')
        for i in range(len(locations)):
            path_indices = reconstruct_path(
                dijkstra_results['predecessors'], 0, i
            )
            path_ids = [locations[j]['LocationID'] for j in path_indices]
            print(f"{locations[i]['LocationID']}: {path_ids}")

        # Plot all Dijkstra paths
        plot_all_dijkstra_paths(
            locations,
            dijkstra_results['predecessors'],
            start=0
        )
        
        logging.info("Program Finished Successfully")
    except (FileNotFoundError, ValueError, IndexError, RuntimeError) as e:
        print(f"\nERROR: {e}")
        print("Program terminated safely.")
        exit(1)



   
    # Summary Table
    summary_df = pd.DataFrame({
    'Algorithm': ['Greedy NN', 'Dijkstra '],
    'Route Type':['Complete tour', '    Shortest paths from start'],
    'Distance Metric': [
        greedy_results['total_distance'],  # Total tour distance
        sum(d for d in dijkstra_results['distances'] if d < float('inf')) / len(dijkstra_results['distances'])  # Average shortest path
    ],
    'Execution Time (ms)': [
        greedy_results['execution_time'],
        dijkstra_results['execution_time']
    ],
    'Memory Usage (KB)': [
        greedy_results['memory_kb'],
        dijkstra_results['memory_kb']
    ],
    'Comparisons': [
        greedy_results['comparisons'],
        dijkstra_results['comparisons']
    ]
  })

    print('-----------------')     
    print('Summary Table:')
    print('------------------')
    print(summary_df.to_string(
    index=False,  # remove 0,1 row numbers
    formatters={
        'Distance Metric': '{:>18.3f}'.format,
        'Execution Time (ms)': '{:>18.3f}'.format,
        'Memory Usage (KB)': '{:>18.3f}'.format,
        'Comparisons': '{:>18d}'.format
    }
  ))

    
    # Performance Graphs
    plot_comparison('Total Distance',greedy_results['total_distance'], 
    sum(d for d in dijkstra_results['distances'] if d < float('inf')) / len(dijkstra_results['distances']))
    

    
    plot_comparison('Execution Time (ms)', greedy_results['execution_time'], dijkstra_results['execution_time'])
    plot_comparison('Memory Usage (KB)', greedy_results['memory_kb'], dijkstra_results['memory_kb'])
    plot_comparison('Number of Comparisons', greedy_results['comparisons'], dijkstra_results['comparisons'], use_log=True)  

