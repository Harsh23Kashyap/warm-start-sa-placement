"""Separately implemented SA placement with an MST wire length cost, after arXiv 2510.03126v1 Section V-B.

Our own choices where the paper gives no number: pins sit at the component center, I/O pins are fixed on the
substrate perimeter, the temperature schedule is geometric from T0 to T0 * 1e-4, and the move radius shrinks
linearly in log T from the substrate width to 1.5 rho.
"""
import math
import random
from collections import deque

P, N = 0, 1
MAX_NET_PINS = 32


def ripple_adder(bits):
    """Transistor netlist of a ripple-carry adder built from CMOS NAND2 gates (9 NAND2 per full adder).

    Returns (types, nets, io_nets): types[i] is P or N for transistor i; nets maps a net name to a list of
    transistor ids (one entry per pin); io_nets lists the nets that also reach an I/O pin.
    """
    types, nets = [], {}
    gate_count = [0]

    def pin(net, t):
        nets.setdefault(net, []).append(t)

    def nand(a, b, out):
        g = gate_count[0]
        gate_count[0] += 1
        mid = f"m{g}"
        for inp in (a, b):
            t = len(types)
            types.append(P)
            pin(inp, t); pin("VDD", t); pin(out, t)
        t1 = len(types); types.append(N)
        pin(a, t1); pin(out, t1); pin(mid, t1)
        t2 = len(types); types.append(N)
        pin(b, t2); pin(mid, t2); pin("GND", t2)

    io = ["c0"]
    carry = "c0"
    for k in range(bits):
        a, b, s, cout = f"a{k}", f"b{k}", f"s{k}", f"c{k + 1}"
        io += [a, b, s]
        p = f"fa{k}_"
        nand(a, b, p + "n1")
        nand(a, p + "n1", p + "n2")
        nand(b, p + "n1", p + "n3")
        nand(p + "n2", p + "n3", p + "x")
        nand(p + "x", carry, p + "n4")
        nand(p + "x", p + "n4", p + "n5")
        nand(carry, p + "n4", p + "n6")
        nand(p + "n5", p + "n6", s)
        nand(p + "n4", p + "n1", cout)
        carry = cout
    io.append(carry)
    return types, nets, [n for n in io if n in nets]


def mesh_layout(n_logical, seed, rho=1.0, jitter=0.3):
    """Approximate mesh of 2 * n_logical physical components, half pMOS and half nMOS, randomly typed and perturbed."""
    rng = random.Random(seed)
    n_phys = 2 * n_logical
    side = math.ceil(math.sqrt(n_phys))
    cells = [(r, c) for r in range(side) for c in range(side)][:n_phys]
    kinds = [P] * (n_phys // 2) + [N] * (n_phys - n_phys // 2)
    rng.shuffle(kinds)
    pos = [((c + 0.5 + rng.uniform(-jitter, jitter)) * rho, (r + 0.5 + rng.uniform(-jitter, jitter)) * rho) for r, c in cells]
    return {"pos": pos, "kind": kinds, "cell": cells, "side": side, "width": side * rho, "rho": rho}


def io_positions(io_nets, width):
    """Fixed I/O pins spread evenly around the substrate perimeter."""
    out, m = {}, len(io_nets)
    for i, net in enumerate(io_nets):
        d = 4 * width * i / m
        side, off = int(d // width), d % width
        out[net] = [(off, 0.0), (width, off), (width - off, width), (0.0, width - off)][side]
    return out


def mst_length(points):
    n = len(points)
    if n < 2:
        return 0.0
    best = [math.inf] * n
    used = [False] * n
    best[0], total = 0.0, 0.0
    for _ in range(n):
        u = min((i for i in range(n) if not used[i]), key=best.__getitem__)
        used[u] = True
        total += best[u]
        ux, uy = points[u]
        for v in range(n):
            if not used[v]:
                d = math.hypot(points[v][0] - ux, points[v][1] - uy)
                if d < best[v]:
                    best[v] = d
    return total


class Placement:
    def __init__(self, types, nets, io_nets, layout):
        self.types, self.layout = types, layout
        self.io = io_positions(io_nets, layout["width"])
        self.nets = {k: v for k, v in nets.items() if len(v) + (k in self.io) < MAX_NET_PINS}
        self.ignored_nets = sorted(set(nets) - set(self.nets))
        self.nets_of = [[] for _ in types]
        for name, members in self.nets.items():
            for t in set(members):
                self.nets_of[t].append(name)
        self.by_cell = {cell: i for i, cell in enumerate(layout["cell"])}
        self.where = [None] * len(types)
        self.occupant = [None] * len(layout["pos"])

    def assign(self, mapping):
        self.occupant = [None] * len(self.layout["pos"])
        self.where = list(mapping)
        for t, ph in enumerate(mapping):
            self.occupant[ph] = t
        self.cost_of = {k: self.net_cost(k) for k in self.nets}
        self.total = sum(self.cost_of.values())

    def net_cost(self, name):
        pts = [self.layout["pos"][self.where[t]] for t in self.nets[name]]
        if name in self.io:
            pts.append(self.io[name])
        return mst_length(pts)

    def psi_r(self):
        return sum(self.net_cost(k) for k in self.nets) / self.layout["rho"]


def random_mapping(types, layout, rng):
    pools = {P: [i for i, k in enumerate(layout["kind"]) if k == P], N: [i for i, k in enumerate(layout["kind"]) if k == N]}
    for pool in pools.values():
        rng.shuffle(pool)
    return [pools[k].pop() for k in types]


def bfs_order(types, nets, io_nets):
    """Transistors in breadth-first order over shared nets, starting from the I/O nets (power nets skipped)."""
    of = [[] for _ in types]
    for name, members in nets.items():
        if len(members) < MAX_NET_PINS:
            for t in members:
                of[t].append(name)
    seen, order, q = set(), [], deque()
    for net in io_nets:
        for t in nets.get(net, []):
            if t not in seen:
                seen.add(t); q.append(t)
    for start in range(len(types)):
        if start not in seen:
            seen.add(start); q.append(start)
        while q:
            t = q.popleft()
            order.append(t)
            for name in of[t]:
                for u in nets[name]:
                    if u not in seen and len(nets[name]) < MAX_NET_PINS:
                        seen.add(u); q.append(u)
    return order


def serpentine_mapping(types, nets, io_nets, layout):
    """Warm start: the BFS order of logical transistors laid along a boustrophedon walk of same-type physical sites."""
    walk = sorted(range(len(layout["cell"])), key=lambda i: (layout["cell"][i][0], layout["cell"][i][1] if layout["cell"][i][0] % 2 == 0 else -layout["cell"][i][1]))
    sites = {P: [i for i in walk if layout["kind"][i] == P], N: [i for i in walk if layout["kind"][i] == N]}
    order = bfs_order(types, nets, io_nets)
    need = {P: sum(1 for t in types if t == P), N: sum(1 for t in types if t == N)}
    seen = {P: 0, N: 0}
    mapping = [None] * len(types)
    for t in order:
        k = types[t]
        mapping[t] = sites[k][seen[k] * len(sites[k]) // need[k]]
        seen[k] += 1
    return mapping


def anneal(pl, iterations, rng, t0=None, t_scale=1.0, progress=None):
    """Algorithm 1 style SA: random same-type move or swap within a shrinking radius; incremental MST cost."""
    lay = pl.layout
    side, rho = lay["side"], lay["rho"]
    if t0 is None:
        t0 = calibrate_t0(pl, rng)
    t0 *= t_scale
    t_end = t0 * 1e-4
    k_t = (t_end / t0) ** (1.0 / max(iterations, 1))
    span = math.log(t0 / t_end)
    temp, accepted = t0, 0
    n_log = len(pl.types)
    for it in range(iterations):
        frac = math.log(temp / t_end) / span if span > 0 else 0.0
        radius = max(1.5, frac * side)
        t = rng.randrange(n_log)
        src = pl.where[t]
        r0, c0 = lay["cell"][src]
        dst = None
        for _ in range(8):
            r = r0 + rng.randint(-int(radius), int(radius))
            c = c0 + rng.randint(-int(radius), int(radius))
            cand = pl.by_cell.get((r, c))
            if cand is not None and cand != src and lay["kind"][cand] == lay["kind"][src]:
                dst = cand
                break
        if dst is not None:
            other = pl.occupant[dst]
            touched = set(pl.nets_of[t]) | (set(pl.nets_of[other]) if other is not None else set())
            old = sum(pl.cost_of[k] for k in touched)
            pl.where[t] = dst
            if other is not None:
                pl.where[other] = src
            new_costs = {k: pl.net_cost(k) for k in touched}
            delta = sum(new_costs.values()) - old
            if delta <= 0 or rng.random() < math.exp(-delta / temp):
                pl.occupant[dst], pl.occupant[src] = t, other
                pl.cost_of.update(new_costs)
                pl.total += delta
                accepted += 1
            else:
                pl.where[t] = src
                if other is not None:
                    pl.where[other] = dst
        temp *= k_t
        if progress and (it + 1) % max(1, iterations // 10) == 0:
            progress(it + 1, pl.total / rho)
    return {"accepted": accepted, "t0": t0}


def calibrate_t0(pl, rng, samples=200):
    """T0 such that an average uphill move from the start state is accepted with probability 0.5."""
    lay, ups = pl.layout, []
    for _ in range(samples):
        t = rng.randrange(len(pl.types))
        src = pl.where[t]
        same = [i for i in range(len(lay["kind"])) if lay["kind"][i] == lay["kind"][src] and i != src]
        dst = rng.choice(same)
        other = pl.occupant[dst]
        touched = set(pl.nets_of[t]) | (set(pl.nets_of[other]) if other is not None else set())
        old = sum(pl.cost_of[k] for k in touched)
        pl.where[t] = dst
        if other is not None:
            pl.where[other] = src
        new = sum(pl.net_cost(k) for k in touched)
        pl.where[t] = src
        if other is not None:
            pl.where[other] = dst
        if new > old:
            ups.append(new - old)
    return (sum(ups) / len(ups)) / math.log(2) if ups else 1.0


def run_instance(bits, layout_seed, sa_seed, budget_frac, start):
    """One placement run. budget_frac multiplies N^2 (N = logical transistors); start is 'random' or 'warm'."""
    types, nets, io_nets = ripple_adder(bits)
    lay = mesh_layout(len(types), layout_seed)
    pl = Placement(types, nets, io_nets, lay)
    rng = random.Random(sa_seed)
    pl.assign(random_mapping(types, lay, rng))
    t0 = calibrate_t0(pl, random.Random(sa_seed + 7919))
    if start == "warm":
        pl.assign(serpentine_mapping(types, nets, io_nets, lay))
        scale = WARM_T_SCALE
    else:
        scale = 1.0
    initial = pl.psi_r()
    iters = int(round(budget_frac * len(types) ** 2))
    info = anneal(pl, iters, rng, t0=t0, t_scale=scale)
    return {"bits": bits, "n_logical": len(types), "n_physical": len(lay["pos"]), "nets_used": len(pl.nets),
            "nets_ignored": pl.ignored_nets, "layout_seed": layout_seed, "sa_seed": sa_seed, "start": start,
            "budget_frac": budget_frac, "iterations": iters, "psi_r_initial": initial, "psi_r": pl.psi_r(),
            "accepted": info["accepted"], "t0": info["t0"]}


WARM_T_SCALE = 0.05
