"""
Advanced examples and use cases for the xoroshiro128++ reverser.
"""

from xoroshiro128pp import Xoroshiro128pp
from reverser_z3 import Xoroshiro128ppReverser
from minecraft_random import MinecraftRandom, WorldRandomCracker


def example_1_basic_reversal():
    """Example 1: Basic state recovery from known outputs"""
    print("=" * 70)
    print("EXAMPLE 1: Basic State Recovery from 64-bit Outputs")
    print("=" * 70)
    print()
    
    # Generate some outputs from a known state
    print("1. Generating outputs from known state...")
    original_state = (0x123456789ABCDEF0, 0xFEDCBA9876543210)
    rng = Xoroshiro128pp(*original_state)
    
    # Use 2 outputs for faster solving
    outputs = [rng.next() for _ in range(2)]
    print(f"   Original state: s0={hex(original_state[0])}, s1={hex(original_state[1])}")
    print(f"   Generated outputs:")
    for i, out in enumerate(outputs):
        print(f"      {i}: {hex(out)}")
    print()
    
    # Use Z3 to recover the state
    print("2. Using Z3 to recover the state...")
    recovered_state = Xoroshiro128ppReverser.crack_from_outputs(outputs)
    print()
    
    if recovered_state:
        print(f"   Recovered state: s0={hex(recovered_state[0])}, s1={hex(recovered_state[1])}")
        
        # Verify the state works
        test_rng = Xoroshiro128pp(*recovered_state)
        test_outputs = [test_rng.next() for _ in range(2)]
        if test_outputs == outputs:
            print(f"   ✓ State successfully recovered and verified!")
        else:
            print(f"   ✗ State mismatch in verification")
    else:
        print(f"   ✗ Failed to recover state")
    print()


def example_2_minecraft_seed():
    """Example 2: Simulate and crack a Minecraft seed"""
    print("=" * 70)
    print("EXAMPLE 2: Minecraft Seed Simulation and Recovery")
    print("=" * 70)
    print()
    
    # Create a Minecraft RNG from a seed
    print("1. Creating Minecraft RNG from seed 12345...")
    seed = 12345
    rng = MinecraftRandom(seed)
    
    print(f"   Seed: {seed}")
    print()
    
    # Generate some outputs
    print("2. Generating random values...")
    values = []
    for i in range(2):  # Use 2 values for faster solving
        val = rng.next_long()
        values.append(val)
        print(f"   Random long {i}: {hex(val)}")
    print()
    
    # Reset and capture for reversal
    rng = MinecraftRandom(seed)
    captured = [rng.next_long() for _ in range(2)]
    
    # Try to recover
    print("3. Using Z3 to recover the state...")
    recovered = Xoroshiro128ppReverser.crack_from_outputs(captured)
    print()
    
    if recovered:
        s0, s1 = recovered
        print(f"   Recovered internal state:")
        print(f"      s0 = {hex(s0)}")
        print(f"      s1 = {hex(s1)}")
        print()
        
        # Verify by generating more values
        print("4. Verifying recovered state...")
        rng_original = MinecraftRandom(seed)
        rng_recovered = MinecraftRandom(0)
        rng_recovered.set_state(s0, s1)
        
        print("   Comparing next 5 values:")
        all_match = True
        for i in range(5):
            orig = rng_original.next_int()
            recov = rng_recovered.next_int()
            match = "✓" if orig == recov else "✗"
            print(f"      {match} {orig} vs {recov}")
            if orig != recov:
                all_match = False
        
        if all_match:
            print()
            print("   ✓ State successfully recovered and verified!")
        else:
            print()
            print("   ✗ State mismatch in verification")
    print()


def example_3_int_outputs():
    """Example 3: Recovering from bounded int outputs (harder)"""
    print("=" * 70)
    print("EXAMPLE 3: State Recovery from Bounded Int Outputs")
    print("=" * 70)
    print()
    
    print("1. Scenario: Observing random integers in range [0, 1000)...")
    print("   This is harder because we lose information (upper bits are discarded)")
    print()
    
    # Generate from known state
    print("2. Generating outputs from known state...")
    original_state = (0xABCDEF1234567890, 0x1122334455667788)
    rng = Xoroshiro128pp(*original_state)
    
    # Generate bounded ints
    bounded_ints = []
    for _ in range(4):  # Need more outputs with less info
        bounded_ints.append(rng.next_int(1000))
    
    print(f"   Original state: s0={hex(original_state[0])}, s1={hex(original_state[1])}")
    print(f"   Generated bounded integers [0, 1000):")
    for i, val in enumerate(bounded_ints):
        print(f"      {i}: {val}")
    print()
    
    # Attempt recovery
    print("3. Using Z3 to recover from limited information...")
    recovered = Xoroshiro128ppReverser.crack_from_ints(bounded_ints, num_steps=4)
    print()
    
    if recovered:
        s0, s1 = recovered
        print(f"   Recovered state: s0={hex(s0)}, s1={hex(s1)}")
        
        if recovered == original_state:
            print(f"   ✓ Exact match!")
        else:
            print(f"   Note: Found a state that produces the same outputs.")
            print(f"   (May differ if multiple states produce same bounded outputs)")
    else:
        print(f"   ✗ Could not recover state")
    print()


def example_4_feature_prediction():
    """Example 4: Predicting Minecraft world features"""
    print("=" * 70)
    print("EXAMPLE 4: Predicting World Features After State Recovery")
    print("=" * 70)
    print()
    
    print("1. Setup: Recovered RNG state from captured outputs")
    recovered_state = (0x123456789ABCDEF0, 0xFEDCBA9876543210)
    print(f"   s0 = {hex(recovered_state[0])}")
    print(f"   s1 = {hex(recovered_state[1])}")
    print()
    
    print("2. Using recovered state to predict features...")
    print("   (In real use, you'd predict tree locations, villages, etc.)")
    
    features = WorldRandomCracker.predict_chunk_features(
        recovered_state, 
        x=0, 
        z=0,
        feature_type="tree"
    )
    
    print(f"   Predicted feature locations in chunk (0, 0):")
    for i, (x, z) in enumerate(features[:5]):
        print(f"      {i}: ({x}, {z})")
    print()


def example_5_bulk_analysis():
    """Example 5: Analyzing patterns in RNG outputs"""
    print("=" * 70)
    print("EXAMPLE 5: Statistical Analysis of RNG Outputs")
    print("=" * 70)
    print()
    
    print("1. Generating sequence from a seed...")
    rng = MinecraftRandom(42)
    sequence = [rng.next_int(100) for _ in range(1000)]
    
    print(f"   Generated 1000 random integers in range [0, 100)")
    print()
    
    print("2. Statistical analysis:")
    min_val = min(sequence)
    max_val = max(sequence)
    avg_val = sum(sequence) / len(sequence)
    
    print(f"   Min value:     {min_val}")
    print(f"   Max value:     {max_val}")
    print(f"   Average value: {avg_val:.2f}")
    print(f"   First 10 vals: {sequence[:10]}")
    print()
    
    print("3. Distribution check:")
    buckets = [0] * 10
    for val in sequence:
        bucket = min(val // 10, 9)
        buckets[bucket] += 1
    
    for i, count in enumerate(buckets):
        bar = "█" * (count // 10)
        print(f"   [{i*10:3d}-{(i+1)*10:3d}): {count:4d} {bar}")
    print()


def main():
    """Run all examples"""
    examples = [
        example_1_basic_reversal,
        example_2_minecraft_seed,
        example_3_int_outputs,
        example_4_feature_prediction,
        example_5_bulk_analysis,
    ]
    
    for example_func in examples:
        try:
            example_func()
        except Exception as e:
            print(f"Error in {example_func.__name__}: {e}")
            import traceback
            traceback.print_exc()
        print()


if __name__ == '__main__':
    main()
