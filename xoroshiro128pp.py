"""
xoroshiro128++ PRNG implementation and Z3-based reverser for Minecraft Java random.
"""

from typing import Tuple, List


class Xoroshiro128pp:
    """Pure Python implementation of xoroshiro128++"""
    
    def __init__(self, s0: int, s1: int):
        """Initialize with two 64-bit state values"""
        self.s0 = s0 & ((1 << 64) - 1)
        self.s1 = s1 & ((1 << 64) - 1)
    
    @staticmethod
    def rotl(x: int, k: int) -> int:
        """Rotate left for 64-bit integers"""
        x = x & ((1 << 64) - 1)
        return ((x << k) | (x >> (64 - k))) & ((1 << 64) - 1)
    
    def next(self) -> int:
        """Generate next random 64-bit value"""
        s0 = self.s0
        s1 = self.s1
        
        # Output
        result = (s0 + s1) & ((1 << 64) - 1)
        
        # Update state
        s1 ^= s0
        self.s0 = self.rotl(s0, 24) ^ s1 ^ (s1 << 16)
        self.s1 = self.rotl(s1, 37)
        
        self.s0 &= ((1 << 64) - 1)
        self.s1 &= ((1 << 64) - 1)
        
        return result
    
    def next_int(self, bound: int = 2**31) -> int:
        """Generate random int in range [0, bound)"""
        if bound <= 0:
            raise ValueError("bound must be positive")
        
        if (bound & (bound - 1)) == 0:  # power of 2
            return (self.next() >> 33) % bound
        
        # rejection sampling
        bits = self.next() >> 33
        val = bits % bound
        while (bits - val) + (bound - 1) < 0:
            bits = self.next() >> 33
            val = bits % bound
        return val
    
    def next_long(self) -> int:
        """Generate random long"""
        return self.next()
    
    def get_state(self) -> Tuple[int, int]:
        """Get current state"""
        return (self.s0, self.s1)
    
    def set_state(self, s0: int, s1: int):
        """Set state"""
        self.s0 = s0 & ((1 << 64) - 1)
        self.s1 = s1 & ((1 << 64) - 1)
