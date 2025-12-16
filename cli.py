"""
Command-line interface for xoroshiro128++ reverser.
Allows cracking seeds from captured RNG outputs.
"""

import argparse
import sys
from typing import List
from reverser_z3 import Xoroshiro128ppReverser
from minecraft_random import MinecraftRandom


def parse_args():
    parser = argparse.ArgumentParser(
        description='Crack xoroshiro128++ PRNG state from outputs'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Generate command
    gen_parser = subparsers.add_parser('generate', help='Generate RNG sequence')
    gen_parser.add_argument('seed', type=int, help='Random seed')
    gen_parser.add_argument('count', type=int, help='Number of values to generate')
    gen_parser.add_argument('-l', '--long', action='store_true', help='Generate 64-bit longs instead of 32-bit ints')
    
    # Crack command (from long outputs)
    crack_parser = subparsers.add_parser('crack', help='Crack state from 64-bit outputs')
    crack_parser.add_argument('outputs', nargs='+', type=lambda x: int(x, 0), 
                             help='Output values (hex or decimal)')
    crack_parser.add_argument('-n', '--num-steps', type=int, default=3,
                             help='Number of steps to verify (default: 3)')
    
    # Crack command (from int outputs)
    int_parser = subparsers.add_parser('crack-ints', help='Crack state from 31-bit int outputs')
    int_parser.add_argument('ints', nargs='+', type=int, 
                           help='Int output values')
    int_parser.add_argument('-n', '--num-steps', type=int, default=2,
                           help='Number of steps to verify (default: 2)')
    
    # Verify command
    verify_parser = subparsers.add_parser('verify', help='Verify a found state')
    verify_parser.add_argument('s0', type=lambda x: int(x, 0), help='State s0 (hex or decimal)')
    verify_parser.add_argument('s1', type=lambda x: int(x, 0), help='State s1 (hex or decimal)')
    verify_parser.add_argument('outputs', nargs='+', type=lambda x: int(x, 0),
                              help='Expected outputs to verify against')
    
    return parser.parse_args()


def cmd_generate(args):
    """Generate sequence from seed"""
    rng = MinecraftRandom(args.seed)
    
    print(f"Generating {args.count} values from seed {args.seed}...")
    print()
    
    if args.long:
        outputs = [rng.next_long() for _ in range(args.count)]
        for i, val in enumerate(outputs):
            print(f"{i:3d}: 0x{val:016X} ({val})")
    else:
        outputs = [rng.next_int() for _ in range(args.count)]
        for i, val in enumerate(outputs):
            print(f"{i:3d}: {val:12d} (0x{val & 0xFFFFFFFF:08X})")


def cmd_crack(args):
    """Crack state from 64-bit outputs"""
    print(f"Attempting to crack state from {len(args.outputs)} 64-bit outputs...")
    print(f"Outputs: {[hex(x) for x in args.outputs[:3]]}{'...' if len(args.outputs) > 3 else ''}")
    print()
    
    state = Xoroshiro128ppReverser.crack_from_outputs(args.outputs, args.num_steps)
    
    if state:
        s0, s1 = state
        print(f"✓ Found state!")
        print(f"  s0 = 0x{s0:016X}")
        print(f"  s1 = 0x{s1:016X}")
        
        # Verify
        rng = MinecraftRandom(0)
        rng.set_state(s0, s1)
        print()
        print("Verification (next 3 values):")
        for i in range(3):
            val = rng.next_long()
            print(f"  {hex(val)}")
    else:
        print("✗ Could not find state")
        sys.exit(1)


def cmd_crack_ints(args):
    """Crack state from 31-bit int outputs"""
    print(f"Attempting to crack state from {len(args.ints)} 31-bit int outputs...")
    print(f"Ints: {args.ints[:3]}{'...' if len(args.ints) > 3 else ''}")
    print()
    
    state = Xoroshiro128ppReverser.crack_from_ints(args.ints, args.num_steps)
    
    if state:
        s0, s1 = state
        print(f"✓ Found state!")
        print(f"  s0 = 0x{s0:016X}")
        print(f"  s1 = 0x{s1:016X}")
        
        # Verify
        rng = MinecraftRandom(0)
        rng.set_state(s0, s1)
        print()
        print("Verification (next 3 values):")
        for i in range(3):
            val = rng.next_int()
            print(f"  {val}")
    else:
        print("✗ Could not find state")
        sys.exit(1)


def cmd_verify(args):
    """Verify a state"""
    s0, s1 = args.s0, args.s1
    
    print(f"Verifying state: s0=0x{s0:016X}, s1=0x{s1:016X}")
    print(f"Expected outputs: {[hex(x) for x in args.outputs[:3]]}{'...' if len(args.outputs) > 3 else ''}")
    print()
    
    rng = MinecraftRandom(0)
    rng.set_state(s0, s1)
    
    all_match = True
    for i, expected in enumerate(args.outputs):
        actual = rng.next_long()
        match = "✓" if actual == expected else "✗"
        print(f"  {match} Output {i}: expected 0x{expected:016X}, got 0x{actual:016X}")
        if actual != expected:
            all_match = False
    
    if all_match:
        print()
        print("✓ State verified!")
    else:
        print()
        print("✗ State does not match outputs")
        sys.exit(1)


def main():
    args = parse_args()
    
    if not args.command:
        print("Usage: cli.py {generate,crack,crack-ints,verify} ...")
        print("Use 'cli.py <command> -h' for more info")
        sys.exit(1)
    
    if args.command == 'generate':
        cmd_generate(args)
    elif args.command == 'crack':
        cmd_crack(args)
    elif args.command == 'crack-ints':
        cmd_crack_ints(args)
    elif args.command == 'verify':
        cmd_verify(args)


if __name__ == '__main__':
    main()
