"""Exhaust every one-bridge move and target rank permutation for four donors."""
from itertools import combinations, permutations

from verify_palettes import signature


def parse(text):
    return tuple((int(word[0]), int(word[1])) for word in text.split())


SPIDER = parse("01 02 03 14 25 36")
WITNESSES = [
    ("01 02 03 04 15 26", "0264513", 2),
    ("01 02 03 14 15 26", "0364251", 2),
    ("01 02 03 14 25 46", "0456321", 3),
    ("01 02 13 24 35 46", "1564023", 4),
]


def colors(edges, ranks):
    return tuple(abs(ranks[a] - ranks[b]) for a, b in edges)


def reattachments(edges):
    for slot, (a, b) in enumerate(edges):
        forest = edges[:slot] + edges[slot+1:]
        shore = {a}
        for _ in range(6):
            for x, y in forest:
                if x in shore or y in shore:
                    shore.update((x, y))
        for x, y in combinations(range(7), 2):
            if (x in shore) != (y in shore) and (x, y) != (a, b):
                yield edges[:slot] + ((x, y),) + edges[slot+1:]


def main():
    target_shape = signature(7, SPIDER)
    eligible = {signature(7, e) for e in reattachments(SPIDER)} - {target_shape}
    assert eligible == {signature(7, parse(e)) for e, _, _ in WITNESSES}
    assert len(eligible) == 4
    all_lengths = set(range(1, 7))
    assignments = list(permutations(range(7)))
    for edge_text, rank_text, expected_moves in WITNESSES:
        edges = parse(edge_text)
        ranks = tuple(map(int, rank_text))
        assert set(ranks) == set(range(7))
        original = colors(edges, ranks)
        assert set(original) == all_lengths
        allowed = set()
        unit = original.index(1)
        for i in range(6):
            row = list(original)
            row[unit], row[i] = row[i], row[unit]
            allowed.add(tuple(row))
        moves = [e for e in reattachments(edges) if signature(7, e) == target_shape]
        assert len(moves) == expected_moves
        for e in moves:
            assert all(colors(e, f) not in allowed for f in assignments)
        print(rank_text, len(moves), len(moves) * len(assignments))
    terminal = {row[-1] for f in assignments
                if set(row := colors(SPIDER, f)) == all_lengths}
    assert terminal == all_lengths
    print("Lengths on prescribed terminal edge 36:", sorted(terminal))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable checks.")
    main()
