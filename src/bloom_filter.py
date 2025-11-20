import mmh3  # librería para hashing rápido
from bitarray import bitarray

class BloomFilter:
    def __init__(self, size=1000, hash_count=3):
        self.size = size
        self.hash_count = hash_count
        self.bit_array = bitarray(size)
        self.bit_array.setall(0)

    def add(self, item):
        for i in range(self.hash_count):
            index = mmh3.hash(item, i) % self.size
            self.bit_array[index] = 1

    def check(self, item):
        for i in range(self.hash_count):
            index = mmh3.hash(item, i) % self.size
            if self.bit_array[index] == 0:
                return False
        return True

if __name__ == "__main__":
    # Ejemplo de uso
    bf = BloomFilter(size = 500, hash_count = 5)
    bf.add("earthquake")
    bf.add("flood")

    print("¿Ya se asignó 'earthquake'? ->", bf.check("earthquake"))
    print("¿Ya se asignó 'fire'? ->", bf.check("fire"))
