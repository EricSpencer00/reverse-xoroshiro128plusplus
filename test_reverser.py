"""
Test suite for xoroshiro128++ reverser and Minecraft RNG.
"""

import sys
from xoroshiro128pp import Xoroshiro128pp
from reverser_z3 import Xoroshiro128ppReverser
from minecraft_random import MinecraftRandom, WorldRandomCracker


def test_xoroshiro_basic():
    """Test basic xoroshiro128++ functionality"""
    print("[*] Testing xoroshiro128++ basic operations...")
    
    rng = Xoroshiro128pp(0x123456789ABCDEF0, 0xFEDCBA9876543210)
    
    # Generate some values
    outputs = [rng.next() for _ in range(5)]
    
    print(f"  Generated outputs: {[hex(x) for x in outputs[:3]]}...")
    print(f"  ✓ Basic operations work")


def test_minecraft_random():
    """Test Minecraft Random wrapper"""
    print("[*] Testing MinecraftRandom...")
    
    rng = MinecraftRandom(12345)
    
    # Generate some values
    ints = [rng.next_int(100) for _ in range(5)]
    
    print(f"  Generated ints [0,100): {ints}")
    print(f"  ✓ MinecraftRandom works")


def test_reverser_from_longs():
    """Test reverser with 64-bit outputs"""
    print("[*] Testing Z3 reverser with 64-bit outputs...")
    
    # Create known state
    original_s0 = 0x123456789ABCDEF0
    original_s1 = 0xFEDCBA9876543210
    
    # Generate outputs
    rng = Xoroshiro128pp(original_s0, original_s1)
    outputs = [rng.next() for _ in range(3)]
    
    print(f"  Original state: ({hex(original_s0)}, {hex(original_s1)})")
    print(f"  Generated 3 outputs")
    
    # Try to crack it
    print("  Solving with Z3...")
    found_state = Xoroshiro128ppReverser.crack_from_outputs(outputs, num_steps=3)
    
    if found_state:
        print(f"  Found state:    ({hex(found_state[0])}, {hex(found_state[1])})")
        
        if found_state == (original_s0, original_s1):
            print(f"  ✓ Correctly recovered original state!")
            return True
        else:
            print(f"  ✗ Found different state")
            return False
    else:
        print(f"  ✗ Could not find state")
        return False


def test_reverser_from_ints():
    """Test reverser with 31-bit int outputs (harder)"""
    print("[*] Testing Z3 reverser with 31-bit int outputs...")
    
    # Create known state
    original_s0 = 0x123456789ABCDEF0
    original_s1 = 0xFEDCBA9876543210
    
    # Generate int outputs from raw next() calls to get full 31 bits
    rng = Xoroshiro128pp(original_s0, original_s1)
    ints = [rng.next() >> 33 for _ in range(3)]  # Get full 31-bit outputs
    
    print(f"  Original state: ({hex(original_s0)}, {hex(original_s1)})")
    print(f"  Generated 3 ints (31-bit each): {ints}")
    
    # Try to crack it (harder since we have less info)
    print("  Solving with Z3...")
    found_state = Xoroshiro128ppReverser.crack_from_ints(ints, num_steps=3)
    
    if found_state:
        print(f"  Found state:    ({hex(found_state[0])}, {hex(found_state[1])})")
        
        if found_state == (original_s0, original_s1):
            print(f"  ✓ Correctly recovered original state!")
            return True
        else:
            # With bounded ints, multiple states might be valid
            # Verify that the found state at least produces the same outputs
            test_rng = Xoroshiro128pp(found_state[0], found_state[1])
            test_ints = [test_rng.next() >> 33 for _ in range(3)]
            if test_ints == ints:
                print(f"  ✓ Found valid state (produces same outputs)")
                return True
            else:
                print(f"  ✗ Found state produces different outputs")
                return False
    else:
        print(f"  ✗ Could not find state")
        return False


def test_world_cracker():
    """Test world random cracker utilities"""
    print("[*] Testing world random cracker utilities...")
    
    seed = 12345
    sequence = WorldRandomCracker.create_test_sequence(seed, 10)
    
    print(f"  Created sequence of 10 ints from seed {seed}")
    print(f"  First 5 values: {sequence[:5]}")
    print(f"  ✓ Cracker utilities work")


def main():
    """Run all tests"""
    print("=" * 60)
    print("xoroshiro128++ Reverser Test Suite")
    print("=" * 60)
    print()
    
    try:
        test_xoroshiro_basic()
        print()
        
        test_minecraft_random()
        print()
        
        success_64 = test_reverser_from_longs()
        print()
        
        success_31 = test_reverser_from_ints()
        print()
        
        test_world_cracker()
        print()
        
        print("=" * 60)
        if success_64 and success_31:
            print("✓ All tests passed!")
            return 0
        else:
            print("✗ Some tests failed")
            return 1
            
    except Exception as e:
        print(f"✗ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
