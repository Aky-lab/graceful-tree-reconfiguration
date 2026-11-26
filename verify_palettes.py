"""Compute path closure under universal donor transfers preserving shore palettes."""
from collections import defaultdict
def signature(n, edges):
    adj = [[] for _ in range(n)]
    for a,b in edges:
        adj[a].append(b)
        adj[b].append(a)
    def rooted(v, parent):
        return '(' + ''.join(sorted(rooted(w,v) for w in adj[v] if w != parent)) + ')'
    return min(rooted(v,-1) for v in range(n))


def trees_up_to(bound):
    current = [()]
    yield 1,current
    for n in range(2,bound+1):
        unique = {}
        for edges in current:
            for parent in range(n-1):
                new = edges + ((parent,n-1),)
                unique.setdefault(signature(n,new),new)
        current = list(unique.values())
        yield n,current


def labelings(n,E,siblings=()):
    adj=[[] for _ in range(n)]
    for a,b in E:adj[a].append(b);adj[b].append(a)
    root=max(range(n),key=lambda v:len(adj[v]));order=[root];seen={root};parent={}
    while len(order)<n:
        v,w=max(((v,w) for v in order for w in adj[v] if w not in seen),key=lambda z:len(adj[z[1]]))
        parent[w]=v;seen.add(w);order.append(w)
    siblings=set(siblings);f=[-1]*n
    def rec(i,used,colors):
        if i==n:yield tuple(f);return
        v=order[i]
        for x in range(n):
            if used>>x&1:continue
            # Complement can reverse the sibling ordering; for safety do not
            # combine these two reductions by restricting the root label.
            if v in siblings and any(f[w]>=0 and ((w<v and f[w]>=x) or (w>v and f[w]<=x)) for w in siblings):continue
            d=abs(x-f[parent[v]]) if i else 0
            if i and colors>>d&1:continue
            f[v]=x
            yield from rec(i+1,used|(1<<x),colors|(1<<d))
            f[v]=-1
    yield from rec(0,0,0)





def audit(n, trees, leaves_only=False):
    cuts = []
    admissible = defaultdict(set)
    owner = {}
    for i,edges in enumerate(trees):
        adj = [[] for _ in range(n)]
        for x,y in edges:
            adj[x].append(y); adj[y].append(x)
        def rooted(v,prev,allowed):
            return '('+''.join(sorted(rooted(w,v,allowed) for w in adj[v] if w!=prev and w in allowed))+')'
        def collect(v,prev):
            return {v}.union(*(collect(w,v) for w in adj[v] if w!=prev))
        info = []
        for j,(x,y) in enumerate(edges):
            A = collect(x,y)
            B = set(range(n))-A
            if leaves_only and min(len(A),len(B))>1:
                continue
            L = {rooted(v,-1,A) for v in A}
            R = {rooted(v,-1,B) for v in B}
            key = (rooted(x,-1,A),rooted(y,-1,B))
            assert owner.get(key,i) == i and owner.get(key[::-1],i) == i
            owner[key] = owner[key[::-1]] = i
            info.append((j,[k for k,(a,b) in enumerate(edges) if a in A and b in A],
                         key,[(a,b) for a in L for b in R]))
        cuts.append(info)
    rows = []
    full = (1<<n)-2
    for i,edges in enumerate(trees):
        patterns = set()
        for f in labelings(n,edges):
            ds = tuple(abs(f[x]-f[y]) for x,y in edges)
            row = []
            for j,I,key,_ in cuts[i]:
                d = ds[j]
                mask = sum(1<<ds[k] for k in I)
                admissible[key].add((d,mask))
                admissible[key[::-1]].add((d,full^mask^(1<<d)))
                row.append((d,mask))
            patterns.add(tuple(row))
        assert patterns, "An empty donor labeling set would make the universal test vacuous"
        rows.append(patterns)
    successors = []
    for i,patterns in enumerate(rows):
        good = set(range(len(trees)))-{i}
        for row in patterns:
            supported = {owner[key] for obs,entry in zip(row,cuts[i]) for key in entry[3]
                         if obs in admissible[key]}
            good &= supported
            if not good:
                break
        successors.append(good)
    path = next(i for i,E in enumerate(trees)
                if all(sum(v in edge for edge in E)<=2 for v in range(n)))
    reached = {path}
    while True:
        new = reached.union(*(successors[i] for i in reached))
        if new==reached:
            break
        reached=new
    return len(reached)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable checks.")
    counts = (1, 1, 1, 2, 3, 6, 11, 23, 47, 106)
    for n, trees in trees_up_to(10):
        reached = audit(n, trees)
        print(n, len(trees), reached, flush=True)
        assert len(trees) == reached == counts[n-1]
