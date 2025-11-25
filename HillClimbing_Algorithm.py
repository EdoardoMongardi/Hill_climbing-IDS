from dataclasses import dataclass
from typing import List, Dict
import random

@dataclass
class Task:
    name: str
    value: int
    length: int
    deadline: int

# Input parsing

def load_input(path: str = "input_hillclimbing.txt"):
    with open(path, "r", encoding="utf-8") as f:
        first = ""
        while first.strip() == "":
            first = f.readline()
        parts = first.split()
        target = int(parts[0])
        verbose = parts[1] == "V"
        restarts = int(parts[2]) if len(parts) > 2 else 1

        tasks: List[Task] = []
        for line in f:
            s = line.strip()
            if not s: continue
            n, v, L, D = s.split()
            tasks.append(Task(n, int(v), int(L), int(D)))

    tasks.sort(key=lambda t: t.name)     # ensures alphabetical “add” neighbors
    return target, verbose, restarts, tasks

# Search helpers

def metrics(seq: List[str], tb: Dict[str, Task], M: int):
    # Return (V, OVER, SHORT, ERR)."
    t = v = over = 0
    for ch in seq:
        task = tb[ch]
        t += task.length
        v += task.value
        if t > task.deadline:
            over += t - task.deadline
    short = max(0, M - v)
    return v, over, short, over + short

def gen_neighbors(seq: List[str], names: List[str]):
    # Delete one, swap consecutive, add one unused to end (alphabetical).
    res: List[List[str]] = []
    # deletions
    for i in range(len(seq)):
        res.append(seq[:i] + seq[i+1:])
    # swaps
    for i in range(len(seq) - 1):
        nxt = seq.copy()
        nxt[i], nxt[i+1] = nxt[i+1], nxt[i]
        res.append(nxt)
    # adds
    used = set(seq)
    for n in names:
        if n not in used:
            res.append(seq + [n])
    return res

def random_start(names: List[str]):
    picked = [n for n in names if random.random() < 0.5]
    random.shuffle(picked)               # random permutation
    return picked

# Hill climbing (steepest descent)

def climb_once(M: int, tasks: List[Task], verbose: bool, start: List[str] = None):
    tb = {t.name: t for t in tasks}
    names = [t.name for t in tasks]
    state = start if start is not None else random_start(names)

    V, O, S, E = metrics(state, tb, M)
    if verbose:
        print(f"Randomly chosen start state: {(' '.join(state) if state else '{}')} Value={V}. Error={E}.")

    if E == 0:   # already solved
        if verbose:
            print("Success!")
            print(f"Found solution {(' '.join(state) if state else '{}')}. Value={V}.")
        else:
            print(' '.join(state) if state else "{}")
        return True, state

    while True:
        if verbose: print("Neighbors")
        best = None          # (ERR, V, seq)
        for nb in gen_neighbors(state, names):
            Vn, On, Sn, En = metrics(nb, tb, M)
            if verbose:
                print(f"{(' '.join(nb) if nb else '{}')} Value={Vn}. Error={En}.")
            if En < E and (best is None or En < best[0]):
                best = (En, Vn, nb)

        if best is None:     # local minimum
            if verbose: print("\nSearch failed\n")
            return False, state

        # move
        E, V, state = best[0], best[1], best[2]
        if verbose:
            print(f"\nMove to {(' '.join(state) if state else '{}')} Value={V}. Error={E}.")

        if E == 0:
            if verbose:
                print("Success")
                print(f"Found solution {(' '.join(state) if state else '{}')}. Value={V}.")
            else:
                print(' '.join(state) if state else "{}")
            return True, state

def climb_with_restarts(M: int, tasks: List[Task], restarts: int, verbose: bool):
    for _ in range(restarts):
        ok, _ = climb_once(M, tasks, verbose)
        if ok: return
    print("No solution found")

if __name__ == "__main__":
    target, verbose, restarts, tasks = load_input("input_hillclimbing.txt")
    climb_with_restarts(target, tasks, restarts, verbose)
