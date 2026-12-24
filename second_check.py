#!/usr/bin/env python3
"""Second check: the steps of the proofs, the formula for the tally, and the statements on other heaps.

It shares no code with verify.py. A heap is a list of elements (k, t): the letter k in the factor with the number t,
where the factors are numbered from 0 and k + t is odd. (k, t) <= (k', t') means |k - k'| <= t' - t. An order ideal
is a set that contains with every element all smaller ones. All comparisons use whole numbers.

  1. The order above is the order of the heap of the word (transitive closure), and the rankings correspond to the
     order ideals; the tally of every pair is the number from Theorem 7 (3 <= n <= 11, all p <= n/2).
  2. Theorem 7 gives Proposition 4 for all 3 <= n <= 60 and 1 <= p <= n, the numbers W(m,h) are symmetric and grow
     towards the middle, and for p = n/2 the number of rankings is the known size of the alternating scheme.
  3. Lemmas 5 and 6 for random posets, and the two completions that are used in Section 3.
  4. Proposition 8 for random posets with a fold, the example of the chain with two elements, and the words that
     end with a part of the factor c_even.
Python 3.8 or later, no packages. The last line has to be CONFIRMED.
"""
import random
from math import comb


def strip(n, low, high):
    """all (k, t) with low <= t <= high, the lower ones first"""
    return [(k, t) for t in range(low, high + 1) for k in range(1, n) if (k + t) % 2 == 1]


def smaller(x, y):
    return x != y and abs(x[0] - y[0]) <= y[1] - x[1]


def ideals(elements, less):
    """all order ideals as bit masks; no element may come after a larger one"""
    found = [0]
    for i, x in enumerate(elements):
        below = sum(1 << j for j in range(i) if less(elements[j], x))
        found += [ideal | 1 << i for ideal in found if ideal & below == below]
    return found


def counts(elements, less):
    """the number of order ideals, and for every element the number of those that contain it"""
    family = ideals(elements, less)
    return len(family), {x: sum(ideal >> i & 1 for ideal in family) for i, x in enumerate(elements)}


def walk_numbers(p, steps):
    """W[m][h]: walks with m steps on the path 0, 1, ..., 2p+1 that start at h"""
    rows = [[1] * (2 * p + 2)]
    for _ in range(steps):
        old = [0] + rows[-1] + [0]
        rows.append([old[h] + old[h + 2] for h in range(2 * p + 2)])
    return rows


def tally_from_walks(n, p, rows):
    total = sum(rows[n - 2])
    assert total % 2 == 0
    votes = {}
    for k, t in strip(n, 0, 2 * p - 1):
        votes[k, t] = sum(rows[k - 1][h] * rows[n - 1 - k][h] for h in range(t + 2, 2 * p + 2, 2))
    return total // 2, votes


def part_one():
    cases = 0
    for n in range(3, 12):
        for p in range(1, n // 2 + 1):
            heap = strip(n, 0, 2 * p - 1)
            if n <= 8:
                above = {x: {y for y in heap if x[1] < y[1] and abs(x[0] - y[0]) <= 1} for x in heap}
                for x in reversed(heap):
                    above[x] |= {z for y in list(above[x]) for z in above[y]}
                assert all((y in above[x]) == smaller(x, y) for x in heap for y in heap)
            # the pair that a letter exchanges: the candidates in its two positions when its factor begins
            row, pair = list(range(1, n + 1)), {}
            for t in range(2 * p):
                if t == p:
                    u = tuple(row)
                now = [x for x in heap if x[1] == t]
                for k, _ in now:
                    pair[k, t] = (row[k - 1], row[k])
                    assert row[k - 1] < row[k]
                for k, _ in now:
                    row[k - 1], row[k] = row[k], row[k - 1]
            assert len(set(pair.values())) == len(heap)
            votes = dict.fromkeys(heap, 0)
            rankings = set()
            for ideal in ideals(heap, smaller):
                r = list(range(1, n + 1))
                for i, (k, t) in enumerate(heap):
                    if ideal >> i & 1:
                        r[k - 1], r[k] = r[k], r[k - 1]
                rankings.add(tuple(r))
                place = {c: i for i, c in enumerate(r)}
                exchanged = {(a, b) for b in place for a in range(1, b) if place[b] < place[a]}
                assert exchanged == {pair[x] for i, x in enumerate(heap) if ideal >> i & 1}
                for i, x in enumerate(heap):
                    votes[x] += ideal >> i & 1
            total, formula = tally_from_walks(n, p, walk_numbers(p, n))
            assert total == len(rankings) == len(ideals(heap, smaller)), (n, p)
            assert formula == votes, (n, p)
            place = {c: i for i, c in enumerate(u)}
            for x, (a, b) in pair.items():
                assert (place[b] < place[a]) == (x[1] <= p - 1)
            cases += 1
    print("1. heap, rankings and formula for the tally agree for all %d pairs n, p with 3 <= n <= 11" % cases)


def part_two():
    cases = 0
    for n in range(3, 61):
        for p in range(1, n + 1):
            rows = walk_numbers(p, n)
            for m, row in enumerate(rows):
                assert row == row[::-1]
                assert all(row[h - 1] <= row[h] for h in range(1, p + 1))
                assert m == 0 or row[0] < row[1]
            total, votes = tally_from_walks(n, p, rows)
            for (k, t), v in votes.items():
                assert 2 * v > total if t <= p - 1 else 2 * v < total, (n, p, k, t)
            if 2 * p == n:
                assert 2 * total == (n + 3) * 2 ** (n - 2) - (2 * n - 3) * comb(n - 2, p - 1)
            cases += 1
    rows = walk_numbers(2, 4)
    assert rows[1] == [1, 2, 2, 2, 2, 1] and rows[2] == [2, 3, 4, 4, 3, 2]
    total, votes = tally_from_walks(4, 2, rows)
    assert total == 9 and votes == {(1, 0): 7, (3, 0): 7, (2, 1): 5, (1, 2): 3, (3, 2): 3, (2, 3): 1}
    total, votes = tally_from_walks(2, 1, walk_numbers(1, 2))
    assert total == 2 and votes == {(1, 0): 1}
    print("2. the formula gives Proposition 4 for all %d pairs n, p with 3 <= n <= 60, p <= n; a tie for n = 2" % cases)


def random_order(rng, size):
    density = rng.choice((0.1, 0.25, 0.5))
    rel = [[i < j and rng.random() < density for j in range(size)] for i in range(size)]
    for k in range(size):
        for i in range(k):
            for j in range(k + 1, size):
                rel[i][j] = rel[i][j] or (rel[i][k] and rel[k][j])
    return rel


def part_three(rng):
    tested = strict = 0
    for _ in range(2500):
        size = rng.randint(2, 9)
        rel = random_order(rng, size)
        less = lambda i, j: rel[i][j]
        points = list(range(size))
        whole, inside = counts(points, less)
        # a maximal element is removed: the share of the others does not grow; a minimal one: it does not fall
        for sign, z in ((1, rng.choice([i for i in points if not any(rel[i])])),
                        (-1, rng.choice([j for j in points if not any(rel[i][j] for i in points)]))):
            rest = [i for i in points if i != z]
            whole2, inside2 = counts(rest, less)
            for x in rest:
                difference = sign * (inside[x] * whole2 - inside2[x] * whole)
                comparable = rel[x][z] if sign == 1 else rel[z][x]
                assert difference > 0 if comparable else difference >= 0
                tested += 1
                strict += comparable
    print("3. Lemma 6 holds in %d random cases, with strict inequality in the %d cases where it is claimed" % (tested, strict))
    ties = 0
    for n in range(3, 8):
        for p in range(1, 5 if n < 7 else 4):
            for low, high, middle in ((0, 2 * p, p), (-1, 2 * p - 1, p - 1)):
                whole, inside = counts(strip(n, low, high), smaller)
                for x, number in inside.items():
                    if x[1] == middle:
                        assert 2 * number == whole
                        ties += 1
    print("   Lemma 5 gives exactly one half for all %d elements in the middle of the two completed heaps" % ties)


def folded_poset(rng):
    """a random poset with a horizontal folding symmetry: (i, 0) weakly below the fold, (i, 1) its mirror image"""
    size = rng.randint(1, 5)
    rel = random_order(rng, size)
    on_fold = {i for i in range(size) if not any(rel[i]) and rng.random() < 0.6}
    points = [(i, 0) for i in range(size)] + [(i, 1) for i in reversed(range(size)) if i not in on_fold]
    at_most = lambda i, j: i == j or rel[i][j]

    def less(x, y):
        (i, a), (j, b) = x, y
        if a == b:
            return rel[i][j] if a == 0 else rel[j][i]
        return a == 0 and any(at_most(i, z) and at_most(j, z) for z in range(size))
    return points, less, on_fold


def part_four(rng):
    tested = on = 0
    for _ in range(4000):
        points, less, on_fold = folded_poset(rng)
        seeds = [x for x in points if rng.random() < rng.choice((0.0, 0.1, 0.3))]
        for top in (True, False):
            if top:
                removed = {x for x in points if x in seeds or any(less(s, x) for s in seeds)}
            else:
                removed = {x for x in points if x in seeds or any(less(x, s) for s in seeds)}
            left = [x for x in points if x not in removed]
            whole, inside = counts(left, less)
            for x in left:
                fold = x[0] in on_fold
                if not (fold or x[1] == (1 if top else 0)):
                    continue
                if top:
                    lead, reached = whole - 2 * inside[x], any(less(x, r) for r in removed)
                else:
                    lead, reached = 2 * inside[x] - whole, any(less(r, x) for r in removed)
                assert lead >= 0 and (lead > 0 or (fold and not reached))
                assert lead == 0 or not fold or removed
                tested += 1
                on += fold
    print("4. Proposition 8 holds in %d random cases, %d of them on the fold" % (tested, on))
    chain = lambda i, j: i < j
    assert counts([1, 2], chain) == (3, {1: 2, 2: 1})
    assert counts([1, 2, 3, 4, 5], chain) == (6, {1: 5, 2: 4, 3: 3, 4: 2, 5: 1})
    words = ties = 0
    for n in range(4, 11):
        evens = list(range(2, n, 2))
        for q in range(1, (n - 2) // 2 + 1):
            for chosen in range(1, 2 ** len(evens) - 1):
                part = [k for i, k in enumerate(evens) if chosen >> i & 1]
                heap = strip(n, 0, 2 * q) + [(k, 2 * q + 1) for k in part]
                whole, inside = counts(heap, smaller)
                for (k, t), number in inside.items():
                    lead = 2 * number - whole
                    if t < q:
                        assert lead > 0
                    elif t > q:
                        assert lead < 0
                    else:
                        assert lead >= 0
                        assert lead > 0 or all(abs(k - k2) > q + 1 for k2 in part)
                        ties += lead == 0
                words += 1
    print("   words that end with a part of c_even: right for all %d words with n <= 10, %d ties" % (words, ties))


def main():
    rng = random.Random(20261224)
    part_one()
    part_two()
    part_three(rng)
    part_four(rng)
    print("CONFIRMED")


main()
