import itertools
import json
import random
from pathlib import Path

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


def load_sample(name):
    return json.loads((SAMPLES / name).read_text(encoding="utf-8"))


def random_machine(seed, mtype, n_states=6, inputs=("a", "b"), outputs=("x", "y")):
    """Complete, deterministic machine with random structure (some redundancy)."""
    rng = random.Random(seed)
    ids = [f"Q{k}" for k in range(n_states)]
    states = [{"id": s, "name": s} for s in ids]
    if mtype == "moore":
        for s in states:
            s["output"] = rng.choice(outputs)
    transitions = []
    for s in ids:
        for i in inputs:
            t = {"from": s, "input": i, "to": rng.choice(ids)}
            if mtype == "mealy":
                t["output"] = rng.choice(outputs)
            transitions.append(t)
    return {
        "version": 1, "name": f"rand{seed}", "type": mtype, "inputs": list(inputs),
        "outputs": list(outputs), "states": states, "initial_state": ids[0],
        "transitions": transitions,
    }


def all_sequences(inputs, max_len):
    for n in range(max_len + 1):
        for seq in itertools.product(inputs, repeat=n):
            yield list(seq)
