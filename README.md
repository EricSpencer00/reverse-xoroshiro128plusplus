# xoroshiro128++ Reverser

A Z3-based reverser for the xoroshiro128++ pseudo-random number generator used in Minecraft's Java Random. This tool can crack the RNG state from captured outputs, enabling seed recovery and prediction of random features in Minecraft worlds.

## Features

- **Pure Python implementation** of xoroshiro128++ PRNG
- **Z3 SMT solver** integration for constraint-based state recovery
- **Minecraft Random wrapper** for simulating Java's Random class
- **Multiple attack vectors**:
  - Crack from 64-bit long outputs (most reliable)
  - Crack from 31-bit int outputs (limited information)
- **Verification utilities** to confirm recovered states
- **CLI tool** for easy interactive use

## Installation

### Requirements
- Python 3.7+
- Z3 Python bindings

```bash
# Install Z3
pip install z3-solver
```

## Usage

### Command-Line Interface

#### Generate a sequence from a seed
```bash
python cli.py generate 12345 10        # Generate 10 ints
python cli.py generate 12345 10 -l     # Generate 10 longs (64-bit)
```

#### Crack state from 64-bit outputs
```bash
python cli.py crack 0x1a2b3c4d5e6f7a8b 0x8f7e6d5c4b3a2910 0x1122334455667788
```

#### Crack state from 31-bit int outputs
```bash
python cli.py crack-ints 12345 67890 11111
```

#### Verify a recovered state
```bash
python cli.py verify 0x123456789abcdef0 0xfedcba9876543210 0x1a2b3c4d5e6f7a8b
```

### Python API

#### Basic PRNG usage
```python
from xoroshiro128pp import Xoroshiro128pp

rng = Xoroshiro128pp(s0=0x123456789ABCDEF0, s1=0xFEDCBA9876543210)
output = rng.next()      # Get 64-bit random
int_val = rng.next_int(100)  # Get random int [0, 100)
```

#### Minecraft Random simulation
```python
from minecraft_random import MinecraftRandom

# Create RNG from seed (like new Random(seed) in Java)
rng = MinecraftRandom(12345)

# Generate values
int_val = rng.next_int()          # Random signed 32-bit int
bounded_int = rng.next_int(100)   # Random int [0, 100)
long_val = rng.next_long()        # Random 64-bit long
float_val = rng.next_float()      # Random float [0.0, 1.0)
double_val = rng.next_double()    # Random double [0.0, 1.0)
bool_val = rng.next_boolean()     # Random boolean
```

#### Reverse engineering with Z3
```python
from reverser_z3 import Xoroshiro128ppReverser

# Recover state from 64-bit outputs
outputs = [0x1a2b3c4d5e6f7a8b, 0x8f7e6d5c4b3a2910]
state = Xoroshiro128ppReverser.crack_from_outputs(outputs, num_steps=2)

if state:
    s0, s1 = state
    print(f"Found state: s0={hex(s0)}, s1={hex(s1)}")

# Recover state from 31-bit int outputs (more difficult)
ints = [12345, 67890, 11111]
state = Xoroshiro128ppReverser.crack_from_ints(ints, num_steps=3)
```

## Algorithm Details

### xoroshiro128++ Implementation

The xoroshiro128++ algorithm uses two 64-bit state variables and implements:

```
output = (s0 + s1) & MASK64
s1 = s1 XOR s0
s0 = rotl(s0, 24) XOR s1 XOR (s1 << 16)
s1 = rotl(s1, 37)
```

### Z3 Constraint Solving

The reverser uses Z3's SMT solver to:

1. **Create symbolic variables** for the unknown state (s0, s1)
2. **Define constraints** based on observed outputs:
   - For each output: `(s0 + s1) = observed_output`
   - For each state transition: apply the xoroshiro128++ equations symbolically
3. **Solve the constraint system** to find consistent state values
4. **Verify the solution** by forward-simulating and checking against all outputs

This approach is much faster than brute-force searching and can recover the full 128-bit state from just 2-3 outputs.

### Difficulty Levels

- **64-bit outputs (easiest)**: Each output gives 64 bits of information. 2-3 outputs are typically sufficient.
- **31-bit int outputs (harder)**: Each output gives ~31 bits of information (upper 33 bits are discarded). 3-4 outputs recommended.

## Attack Scenarios

### Minecraft Seed Cracking
Given captured random values from a Minecraft world:
1. Capture outputs from known RNG calls (e.g., tree generation, ore placement)
2. Use Z3 reverser to find the RNG state
3. The RNG state relates to the world seed (varies by version)

### Feature Prediction
Once you have the RNG state:
1. Simulate forward to predict where features spawn
2. Find villages, strongholds, and other structures without searching

### Speedrun Optimizations
- Predict chunk generation randomness
- Optimize mob spawning patterns
- Predict dungeon loot

## Limitations

- **Minecraft version dependent**: Different versions use different seed-to-state mappings
- **Output complexity**: More outputs provide more constraints and faster solving
- **State space**: With 128 bits, brute force would take 2^128 operations
- **Z3 complexity**: Highly nonlinear constraints may be slow for very large numbers of outputs

## Implementation Notes

- Uses bit-vector theory in Z3 for exact 64-bit arithmetic
- Properly handles rotation operations and bit manipulation
- Includes verification to prevent returning false positives
- Supports both signed and unsigned interpretations

## References

- [xoroshiro128++](https://prng.di.unimi.it/) - Official PRNG documentation
- [Z3 SMT Solver](https://github.com/Z3Prover/z3) - Constraint solver
- [Minecraft Wiki - Random](https://minecraft.gamepedia.com/) - Minecraft RNG usage

## Testing

Run the test suite:
```bash
python test_reverser.py
```

This verifies:
- Basic xoroshiro128++ operations
- Z3-based state recovery from various outputs
- Minecraft Random wrapper functionality
- World cracking utilities

## Ethical Considerations

This tool is for educational purposes and reverse engineering research. Use responsibly:
- Only use on multiplayer servers with permission
- Respect game integrity and fair play
- Do not use for cheating on public servers
- Consider the ethical implications of seed cracking

## License

MIT License - See LICENSE file for details
