"""
Minecraft Java Random wrapper and utilities.
Minecraft uses xoroshiro128++ for its random number generation.
"""

from xoroshiro128pp import Xoroshiro128pp
from typing import Optional, Tuple


class MinecraftRandom:
    """
    Wrapper for Minecraft's java.util.Random which uses xoroshiro128++.
    This allows us to simulate and reverse Minecraft's RNG.
    """
    
    def __init__(self, seed: int):
        """Initialize with a seed (same as new Random(seed) in Java)"""
        # Java's Random seed expansion for xoroshiro128++
        # The seed is used to initialize the internal state
        s0 = self._mix64(seed)
        s1 = self._mix64(s0 + 0x9E3779B97F4A7C15)
        self.rng = Xoroshiro128pp(s0, s1)
    
    @staticmethod
    def _mix64(z: int) -> int:
        """MurmurHash3-like mixing function"""
        z = (z ^ (z >> 33)) & ((1 << 64) - 1)
        z = (z * 0xFF51AFD7ED558CCD) & ((1 << 64) - 1)
        z = (z ^ (z >> 33)) & ((1 << 64) - 1)
        return z
    
    def next_int(self, bound: Optional[int] = None) -> int:
        """
        Generate next random integer.
        If bound is provided, returns value in [0, bound).
        Otherwise returns any 32-bit int.
        """
        if bound is None:
            # Return signed 32-bit int
            val = self.rng.next() >> 33
            if val > 0x7FFFFFFF:
                val -= 0x100000000
            return val
        
        if bound <= 0:
            raise ValueError("bound must be positive")
        
        return self.rng.next_int(bound)
    
    def next_long(self) -> int:
        """Generate next random long"""
        return self.rng.next()
    
    def next_float(self) -> float:
        """Generate next random float in [0.0, 1.0)"""
        return ((self.rng.next() >> 33) & 0x7FFFFFF) / 268435456.0
    
    def next_double(self) -> float:
        """Generate next random double in [0.0, 1.0)"""
        return ((self.rng.next() >> 11) * (1.0 / (1 << 53)))
    
    def next_boolean(self) -> bool:
        """Generate next random boolean"""
        return (self.rng.next() >> 63) != 0
    
    def get_state(self) -> Tuple[int, int]:
        """Get current RNG state"""
        return self.rng.get_state()
    
    def set_state(self, s0: int, s1: int):
        """Set RNG state"""
        self.rng.set_state(s0, s1)


class WorldRandomCracker:
    """
    Utilities for cracking Minecraft world seeds and spawn finding.
    """
    
    @staticmethod
    def predict_chunk_features(rng_state: Tuple[int, int], x: int, z: int, feature_type: str):
        """
        Predict where features will spawn in a chunk given the RNG state.
        Useful for finding villages, strongholds, etc.
        """
        rng = MinecraftRandom(0)
        rng.set_state(rng_state[0], rng_state[1])
        
        features = []
        # This is simplified - real Minecraft has complex feature logic
        for _ in range(10):
            try:
                dx = rng.next_int(16)
                dz = rng.next_int(16)
                features.append((x * 16 + dx, z * 16 + dz))
            except:
                break
        
        return features
    
    @staticmethod
    def create_test_sequence(seed: int, count: int) -> list:
        """
        Generate a sequence of random numbers from a seed for testing.
        """
        rng = MinecraftRandom(seed)
        return [rng.next_int() for _ in range(count)]
