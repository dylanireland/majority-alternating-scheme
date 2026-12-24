#!/usr/bin/env python3
"""One vote for every ranking in a Condorcet domain: a check from the definitions.

A ranking of the candidates 1, ..., n is a tuple, first choice first. The letter k exchanges the entries in the
positions k and k+1 of a ranking. The word (c_odd c_even)^p has 2p factors: c_odd is the product of the letters
1, 3, 5, ... below n, and c_even is the product of the letters 2, 4, 6, ... below n. Two neighboring letters j and k
of a word may change places if |j - k| >= 2. The domain D(n,p) consists of all rankings that arise from 1 2 ... n
when one reads the beginning of a word that one can get from (c_odd c_even)^p by such changes.

The program gives one vote to every ranking in D(n,p), counts the votes for every pair of candidates, and checks:
  the example  the nine rankings for n = 4 in the introduction and their tally;
  Theorem 2    for 3 <= n <= 14 and all p <= n/2 there are no ties, and more than half of the votes put a before b
               exactly if a stands before b in the ranking u that the first p factors of the word give;
  n = 2        the two rankings 12 and 21 give a tie;
  Corollary 3  the majority relation of the alternating scheme for even n <= 14;
  the domain   for n = 4, 6, 8 and p = n/2 it is the alternating scheme as Fishburn defined it, and for n <= 8 there
               are no three candidates that stand in the orders abc, bca, cab in three of its rankings.
Nothing from the proof is used. Python 3.8 or later, no packages. The last line has to be CONFIRMED.
"""
import itertools

LARGEST_N = 14


def fail(text):
    raise SystemExit("ERROR: " + text)


def word(n, number_of_factors):
    letters = []
    for f in range(number_of_factors):
        letters += [k for k in range(1, n) if k % 2 == (f + 1) % 2]
    return tuple(letters)


def read(n, letters):
    ranking = list(range(1, n + 1))
    for k in letters:
        ranking[k - 1], ranking[k] = ranking[k], ranking[k - 1]
    return tuple(ranking)


def domain_from_all_words(n, start):
    """the definition, word for word: list all words, read every beginning of every word"""
    seen, todo, rankings = {start}, [start], set()
    while todo:
        w = todo.pop()
        for length in range(len(w) + 1):
            rankings.add(read(n, w[:length]))
        for i in range(len(w) - 1):
            if abs(w[i] - w[i + 1]) >= 2:
                changed = w[:i] + (w[i + 1], w[i]) + w[i + 2:]
                if changed not in seen:
                    seen.add(changed)
                    todo.append(changed)
    return rankings, len(seen)


def domain_letter_by_letter(n, letters):
    """the same set, faster: a letter can be the next one if all earlier letters that must stay before it were read"""
    must_be_read = []
    for i, k in enumerate(letters):
        must_be_read.append(sum(1 << j for j in range(i) if abs(letters[j] - k) <= 1))
    found = {0: tuple(range(1, n + 1))}
    todo = [0]
    while todo:
        used = todo.pop()
        ranking = found[used]
        for i, k in enumerate(letters):
            if not used >> i & 1 and must_be_read[i] & ~used == 0:
                more = used | 1 << i
                if more not in found:
                    r = list(ranking)
                    r[k - 1], r[k] = r[k], r[k - 1]
                    found[more] = tuple(r)
                    todo.append(more)
    return set(found.values())


def tally(n, rankings):
    """votes[a, b] is the number of rankings with a before b"""
    votes = {(a, b): 0 for a in range(1, n + 1) for b in range(1, n + 1) if a != b}
    for r in rankings:
        for pair in itertools.combinations(r, 2):
            votes[pair] += 1
    return votes


def alternating_scheme(n):
    """for all i < j < k: j is not the last of the three if j is even, and not the first of the three if j is odd"""
    scheme = set()
    for r in itertools.permutations(range(1, n + 1)):
        place = {c: x for x, c in enumerate(r)}
        for i, j, k in itertools.combinations(range(1, n + 1), 3):
            if j % 2 == 0 and place[j] > place[i] and place[j] > place[k]:
                break
            if j % 2 == 1 and place[j] < place[i] and place[j] < place[k]:
                break
        else:
            scheme.add(r)
    return scheme


def has_condorcet_pattern(n, rankings):
    for three in itertools.combinations(range(1, n + 1), 3):
        orders = {tuple(c for c in r if c in three) for r in rankings}
        a, b, c = three
        if {(a, b, c), (b, c, a), (c, a, b)} <= orders or {(a, c, b), (c, b, a), (b, a, c)} <= orders:
            return True
    return False


def text(ranking):
    return "".join(map(str, ranking)) if len(ranking) < 10 else " ".join(map(str, ranking))


def check_example():
    nine = "1234 2134 1243 2143 2413 4213 2431 4231 4321".split()
    rankings = domain_from_all_words(4, word(4, 4))[0]
    if {text(r) for r in rankings} != set(nine):
        fail("the nine rankings for n = 4")
    votes = tally(4, rankings)
    print("The nine rankings for n = 4:", ", ".join(nine))
    table = {(1, 2): (2, 7), (1, 3): (6, 3), (1, 4): (4, 5), (2, 3): (8, 1), (2, 4): (6, 3), (3, 4): (2, 7)}
    for (a, b), (first, second) in table.items():
        if (votes[a, b], votes[b, a]) != (first, second):
            fail("the tally for n = 4")
        print("  candidates %d and %d: %d rankings have %d first, %d have %d first" % (a, b, first, a, second, b))


def check_theorem(n, p):
    letters = word(n, 2 * p)
    ranking = list(range(1, n + 1))
    for k in letters:
        if ranking[k - 1] > ranking[k]:
            fail("a pair is exchanged twice, n = %d, p = %d" % (n, p))
        ranking[k - 1], ranking[k] = ranking[k], ranking[k - 1]
    rankings = domain_letter_by_letter(n, letters)
    if n <= 6 and domain_from_all_words(n, letters)[0] != rankings:
        fail("the two ways to find the domain, n = %d, p = %d" % (n, p))
    votes = tally(n, rankings)
    u = read(n, word(n, p))
    place = {c: x for x, c in enumerate(u)}
    smallest_lead = len(rankings)
    for a, b in itertools.combinations(range(1, n + 1), 2):
        lead = votes[a, b] - votes[b, a]
        if lead == 0:
            return rankings, u, 0
        if (lead > 0) != (place[a] < place[b]):
            fail("the majority relation is not u, n = %d, p = %d, candidates %d and %d" % (n, p, a, b))
        smallest_lead = min(smallest_lead, abs(lead))
    return rankings, u, smallest_lead


def check_corollary(n, u):
    """an even candidate j has the place d + 1/2 and an odd one the place n + 1/2 - d, where d = |j - (n+1)/2|"""
    for j in range(1, n + 1):
        twice_d = abs(2 * j - n - 1)
        place = (twice_d + 1) // 2 if j % 2 == 0 else (2 * n + 1 - twice_d) // 2
        if u[place - 1] != j:
            fail("Corollary 3 for n = %d, candidate %d" % (n, j))


def main():
    check_example()
    rankings, u, lead = check_theorem(2, 1)
    if rankings != {(1, 2), (2, 1)} or lead != 0:
        fail("n = 2")
    print("n = 2, p = 1: the rankings are 12 and 21, and there is a tie")
    cases = 0
    for n in range(3, LARGEST_N + 1):
        for p in range(1, n // 2 + 1):
            rankings, u, lead = check_theorem(n, p)
            if lead == 0:
                fail("a tie for n = %d, p = %d" % (n, p))
            cases += 1
            note = ""
            if 2 * p == n:
                check_corollary(n, u)
                note = " (alternating scheme)"
                if n <= 8 and alternating_scheme(n) != rankings:
                    fail("the domain is not the alternating scheme, n = %d" % n)
            if n <= 8 and has_condorcet_pattern(n, rankings):
                fail("not a Condorcet domain, n = %d, p = %d" % (n, p))
            print("n = %d, p = %d%s: %d rankings, no ties, majority relation %s, smallest lead %d"
                  % (n, p, note, len(rankings), text(u), lead), flush=True)
    print("Theorem 2 holds in all %d cases with 3 <= n <= %d" % (cases, LARGEST_N))
    print("CONFIRMED")


main()
