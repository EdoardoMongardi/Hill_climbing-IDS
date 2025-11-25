from dataclasses import dataclass
from typing import List

@dataclass
class Task:
    name: str
    value: int
    length: int
    deadline: int

# Input parsing

def load_input(path: str = "input_IDS.txt"):
    with open(path, "r", encoding="utf-8") as f:
        # Read first non-empty line
        first = ""
        while first.strip() == "":
            first = f.readline()
        parts = first.split()
        target = int(parts[0])
        mode = parts[1]
        # read tasks
        tasks: List[Task] = []
        for line in f:
            s = line.strip()
            p = s.split()
            name, v, L, D = p[0], int(p[1]), int(p[2]), int(p[3])
            tasks.append(Task(name=name, value=v, length=L, deadline=D))
    tasks.sort(key=lambda t: t.name)  # alphabetical successor order
    return target, mode, tasks

# IDS

def ids(target, tasks, verbose):
    n = len(tasks)
    used = [False] * n
    best_val = 0
    best_seq = []

    # Map the name to index for quick lookup
    indices = list(range(n))

    def dfs_to_depth(limit):
        def rec(depth, time_so_far, value_so_far, seq):
            nonlocal best_val
            nonlocal best_seq
            # Only print sequences when reaching exactly 'limit'
            if depth == limit:
                if verbose:
                    print(f"{' '.join(seq)} Value={value_so_far}")
                # Goal test at the node we just generated
                if value_so_far >= target:
                    if verbose:
                        print(f"\nFound solution {' '.join(seq)}. Value={value_so_far}")
                    else:
                        print(' '.join(seq))
                    return True, True  # found, reached_limit (this node is at the cap)
                # Track best
                if value_so_far > best_val:
                    best_val, best_seq = value_so_far, seq[:]
                return False, True  # no solution, but we did reach the limit here

            # Otherwise, generate children if possible
            reached_limit_in_subtree = False
            for i in indices:
                if used[i]:
                    continue
                t = tasks[i]
                # Valid successor if the new task finishes by its own deadline
                if time_so_far + t.length <= t.deadline:
                    used[i] = True
                    seq.append(t.name)
                    found, child_reached_limit = rec(depth + 1,
                                                     time_so_far + t.length,
                                                     value_so_far + t.value,
                                                     seq)
                    seq.pop()
                    used[i] = False
                    if child_reached_limit:
                        reached_limit_in_subtree = True
                    if found:
                        return True, True
            return False, reached_limit_in_subtree

        return rec(0, 0, 0, [])

    # Iterative deepening: limit = 1..n
    for limit in range(1, n + 1):
        if verbose:
            print(f"Depth={limit}")
        found, reached_limit_this_pass = dfs_to_depth(limit)
        if found:
            return
        # Stopping rule:
        # If searching to depth K generates no states at depth K, terminate.
        if not reached_limit_this_pass:
            break

    # If we reach here, no solution found
    print("No solution found")

if __name__ == "__main__":
    target, mode, tasks = load_input("input_IDS.txt")
    verbose = (mode == "V")
    ids(target, tasks, verbose)
