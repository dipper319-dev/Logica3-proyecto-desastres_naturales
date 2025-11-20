# src/dgim.py
import time
from typing import List, Tuple

class DGIM:
    def __init__(self, window_size: int = 100):
        self.window_size = window_size
        self.buckets: List[Tuple[int, int]] = []

    def _expire_old_buckets(self, current_time: int) -> None:
        cutoff = current_time - self.window_size
        self.buckets = [(ts, size) for ts, size in self.buckets if ts > cutoff]

    def add_event(self, bit: int) -> None:
        current_time = int(time.time())
        self._expire_old_buckets(current_time)

        if bit == 1:
            self.buckets.insert(0, (current_time, 1))
            i = 0
            while i <= len(self.buckets) - 3:
                s0 = self.buckets[i][1]
                s1 = self.buckets[i+1][1]
                s2 = self.buckets[i+2][1]
                if s0 == s1 == s2:
                    ts_combined = self.buckets[i+2][0]
                    size_combined = s1 * 2
                    del self.buckets[i+1]
                    del self.buckets[i+1]
                    self.buckets.insert(i+1, (ts_combined, size_combined))
                else:
                    i += 1

    def count_recent(self) -> int:
        if not self.buckets:
            return 0
        total = 0
        for idx, (ts, size) in enumerate(self.buckets):
            if idx == len(self.buckets) - 1:
                total += size // 2
            else:
                total += size
        return total

if __name__ == "__main__":
    dgim = DGIM(window_size=60)
    for bit in [1, 0, 1, 1, 0, 1]:
        dgim.add_event(bit)
    print("Estimación de eventos recientes (DGIM):", dgim.count_recent())
