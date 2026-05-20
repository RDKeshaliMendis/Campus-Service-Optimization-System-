import pandas as pd
import time
import tracemalloc
#this 'tracemalloc' library is used to to profile memory usage for algorithms.
#Source-https://docs.python.org/3/library/tracemalloc.html
import matplotlib.pyplot as plt
import os
import numpy as np


import logging
#python's built-in 'logging' modules has used in the code to provide level based status and error messages
#this improves traceability and can controlled without affecting algorithms' performance
#Source:-https://docs.python.org/3/howto/logging.html

logging.basicConfig(
    level= logging.INFO, 
    format = "%(asctime)s - %(levelname)s - %(message)s" )




# Print current working directory
print("Current working directory:", os.getcwd())


# Function: read_request
def read_requests(file_path):
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    df = pd.read_excel(file_path)
    #read request data from the excel file

    #converts text priority values into numeric form
    requests = []
    for _, row in df.iterrows():
        priority_str = str(row['Priority']).lower()
        if priority_str == 'high':
            priority = 3
        elif priority_str == 'medium':
            priority = 2
        else:
            priority = 1
        
        #store each request as a dictionary inside a list
        #used a list to preserve order andl also to allow indexed access

        requests.append({
            "RequestID": row['RequestID'],
            "LocationID": row['LocationID'],
            "ServiceType": row['ServiceType'],
            "Priority": priority,
            "RequestTime": row['RequestTime']
        })
    
    return requests


# Bubble Sort Implementation
#function: bubble_sort
#implemented using a list because it requires repeated adjacent comparisons.
def bubble_sort(requests):
    logging.info("Starting Bubble Sort on %d requests", len(requests))
    n = len(requests)
    comparisons = 0
    arr = requests.copy()
    
    tracemalloc.start()
    start_time = time.perf_counter()
    
    for i in range(n):
        for j in range(0, n-i-1):
            #count each comparison 
            comparisons += 1
            if arr[j]['Priority'] < arr[j+1]['Priority']:  # Descending
                arr[j], arr[j+1] = arr[j+1], arr[j]
    
    end_time = time.perf_counter()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    exec_time_ms = (end_time - start_time) * 1000
    mem_usage_kb = peak / 1024

    logging.info(
        "Bubble Sort completed | Time: %.3f ms | Comparisons: %d",
        exec_time_ms,
        comparisons )
     
    
    return arr, exec_time_ms, mem_usage_kb, comparisons


# Merge Sort Implementation
#function - merge_sort
#have used a list for the implementation since it support efficient slicing and merging
def merge_sort(requests):
    logging.info("Starting Merge Sort on %d requests", len(requests))
    comparisons = [0] 
    
    def merge(left, right):
        result = []
        i = j = 0
        while i < len(left) and j < len(right):
            comparisons[0] += 1
            if left[i]['Priority'] >= right[j]['Priority']:
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
        result.extend(left[i:])
        result.extend(right[j:])
        return result
    
    def merge_sort_rec(arr):
        if len(arr) <= 1:
            return arr
        mid = len(arr) // 2
        left = merge_sort_rec(arr[:mid])
        right = merge_sort_rec(arr[mid:])
        return merge(left, right)
    
    arr_copy = requests.copy()
    tracemalloc.start()
    start_time = time.perf_counter()
    sorted_arr = merge_sort_rec(arr_copy)
    end_time = time.perf_counter()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    exec_time_ms = (end_time - start_time) * 1000
    mem_usage_kb = peak / 1024

    logging.info(
        "Merge Sort completed | Time: %.3f ms | Comparisons: %d",
        exec_time_ms,
        comparisons[0])
            
    return sorted_arr, exec_time_ms, mem_usage_kb, comparisons[0]


#SEARCHING ALGORITHMS
#Linear Search 
# operates on an unsorted list
#used a list because this requires sequential access and lists preserve insertion order

def linear_search(requests, target_id):
    logging.info("Running Linear Search for RequestID=%s", target_id)
    comparisons = 0

    tracemalloc.start()
    start_snapshot = tracemalloc.take_snapshot()
    start_time = time.perf_counter()

    for req in requests:
        comparisons += 1
        if req["RequestID"] == target_id:
            end_time = time.perf_counter()
            end_snapshot = tracemalloc.take_snapshot()

            stats = end_snapshot.compare_to(start_snapshot, 'lineno')
            mem_usage_kb = sum(stat.size_diff for stat in stats) / 1024

            tracemalloc.stop()
            logging.info(
                "Linear Search found RequestID=%s after %d comparisons",
                target_id,
                comparisons
            )

            return (
                req,
                (end_time - start_time) * 1000,
                mem_usage_kb,
                comparisons
            )

    end_time = time.perf_counter()
    end_snapshot = tracemalloc.take_snapshot()
    stats = end_snapshot.compare_to(start_snapshot, 'lineno')
    mem_usage_kb = sum(stat.size_diff for stat in stats) / 1024

    tracemalloc.stop()
    logging.warning(
       "Linear Search did not find RequestID=%s after %d comparisons",
       target_id,
       comparisons
    )

    return None, (end_time - start_time) * 1000, mem_usage_kb, comparisons



#Binary Search - sorted list  (sort by Request Id first)
#using a list is mandatory (linked list require O(n) traversal to reach mid)
# and list allows to calculate mid-points efficiently

def binary_search(sorted_requests, target_id):
    logging.info("Running Binary Search for RequestID=%s", target_id)
    low = 0
    high = len(sorted_requests) - 1
    comparisons = 0

    tracemalloc.start()
    start_snapshot = tracemalloc.take_snapshot()
    start_time = time.perf_counter()

    while low <= high:
        comparisons += 1
        mid = (low + high) // 2

        if sorted_requests[mid]["RequestID"] == target_id:
            logging.info(
               "Binary Search found RequestID=%s after %d comparisons",
                target_id,
                comparisons
            ) 

            end_time = time.perf_counter()
            end_snapshot = tracemalloc.take_snapshot()

            stats = end_snapshot.compare_to(start_snapshot, 'lineno')
            mem_usage_kb = sum(stat.size_diff for stat in stats) / 1024

            tracemalloc.stop()
            return (
                sorted_requests[mid],
                (end_time - start_time) * 1000,
                mem_usage_kb,
                comparisons
            )
        elif sorted_requests[mid]["RequestID"] < target_id:
            low = mid + 1
        else:
            high = mid - 1

    end_time = time.perf_counter()
    end_snapshot = tracemalloc.take_snapshot()
    stats = end_snapshot.compare_to(start_snapshot, 'lineno')
    mem_usage_kb = sum(stat.size_diff for stat in stats) / 1024

    tracemalloc.stop()

    return None, (end_time - start_time) * 1000, mem_usage_kb, comparisons



#this function save sorted request file, converting list of dictionaries to dataframe
def save_sorted_requests_to_excel(sorted_requests, filename):
    df = pd.DataFrame(sorted_requests)

    #convert numeric priority values back to text
    priority_map = {3: "High", 2: "Medium", 1: "Low"}
    df["Priority"] = df["Priority"].map(priority_map)

    
    file_path = os.path.join(os.getcwd(), filename)

    # save to excel
    df.to_excel(file_path, index=False)

   
    print(f"\nSorted request file saved as: {filename}")

    return file_path






# ----------------------------
# Main Execution
#-----------------------------
if __name__ == "__main__":

    original_file = os.path.join(os.getcwd(), "requests.csv.xlsx")  
    simulated_file = os.path.join(os.getcwd(), "simulated_requests.xlsx")
    
    try:
        #read original request (locations.csv.xlsx)
        original_requests = read_requests (original_file)
        logging.info(f"Original requests  :  {len(original_requests)}")

        #read random simulated requests
        simulated_requests = read_requests(simulated_file)
        logging.info(f"Simulated requests : {len(simulated_requests)}")
        
        # combine both files and save to request_list
        requests_list = original_requests + simulated_requests
        logging.info(f"Total combined requests: {len(requests_list)}")
        

    #error handling if files are missing
    except FileNotFoundError as e:
        logging.error(str(e))
        logging.error("Please make sure 'requests.csv.xlsx' and 'simulated_requests.xlsx are in the folder printed above.")
        exit()
    
    # run bubble sort
    bubble_sorted, t_bubble, m_bubble, c_bubble = bubble_sort(requests_list)
    
    # run merge sort
    merge_sorted, t_merge, m_merge, c_merge = merge_sort(requests_list)

    #save sorted requests to excel (using merge sort output)
    save_sorted_requests_to_excel(
    merge_sorted,
    "sorted_requests.xlsx"
    )

    
    # print results 
    print("\n\n------------------------------------------")
    print("Performance Metrics - Sorting Algorithms")
    print("------------------------------------------")
    print("\nBubble Sort:")
    print(f"Execution Time (ms): {t_bubble:.3f}")
    print(f"Memory Usage (KB): {m_bubble:.2f}")
    print(f"Number of Comparisons: {c_bubble}")
    
    print("\nMerge Sort:")
    print(f"Execution Time (ms): {t_merge:.3f}")
    print(f"Memory Usage (KB): {m_merge:.2f}")
    print(f"Number of Comparisons: {c_merge}")
    
       
    # ----------------------------
    #For Merge sort and Bubble sort
    # Calculate metrics for increasing input sizes 
    # ----------------------------
    input_sizes = list(range(50, len(requests_list)+1, 50))
    if input_sizes[-1] != len(requests_list):
        input_sizes.append(len(requests_list))  # include full dataset
    
    # Store metrics
    bubble_times, bubble_mem, bubble_comp = [], [], []
    merge_times, merge_mem, merge_comp = [], [], []
    
    for size in input_sizes:
        subset = requests_list[:size]
        sorted_subset,t, m, c = bubble_sort(subset)
        bubble_times.append(t)
        bubble_mem.append(m)
        bubble_comp.append(c)
        
        sorted_subset, t, m, c = merge_sort(subset)
        merge_times.append(t)
        merge_mem.append(m)
        merge_comp.append(c)



    #Comparing linear vs Binary Search for increasing input size
    search_sizes = list(range(50, len(requests_list)+1, 50))
    target_id = requests_list[-1]["RequestID"]  # worst-case search

    linear_time, linear_mem, linear_comp = [], [], []
    binary_time, binary_mem, binary_comp = [], [], []

    for size in search_sizes:
        subset = requests_list[:size]

        #first sorted using the merge sort to measure sorting algorithm performance
        #and to sort requests by priority

        #the second sort is performed because binary search requires sorted data by RequestID
        #and the merge sort, sorted by priority,not RequestID
        sorted_subset, _, _, _ = merge_sort(subset)
        sorted_subset = sorted(sorted_subset, key=lambda x: x["RequestID"])

        #Linear search
        _, t, m, c = linear_search(subset, target_id) 
        linear_time.append(t)
        linear_mem.append(m)
        linear_comp.append(c)

        #binary search
        _, t, m, c = binary_search(sorted_subset, target_id)
        binary_time.append(t)
        binary_mem.append(m)
        binary_comp.append(c)


    #print performance metrics for search algorithms 

    #linear search on full data set
    _, t_linear, m_linear, c_linear = linear_search(requests_list, target_id)

    #binary search on full dataset
    sorted_requests = sorted(requests_list, key=lambda x: x["RequestID"])
    _, t_binary, m_binary, c_binary = binary_search(sorted_requests, target_id)

    print("\n------------------------------------------")
    print("\nPerformance Metrics - Searching Algorithms")
    print("--------------------------------------------")

    print("\nLinear Search: ")
    print(f"Execution Time (ms): {t_linear:.3f}")
    print(f"Memory Usage (KB): {m_linear:.2f}")
    print(f"Number of Comparisons: {c_linear}")

    print("\nBinary Search:")
    print(f"Execution Time (ms): {t_binary:.3f}")
    print(f"Memory Usage (KB): {m_binary:.2f}")
    print(f"Number of Comparisons: {c_binary}")


     
    
    # Plot Execution Time Line Graph
    plt.figure(figsize=(8,5))
    plt.plot(input_sizes, bubble_times, marker='o', label='Bubble Sort')
    plt.plot(input_sizes, merge_times, marker='o', label='Merge Sort')
    plt.title("Execution Time Comparison - Sorting Algorithms")
    plt.xlabel("Input Size (number of requests)")
    plt.ylabel("Execution Time (ms)")
    plt.grid(True)
    plt.legend()
    plt.show()
    
    
    # Plot Memory Usage Graph
    plt.figure(figsize=(8,5))
    plt.plot(input_sizes, bubble_mem, marker='o', label='Bubble Sort')
    plt.plot(input_sizes, merge_mem, marker='o', label='Merge Sort')
    plt.title("Memory Usage Comparison - Soritng ALgorithms")
    plt.xlabel("Input Size (number of requests)")
    plt.ylabel("Memory Usage (KB)")
    plt.grid(True)
    plt.legend()
    plt.show()
    
    
    # Number of Comparisons Line Graph using the log scale
    plt.figure(figsize=(8,5))
    plt.plot(input_sizes, bubble_comp, marker='o', label='Bubble Sort')
    plt.plot(input_sizes, merge_comp, marker='o', label='Merge Sort')
    plt.title("Number of Comparisons - Merge Sort VS Bubble Sort")
    plt.xlabel("Input Size (number of requests)")
    plt.ylabel("Number of Comparisons")
    plt.yscale("log")  # logarithmic scale
    plt.grid(True, which="both", ls="--")
    plt.legend()
    plt.show()

   #Sorting Algorithm Graphs
   #Execution Time comparison graph
    plt.figure(figsize=(8,5))
    plt.plot(search_sizes, linear_time, marker='o', label='Linear Search')
    plt.plot(search_sizes, binary_time, marker='o', label='Binary Search')
    plt.xlabel("Input Size (number of requests)")
    plt.ylabel("Execution Time (ms)")
    plt.title("Execution Time Comparison - Linear VS Binary")
    plt.grid(True)
    plt.legend()
    plt.show()

    #Memory usage Graph
    plt.figure(figsize=(8,5))
    plt.plot(search_sizes, linear_mem, marker='o', label='Linear Search')
    plt.plot(search_sizes, binary_mem, marker='o', label='Binary Search')
    plt.xlabel("Input Size (number of requests)")
    plt.ylabel("Memory Usage (KB)")
    plt.title("Memory Usage Comparison - Linear VS Binary")
    plt.grid(True)
    plt.legend()
    plt.show()

    #Number of comparisons Graph
    plt.figure(figsize=(8,5))
    plt.plot(search_sizes, linear_comp, marker='o', label='Linear Search')
    plt.plot(search_sizes, binary_comp, marker='o', label='Binary Search')
    plt.xlabel("Input Size (number of requests)")
    plt.ylabel("Number of Comparisons")
    plt.title("Number of Comparisons - Linear VS Binary")
    plt.yscale("log")
    plt.grid(True, which="both", linestyle="--")
    plt.legend()
    plt.show()

 

   #Bar chart for searching memory usage (algorithm-level comparison)
    algorithms = ['Linear Search', 'Binary Search']
    memory_values = [m_linear, m_binary]  # use full dataset memory directly

    plt.figure(figsize=(6,5))
    bars = plt.bar(algorithms, memory_values, color=['skyblue', 'salmon'])
    plt.xlabel('Searching Algorithm')
    plt.ylabel('Memory Usage (KB)')
    plt.title('Memory Usage Comparison: Linear vs Binary Search')
    plt.ylim(0, max(memory_values) * 1.2)
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + max(memory_values)*0.02, f'{yval:.3f}', 
                 ha='center', va='bottom')
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.show()

   

 

