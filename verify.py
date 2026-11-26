"""Construct and replay buffered exchange chains from the canonical star."""
from itertools import product
from sys import argv


def components(m, edges):
    parent = list(range(m+1))
    def root(x):
        while x != parent[x]:
            x = parent[x]
        return x
    for x,y in edges:
        parent[root(x)] = root(y)
    return [root(x) for x in range(m+1)]


def next_edge(m, length, edges):
    parts = components(m, edges)
    return next((x,x+length) for x in range(m-length+1)
                if parts[x] != parts[x+length])


def route(a, b):
    if a == b:
        return
    m = len(a)
    d = max(i+1 for i in range(m) if a[i] != b[i])
    if d == 1:
        yield b
        return
    union = list(a[d-1:]) + [b[d-1]]
    common = []
    for s in range(d-1,1,-1):
        edge = next_edge(m,s,union)
        union.append(edge)
        common.append(edge)
    def completion(suffix):
        forest = tuple(reversed(common)) + suffix
        return (next_edge(m,1,forest),) + forest
    left = completion(a[d-1:])
    right = completion(b[d-1:])
    yield from route(a,left)
    yield right
    yield from route(right,b)


def verify(m):
    star = tuple((0,d) for d in range(1,m+1))
    num = moves = 0
    for starts in product(*(range(m+1-d) for d in range(1,m+1))):
        target = tuple((x,x+d) for d,x in enumerate(starts,1))
        if len(set(components(m,target))) != 1:
            continue
        num += 1
        state = star
        fixed_from = max((i + 1 for i in range(m) if star[i] != target[i]), default=0)
        for new in route(star,target):
            assert new[fixed_from:] == target[fixed_from:]
            assert len(set(components(m,new))) == 1
            assert [v-u for u,v in new] == list(range(1,m+1))
            assert sum(x != y for x,y in zip(state[1:],new[1:])) <= 1
            assert state != new
            state = new
            moves += 1
        assert state == target
    return num,moves


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so all verification checks are enabled.")
    for m in range(1,int(argv[1])+1):
        print(m,*verify(m),flush=True)
