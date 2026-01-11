# Objective
# Design a Python program to determine the optimal assignment of cargos to tanks
# such that the total loaded cargo volume is maximized, while respecting the given
# rules and constraints.
# Rules & Constraints
# 1. Cargo Splitting Allowed – A cargo may be split across multiple tanks.
# 2. One Cargo per Tank – Each tank can only hold cargo (or part of cargo) from a
# single ID.
# 3. Maximize Loaded Volume – The objective is to maximize the total cubic
# volume of cargos successfully placed into tanks.

# The Task
# Implement a Python solution that:
# 1. Determines the best assignment of cargos to tanks under the above rules.
# 2. Outputs the final allocation in a clear, structured format (e.g., which cargo parts go into which tanks, and the total loaded volume).
# 3. Includes a brief explanation of your approach.

cargos = {
    'C1': 1234,
    'C2': 4352,
    'C3': 3321,
    'C4': 2456,
    'C5': 5123,
    'C6': 1879,
    'C7': 4987,
    'C8': 2050,
    'C9': 3678,
    'C10': 5432
}

tanks = {
    'T1': 3034,
    'T2': 2952,
    'T3': 3010,
    'T4': 4532,
    'T5': 3876,
    'T6': 6050,
    'T7': 2500,
    'T8': 4000,
    'T9': 2010
}

# Greedy Approach:
sorted_tanks = sorted(tanks.items(), key=lambda x: x[1], reverse=True)
remaining_cargos = cargos.copy()

allocation = {}

for tank_id, tank_capacity in sorted_tanks:
    if not remaining_cargos:
        break

    candidates = [
        (cid, vol) for cid, vol in remaining_cargos.items()
        if vol >= tank_capacity
    ]

    if candidates:
        cargo_id, cargo_vol = min(candidates, key=lambda x: x[1])
    else:
        cargo_id, cargo_vol = max(remaining_cargos.items(), key=lambda x: x[1])

    allocated = min(cargo_vol, tank_capacity)

    allocation[tank_id] = {
        "cargo": cargo_id,
        "volume": allocated
    }

    remaining_cargos[cargo_id] -= allocated
    if remaining_cargos[cargo_id] == 0:
        del remaining_cargos[cargo_id]

total_loaded = sum(v["volume"] for v in allocation.values())

print("Greedy Allocation:", allocation)
print("Total Loaded Volume:", total_loaded)

"""
Explanation of Approach:
The greedy approach sorts tanks by their capacity in descending order and iteratively assigns cargos to tanks.
For each tank, it checks if there are cargos that can fully fill the tank; if so, it selects the smallest such cargo to minimize leftover volume. 
If no cargo can fully fill the tank, it selects the largest available cargo.
This process continues until all tanks are filled or no cargos remain.
While this method is straightforward and efficient, it may not always yield the optimal solution due to its local decision-making nature.

Time Complexity:
The greedy algorithm primarily involves sorting the tanks, which takes O(T log T) time, where T is the number of tanks.
Each tank is then processed in O(C) time, where C is the number of cargos, leading to an overall time complexity of O(T log T + T * C).
Space Complexity:
The space complexity is O(C) for storing the remaining cargos and O(T) for the allocation dictionary, resulting in a total space complexity of O(T + C).
"""

"""
Solution:
Greedy Allocation: {'T6': {'cargo': 'C10', 'volume': 5432}, 'T4': {'cargo': 'C7', 'volume': 4532}, 'T8': {'cargo': 'C2', 'volume': 4000}, 'T5': {'cargo': 'C5', 'volume': 3876}, 'T1': {'cargo': 'C3', 'volume': 3034}, 'T3': {'cargo': 'C9', 'volume': 3010}, 'T2': {'cargo': 'C4', 'volume': 2456}, 'T7': {'cargo': 'C8', 'volume': 2050}, 'T9': {'cargo': 'C6', 'volume': 1879}}
Total Loaded Volume: 30269
"""

# Linear Programming Approach:
import pulp

model = pulp.LpProblem("Cargo_Tank_Allocation", pulp.LpMaximize)

# Variables
x = pulp.LpVariable.dicts(
    "load",
    ((t, c) for t in tanks for c in cargos),
    lowBound=0,
    cat="Continuous"
)

y = pulp.LpVariable.dicts(
    "assign",
    ((t, c) for t in tanks for c in cargos),
    cat="Binary"
)
# Objective
model += pulp.lpSum(x[t, c] for t in tanks for c in cargos)

# Tank capacity constraints
for t in tanks:
    model += pulp.lpSum(x[t, c] for c in cargos) <= tanks[t]

# Cargo volume constraints
for c in cargos:
    model += pulp.lpSum(x[t, c] for t in tanks) <= cargos[c]

# One cargo per tank
for t in tanks:
    model += pulp.lpSum(y[t, c] for c in cargos) <= 1
    for c in cargos:
        model += x[t, c] <= tanks[t] * y[t, c]

# Solve
model.solve(pulp.PULP_CBC_CMD(msg=False))

# Output
allocation = {}
total_loaded = 0

for t in tanks:
    for c in cargos:
        if pulp.value(x[t, c]) > 1e-6:
            allocation[t] = {
                "cargo": c,
                "volume": round(pulp.value(x[t, c]), 2)
            }
            total_loaded += pulp.value(x[t, c])

print("Optimal Allocation:")
for t, info in allocation.items():
    print(f"{t} -> {info['cargo']} : {info['volume']}")

print("\nTotal Loaded Volume:", round(total_loaded, 2))

# Explanation of Approach:
"""
The linear programming approach formulates the cargo-tank allocation problem as a mathematical optimization model.
It defines decision variables for the volume of cargo loaded into each tank and binary variables to enforce the one-cargo-per-tank constraint.
The objective function maximizes the total loaded cargo volume, subject to constraints on tank capacities and cargo volumes.

Time Complexity:
The time complexity of solving a linear programming problem using the simplex method or interior-point methods can vary, but it is generally polynomial in the number of variables and constraints.
In this case, with T tanks and C cargos, the number of variables is O(T*C) and the number of constraints is O(T + C + T*C), leading to a complexity that is polynomial in T and C.
Space Complexity:
The space complexity is O(T*C) for storing the decision variables and constraints, resulting in a total space complexity of O(T*C).
"""
"""
Solution:
Optimal Allocation:
T1 -> C3 : 3034.0
T2 -> C8 : 2050.0
T3 -> C9 : 3010.0
T4 -> C7 : 4532.0
T5 -> C5 : 3876.0
T6 -> C10 : 5432.0
T7 -> C4 : 2456.0
T8 -> C2 : 4000.0
T9 -> C6 : 1879.0

Total Loaded Volume: 30269.0
"""
