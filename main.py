#!/usr/bin/env python3
"""Sum of positive divisors sigma(X) for up to 128 integers X < 2^62.

Reads /input/<id>.in (line 1: N, then N integers), writes one sigma
per line to /output/<id>.out. With no /input file, stdin -> stdout.

Method: strip prime factors <= 1000 by gcd against primorial chunks
(one C gcd per chunk), deterministic Miller-Rabin for n < 2^64 (the
known 7-base set), exact square check via math.isqrt, and Pollard-Brent
rho with batched gcd and fresh constants on restart for the remaining
composite cores. Sigma is the product of (p**(e+1) - 1) // (p - 1)
over the prime factorization, in exact Python integers.
"""
import os
import sys
from math import gcd, isqrt


def primes_upto(limit):
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            start = i * i
            sieve[start::i] = b"\x00" * ((limit - start) // i + 1)
    return [i for i in range(limit + 1) if sieve[i]]


# Primorial chunks: (product of the chunk's primes, the primes).
CHUNKS = []
_cur, _cur_primes = 1, []
for _p in primes_upto(1000):
    if _cur * _p >= 1 << 62:
        CHUNKS.append((_cur, _cur_primes))
        _cur, _cur_primes = 1, []
    _cur *= _p
    _cur_primes.append(_p)
CHUNKS.append((_cur, _cur_primes))

# Deterministic Miller-Rabin bases for n < 2^64.
MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in MR_BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def brent_split(n):
    """A proper factor of composite n (Pollard-Brent, gcd every 128 steps).

    Tries constants c = 1, 2, ... until one splits n; some numbers close
    their cycle without a factor for a given c, so restart is essential.
    """
    if n % 2 == 0:
        return 2
    c = 1
    while True:
        y, r, d = 2, 1, 1
        while d == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and d == 1:
                ys = y
                steps = min(128, r - k)
                q = 1
                for _ in range(steps):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                d = gcd(q, n)
                k += steps
            r <<= 1
        if d == n:
            # Replay the last batch step by step to isolate the factor.
            d = 1
            while d == 1:
                ys = (ys * ys + c) % n
                d = gcd(x - ys, n)
        if d != n:
            return d
        c += 1


def factor_counts(n):
    """{prime: exponent} for n >= 2."""
    counts = {}
    for chunk_prod, chunk_primes in CHUNKS:
        if n == 1:
            return counts
        if gcd(n, chunk_prod) > 1:
            for p in chunk_primes:
                while n % p == 0:
                    counts[p] = counts.get(p, 0) + 1
                    n //= p
                if n == 1:
                    return counts
    stack = [n]
    while stack:
        v = stack.pop()
        if v == 1:
            continue
        if is_prime(v):
            counts[v] = counts.get(v, 0) + 1
            continue
        r = isqrt(v)
        if r * r == v:
            stack.append(r)
            stack.append(r)
            continue
        d = brent_split(v)
        stack.append(d)
        stack.append(v // d)
    return counts


_cache = {}


def sigma(n):
    hit = _cache.get(n)
    if hit is None:
        hit = 1
        for p, e in factor_counts(n).items():
            hit *= (p ** (e + 1) - 1) // (p - 1)
        _cache[n] = hit
    return hit


def solve(data):
    ints = list(map(int, data.split()))
    if not ints:
        return ""
    xs = ints[1:1 + ints[0]]
    return "\n".join(str(sigma(x)) for x in xs) + "\n"


def main():
    if os.path.isdir("/input"):
        names = sorted(name for name in os.listdir("/input")
                       if name.endswith(".in"))
        if names:
            os.makedirs("/output", exist_ok=True)
            for name in names:
                with open(os.path.join("/input", name), "rb") as fh:
                    result = solve(fh.read())
                with open(os.path.join("/output", name[:-3] + ".out"),
                          "w") as fh:
                    fh.write(result)
            return
    if not sys.stdin.isatty():
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
