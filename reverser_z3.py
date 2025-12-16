"""
Z3-based reverser for xoroshiro128++ PRNG.
Solves for the original state given outputs from the PRNG.
"""

from z3 import *
from typing import Tuple, List, Optional
from xoroshiro128pp import Xoroshiro128pp


class Xoroshiro128ppReverser:
    """
    Uses Z3 to reverse xoroshiro128++ PRNG.
    Given outputs, finds the state that produced them.
    """
    
    MASK64 = (1 << 64) - 1
    
    @staticmethod
    def rotl_symbolic(x, k):
        """Symbolic rotate left for 64-bit"""
        return ((x << k) | LShR(x, 64 - k)) & Xoroshiro128ppReverser.MASK64
    
    @staticmethod
    def rotr_symbolic(x, k):
        """Symbolic rotate right for 64-bit"""
        return ((x >> k) | (x << (64 - k))) & Xoroshiro128ppReverser.MASK64
    
    @staticmethod
    def reverse_next(s0_out: int, s1_out: int) -> Optional[Tuple[int, int]]:
        """
        Reverse a single step of xoroshiro128++.
        Given s0 and s1 after a step, find the previous state.
        
        Forward equations:
            output = (s0 + s1) & MASK64
            s1_new = s1_old ^ s0_old
            s0_new = rotl(s0_old, 24) ^ s1_new ^ (s1_new << 16)
            s1_new = rotl(s1_new, 37)
        
        We reverse this to find s0_old and s1_old from s0_new and s1_new.
        """
        s = Solver()
        
        # Symbolic variables for previous state
        s0_old = BitVec('s0_old', 64)
        s1_old = BitVec('s1_old', 64)
        
        # Compute the forward transformation
        s1_tmp = s1_old ^ s0_old
        s0_new = Xoroshiro128ppReverser.rotl_symbolic(s0_old, 24) ^ s1_tmp ^ (s1_tmp << 16)
        s1_new_tmp = Xoroshiro128ppReverser.rotl_symbolic(s1_tmp, 37)
        
        # Add constraints
        s.add(s0_new == s0_out)
        s.add(s1_new_tmp == s1_out)
        
        # Solve
        if s.check() == sat:
            model = s.model()
            s0_prev = model[s0_old].as_long()
            s1_prev = model[s1_old].as_long()
            return (s0_prev, s1_prev)
        
        return None
    
    @staticmethod
    def crack_from_outputs(outputs: List[int], num_steps: Optional[int] = None) -> Optional[Tuple[int, int]]:
        """
        Crack the PRNG state from consecutive outputs.
        
        Args:
            outputs: List of 64-bit output values from consecutive calls to next()
            num_steps: Number of forward steps to verify (higher = more reliable).
                      If None, uses all available outputs. Default is to use all.
        
        Returns:
            Tuple of (s0, s1) if found, None otherwise
        """
        if len(outputs) == 0:
            return None
        
        # If num_steps not specified, use all outputs
        if num_steps is None:
            num_steps = len(outputs)
        
        s = Solver()
        
        # Symbolic variables for initial state
        s0 = BitVec('s0', 64)
        s1 = BitVec('s1', 64)
        
        # Simulate forward from initial state
        state = [s0, s1]
        
        for i in range(min(num_steps, len(outputs))):
            s0_curr = state[0]
            s1_curr = state[1]
            
            # Output constraint
            output = (s0_curr + s1_curr) & Xoroshiro128ppReverser.MASK64
            s.add(output == outputs[i])
            
            # State update
            s1_new = s1_curr ^ s0_curr
            s0_next = Xoroshiro128ppReverser.rotl_symbolic(s0_curr, 24) ^ s1_new ^ (s1_new << 16)
            s1_next = Xoroshiro128ppReverser.rotl_symbolic(s1_new, 37)
            
            state = [s0_next, s1_next]
        
        # Solve
        if s.check() == sat:
            model = s.model()
            s0_val = model[s0].as_long()
            s1_val = model[s1].as_long()
            
            # Verify the solution
            rng = Xoroshiro128pp(s0_val, s1_val)
            for expected_output in outputs:
                actual_output = rng.next()
                if actual_output != expected_output:
                    return None
            
            return (s0_val, s1_val)
        
        return None
    
    @staticmethod
    def crack_from_ints(ints: List[int], num_steps: Optional[int] = None) -> Optional[Tuple[int, int]]:
        """
        Crack the PRNG state from consecutive nextInt() outputs.
        This is harder since we lose the upper 32 bits.
        
        Note: Due to information loss, there may be multiple valid states that 
        produce the same bounded int outputs. This returns any valid state.
        
        Args:
            ints: List of 31-bit (signed int range) values from nextInt()
            num_steps: Number of forward steps to use. If None, uses all available.
        
        Returns:
            Tuple of (s0, s1) if found, None otherwise
        """
        if len(ints) == 0:
            return None
        
        # If num_steps not specified, use all ints
        if num_steps is None:
            num_steps = len(ints)
        
        s = Solver()
        
        # Symbolic variables for initial state
        s0 = BitVec('s0', 64)
        s1 = BitVec('s1', 64)
        
        # Simulate forward from initial state
        state = [s0, s1]
        
        for i in range(min(num_steps, len(ints))):
            s0_curr = state[0]
            s1_curr = state[1]
            
            # For nextInt(), we get (next() >> 33) as the value
            full_output = (s0_curr + s1_curr) & Xoroshiro128ppReverser.MASK64
            extracted = LShR(full_output, 33)
            
            # The int value should match the extracted value
            # Handle signed/unsigned - ints[i] should be in [-2^31, 2^31)
            # Convert to unsigned for comparison
            expected_unsigned = ints[i] & 0xFFFFFFFF
            s.add(extracted == expected_unsigned)
            
            # State update
            s1_new = s1_curr ^ s0_curr
            s0_next = Xoroshiro128ppReverser.rotl_symbolic(s0_curr, 24) ^ s1_new ^ (s1_new << 16)
            s1_next = Xoroshiro128ppReverser.rotl_symbolic(s1_new, 37)
            
            state = [s0_next, s1_next]
        
        # Solve
        if s.check() == sat:
            model = s.model()
            s0_val = model[s0].as_long()
            s1_val = model[s1].as_long()
            
            # Verify the solution
            rng = Xoroshiro128pp(s0_val, s1_val)
            for expected_int in ints:
                actual_int = rng.next_int()
                # Convert to signed for comparison
                if actual_int > 0x7FFFFFFF:
                    actual_int -= 0x100000000
                expected_signed = expected_int
                if expected_signed > 0x7FFFFFFF:
                    expected_signed -= 0x100000000
                if actual_int != expected_signed:
                    return None
            
            return (s0_val, s1_val)
        
        return None
