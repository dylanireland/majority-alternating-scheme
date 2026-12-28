# The majority relation of Fishburn's alternating scheme

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

The paper is on Hexagon: [hexagon:2612.10451](https://hexagonmath.org/2612.10451).

Majority voting can run in circles. There are sets of rankings for which this never happens, no matter who votes
for what. If every ranking in such a set gets exactly one vote, which ranking does the majority produce? In 2025
V. Reiner and B. E. Tenner conjectured the answer for a family of such sets [1]. The paper in this repository,
[paper.tex](paper.tex), proves it.

## The question

Three voters rank three candidates as 123, 231 and 312, first choice first. Then a majority prefers 1 to 2, a
majority prefers 2 to 3, and a majority prefers 3 to 1. This is Condorcet's paradox.

P. Fishburn found a simple rule that makes it impossible [2]. Number the candidates from 1 to n and allow only
rankings with this property: whenever you take three candidates i < j < k, then j is not the last of the three if
j is even, and j is not the first of the three if j is odd. For four candidates nine rankings remain:

    1234  2134  1243  2143  2413  4213  2431  4231  4321

If each of them gets one vote, the result is

| candidates | 1, 2 | 1, 3 | 1, 4 | 2, 3 | 2, 4 | 3, 4 |
| --- | --- | --- | --- | --- | --- | --- |
| votes for the first of the two | 2 | 6 | 4 | 8 | 6 | 2 |
| votes for the second of the two | 7 | 3 | 5 | 1 | 3 | 7 |

So 2 beats everybody, 4 beats 1 and 3, and 1 beats 3. The majority produces the ranking 2413, without any tie.

## The answer

For every even number n of candidates from 4 on there are no ties, and all even candidates come before all odd
ones. The even candidates are sorted by their distance from the middle, the nearest one first. The odd ones are
sorted in the same way, but the nearest one is last. For eight candidates the ranking is 46281735.

The conjecture is about more sets than these. Start with the ranking 1 2 3 ... n. In the first round exchange the
candidates in the places 1 and 2, those in the places 3 and 4, and so on. In the second round exchange those in
the places 2 and 3, 4 and 5, and so on. Go on like this for 2p rounds, where 2p is at most n. An exchange may be
made earlier or later than its round says, as long as the exchanges that touch one of its two places keep their
order. All rankings that can occur on the way form the set. For 2p = n this is the set of Fishburn.

The conjecture says: if every ranking in the set gets one vote, then the majority produces the ranking at half
time, after the first p rounds. This is true for every n from 3 on. (For n = 2 the set consists of 12 and 21, and
there is a tie.)

## The idea of the proof

Draw every exchange as a point, one row of points for each round, and connect the points in neighboring rows that
have a place in common. A ranking in the set is a cut through this picture: the exchanges below the cut have been
made, those above it have not. So the question is which points lie below more than half of all cuts.

If the number of rows is odd, the picture is symmetric about its middle row, and a point in this row lies below
exactly half of the cuts. This is why there are ties for an odd number of rounds, a case that Reiner and Tenner
had solved. With an even number of rows the picture is not symmetric. But it becomes symmetric if one more row is
added at the top, and also if one more row is added at the bottom. A classical inequality tells in which
direction the half moves when the additional row is taken away. The row at the top decides the upper half of the
picture, and the row at the bottom decides the lower half.

The paper also has a formula for the exact number of votes for every pair of candidates. It counts walks back and
forth on a line of 2p + 2 points, and it gives a second proof without the inequality.

## Check it

    python3 verify.py

This needs Python 3.8 or later and no other packages, and it takes about ten seconds. The last line has to be
CONFIRMED. The program finds all rankings of the sets for 3 to 14 candidates, counts the votes for every pair, and
compares the result with the ranking at half time. It uses nothing from the proof.

    python3 second_check.py

This takes less than half a minute, shares no code with the first program, and checks the steps of the proofs and
the formula. Both programs run on GitHub after every change. They cover only small cases. That the statement holds
for every n rests on the proofs, which do not use them.

## Earlier work

- V. Reiner and B. E. Tenner [1] stated the conjecture and solved the case of an odd number of rounds. The lemma
  about symmetric pictures is theirs.
- P. Fishburn [2] introduced the alternating scheme. A. Galambos and V. Reiner [3] described it by exchanges and
  found a formula for its size. V. I. Danilov, A. V. Karzanov and G. Koshevoy [4] study these sets as tilings.
- The inequality goes back to T. E. Harris and D. J. Kleitman. The paper uses it in the form of C. M. Fortuin,
  P. W. Kasteleyn and J. Ginibre [5].

How the work was made is stated in the Acknowledgments of the paper.

## What stays open

Reiner and Tenner also ask how the results of two sets are related if their pictures differ by one local change
in the interior (Question 6.1 in [1]). The method here only treats changes at the top and at the bottom.

## References

1. V. Reiner and B. E. Tenner, [Majority relations for Condorcet domains of tiling
   type](https://arxiv.org/abs/2509.19614v1), preprint, version 1, September 2025. Conjecture 4.5.
2. P. Fishburn, [Acyclic sets of linear orders](https://doi.org/10.1007/s003550050055), *Social Choice and
   Welfare* 14 (1997), 113-124.
3. A. Galambos and V. Reiner, [Acyclic sets of linear orders via the Bruhat
   orders](https://doi.org/10.1007/s00355-007-0228-1), *Social Choice and Welfare* 30 (2008), 245-264.
4. V. I. Danilov, A. V. Karzanov and G. Koshevoy, [Condorcet domains of tiling
   type](https://arxiv.org/abs/1011.2888), *Discrete Applied Mathematics* 160 (2012), 933-940.
5. C. M. Fortuin, P. W. Kasteleyn and J. Ginibre, [Correlation inequalities on some partially ordered
   sets](https://doi.org/10.1007/BF01651330), *Communications in Mathematical Physics* 22 (1971), 89-103.

The paper has the full list of references.

## License and citation

Programs: MIT License. Paper and text: CC BY 4.0. See [LICENSE](LICENSE) and
[LICENSE-TEXT.md](LICENSE-TEXT.md). To cite this work, use [CITATION.cff](CITATION.cff) or the "Cite this
repository" button on GitHub.
