# src/hyperloglog.py
import mmh3
import math
from typing import Any, List

class HyperLogLog:
    def __init__(self, b: int = 10):
        if b < 4 or b > 16:
            raise ValueError("b debe estar entre 4 y 16")
        self.b = b
        self.m = 1 << b
        self.registers: List[int] = [0] * self.m

    def _rho(self, w: int, max_bits: int) -> int:
        rho = 1
        for i in range(max_bits):
            if (w >> (max_bits - 1 - i)) & 1:
                return rho
            rho += 1
        return rho

    def add(self, item: Any) -> None:
        s = str(item)
        x = mmh3.hash(s, 42) & 0xFFFFFFFF
        j = x >> (32 - self.b)
        w = x & ((1 << (32 - self.b)) - 1)
        rank = self._rho(w, 32 - self.b)
        if rank > self.registers[j]:
            self.registers[j] = rank

    def count(self) -> int:
        m = self.m
        if m == 16:
            alpha = 0.673
        elif m == 32:
            alpha = 0.697
        elif m == 64:
            alpha = 0.709
        else:
            alpha = 0.7213 / (1 + 1.079 / m)

        indicator = sum(2.0 ** (-r) for r in self.registers)
        raw_estimate = alpha * m * m / indicator

        if raw_estimate <= 2.5 * m:
            zeros = self.registers.count(0)
            if zeros != 0:
                return int(m * math.log(m / zeros))
            else:
                return int(raw_estimate)
        return int(raw_estimate)

if __name__ == "__main__":
    hll = HyperLogLog(b=10)
    items = ["earthquake", "flood", "fire", "earthquake", "flood", "cityA", "cityB", "cityC"]
    for it in items:
        hll.add(it)
    print("Estimación de elementos únicos:", hll.count())
