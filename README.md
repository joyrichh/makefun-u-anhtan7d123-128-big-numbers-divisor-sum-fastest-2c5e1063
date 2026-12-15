# 128 Big Numbers Divisor Sum: Fastest Python

[![make.fun · u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063](https://make.fun/badge/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063.svg)](https://make.fun/bounty/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063)
[![rank](https://make.fun/badge/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063/joyrichh/makefun-u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063/rank.svg)](https://make.fun/bounty/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063)
[![reward](https://make.fun/badge/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063/joyrichh/makefun-u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063/reward.svg)](https://make.fun/bounty/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063)

Entry for the make.fun bounty [128 Big Numbers Divisor Sum: Fastest Python](https://make.fun/bounty/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063): sigma(X), the sum of all positive divisors, for up to 128 integers X < 2^62, each test under 0.75 s.

## How it works

- Small prime factors (<= 1000) are stripped by gcd against primorial chunks — one C gcd per chunk instead of 168 trial divisions.
- Primality is deterministic Miller-Rabin for n < 2^64 (known 7-base set), so strong pseudoprimes and Carmichael numbers are judged correctly.
- Perfect squares exit exactly via `math.isqrt` (no floating point).
- Remaining composite cores split with Pollard-Brent rho, gcd batched every 128 steps, restarting with a fresh constant when a cycle closes without a factor.
- Sigma is the exact integer product of (p**(e+1) - 1) // (p - 1); duplicates are memoized; I/O is one read, one join.

Measured locally (subprocess, Python start included, median of 7): brief example 42 ms, edge cases 55 ms, practice 63 ms, full 128-number example 78 ms — all byte-identical to the kit references, against a 750 ms cap.

## Run it

```sh
printf '3\n12\n999999937\n1000000016000000063\n' | python3 main.py
# 28
# 999999938
# 1000000018000000080
```

On the grader it reads `/input/<id>.in` and writes `/output/<id>.out`. Standard library only.
