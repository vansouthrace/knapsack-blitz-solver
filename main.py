#!/usr/bin/env python3
"""Exact 0/1 knapsack solver for the make.fun '0/1 Knapsack Blitz' bounty.

Reads the single batch file in /input/ and writes one answer per case to
/output/<id>.out.  Python 3.13, standard library only, no network.

For each case the solver picks the cheapest exact method the case's bounds
allow (every case meets at least one of them):

  * every usable item fits            -> the sum of their values
  * small capacity (n*W <= 2e6, W small) -> DP over capacities
  * small total value (n*sumV <= 2e6)   -> DP over values (min weight)
  * anything else                        -> sparse Pareto frontier of
                                            nondominated (weight, value)
                                            pairs, the workhorse method,
                                            guarded by a size limit; if
                                            the frontier ever explodes the
                                            case falls back to an exact
                                            method its bounds guarantee
                                            (DP over capacities when
                                            n*W <= 2e6, else meet in the
                                            middle for n <= 40)

Items heavier than W can never be taken and items of value 0 can never
help, so both are dropped up front.  N = 0, W = 0, duplicate items and
exact fits are all handled by the same code paths.
"""

import os
from bisect import bisect_right

CAP = 2_000_000        # bound the brief guarantees for the DP methods
SMALL_W = 300          # capacities at or below this favour the DP loop
MITM_MAX = 40          # meet in the middle is only feasible for small n
FRONTIER_LIMIT = 100_000  # bail out of the frontier above this size


def dp_capacity(items, W):
    """Classic 0/1 DP over capacities; capacities descending so each item
    is used at most once."""
    dp = [0] * (W + 1)
    for wi, vi in items:
        for c in range(W, wi - 1, -1):
            nv = dp[c - wi] + vi
            if nv > dp[c]:
                dp[c] = nv
    return dp[W]


def dp_value(items, W, total_v):
    """DP over values: dp[v] is the least weight reaching value v exactly.
    The answer is the largest v whose least weight fits in W."""
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for wi, vi in items:
        for v in range(total_v, vi - 1, -1):
            nw = dp[v - vi] + wi
            if nw < dp[v]:
                dp[v] = nw
    for v in range(total_v, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def meet_in_middle(items, W):
    """Split the items in two halves, enumerate every subset of each half
    that fits, keep the right half's best value for each weight, then pair
    each left subset with the best right subset that still fits."""
    n = len(items)
    half = n // 2

    def subsets(part):
        subs = [(0, 0)]
        for wi, vi in part:
            subs += [(w + wi, v + vi) for w, v in subs if w + wi <= W]
        return subs

    right = subsets(items[half:])
    right.sort(key=lambda p: p[0])
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    ans = 0
    for w, v in subsets(items[:half]):
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > ans:
                ans = tot
    return ans


def pareto_frontier(items, W, limit=None):
    """Keep the list of nondominated (weight, value) pairs, weights
    ascending and values strictly increasing.  A pair is dominated when
    another pair weighs no more and is worth at least as much.  Returns
    None when the frontier grows past `limit` (caller falls back to
    meet in the middle); with limit None it always runs to completion."""
    fw = [0]
    fv = [0]
    for wi, vi in items:
        # candidates: every frontier pair plus this item, still in
        # ascending weight order; fw is ascending so we can stop early
        cw = []
        cv = []
        for w, v in zip(fw, fv):
            nw = w + wi
            if nw > W:
                break
            cw.append(nw)
            cv.append(v + vi)
        # merge the two ascending lists, keeping only pairs whose value
        # beats every lighter pair seen so far (equal weights: keep the
        # better value)
        nw_l = []
        nv_l = []
        best = -1
        i = 0
        j = 0
        nf = len(fw)
        nc = len(cw)
        while i < nf or j < nc:
            if j >= nc or (i < nf and fw[i] < cw[j]):
                w, v = fw[i], fv[i]
                i += 1
            elif i >= nf or cw[j] < fw[i]:
                w, v = cw[j], cv[j]
                j += 1
            else:
                w = fw[i]
                v = fv[i] if fv[i] >= cv[j] else cv[j]
                i += 1
                j += 1
            if v > best:
                best = v
                nw_l.append(w)
                nv_l.append(v)
        fw, fv = nw_l, nv_l
        if limit is not None and len(fw) > limit:
            return None
    return fv[-1]


def solve_case(items, W):
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    n = len(usable)
    if n == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    if n * W <= CAP and W <= SMALL_W:
        return dp_capacity(usable, W)
    if n * total_v <= CAP:
        return dp_value(usable, W, total_v)
    ans = pareto_frontier(usable, W, FRONTIER_LIMIT)
    if ans is not None:
        return ans
    # The frontier exploded (adversarial weights where almost every subset
    # is nondominated).  The brief guarantees every case meets a bound, so
    # one of these exact fallbacks always applies: the DP over capacities
    # when n*W <= 2e6, else meet in the middle for small n.  The unbounded
    # frontier below is unreachable for valid inputs and only exists so an
    # out-of-spec case still gets an answer instead of a crash.
    if n * W <= CAP:
        return dp_capacity(usable, W)
    if n <= MITM_MAX:
        return meet_in_middle(usable, W)
    return pareto_frontier(usable, W)


def main():
    names = os.listdir("/input")
    if not names:
        return
    name = names[0]
    with open(os.path.join("/input", name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    answers = []
    if nums:
        t = nums[0]
        pos = 1
        end = len(nums)
        for _ in range(t):
            if pos + 1 >= end:
                break
            n_items = nums[pos]
            cap = nums[pos + 1]
            pos += 2
            items = []
            for _ in range(n_items):
                items.append((nums[pos], nums[pos + 1]))
                pos += 2
            answers.append(str(solve_case(items, cap)))
    os.makedirs("/output", exist_ok=True)
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join("/output", stem + ".out"), "w") as f:
        if answers:
            f.write("\n".join(answers))
            f.write("\n")


if __name__ == "__main__":
    main()
