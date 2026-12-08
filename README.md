[![Make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/vansouthrace/knapsack-blitz-solver/rank.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/vansouthrace/knapsack-blitz-solver/reward.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# knapsack-blitz-solver

An exact 0/1 knapsack solver written for the [0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) bounty on make.fun.

`main.py` (Python 3.13, standard library only) reads a batch of knapsack cases from `/input/<id>.in` and writes one optimal value per case to `/output/<id>.out`. For each case it picks the cheapest exact method the case's bounds allow: sum when every usable item fits, DP over capacities for small capacities, DP over values for small total values, a sparse Pareto frontier of nondominated weight/value pairs as the workhorse, and meet-in-the-middle as a fallback when the frontier would explode.

## How it works

- **Input format:** first line `T`, then per case a line `N W` followed by `N` lines of `weight value`. Items heavier than `W` can never be taken and items of value `0` can never help, so both are dropped up front.
- **Per-case dispatch:** all-fit → sum of values; `n·W ≤ 2,000,000` with small `W` → DP over capacities; `n·Σv ≤ 2,000,000` → DP over values (least weight per value); otherwise the Pareto frontier, capped at 100,000 pairs, with DP over capacities or meet-in-the-middle as the fallback if the frontier ever explodes.
- **Edge cases:** `N = 0`, `W = 0`, duplicate items, exact fits, and values up to `10^9` with capacities up to `10^18` are all handled by the same code paths.
- **Testing:** all 4 public kit examples pass byte-for-byte, 300 random small cases match brute force, and the hidden-test shapes from the brief (N = 20,000 with W = 60, N = 150 with W = 8,000, N = 500 with values 1–4, N = 30 meet-in-the-middle cases) all run in well under their time caps.
