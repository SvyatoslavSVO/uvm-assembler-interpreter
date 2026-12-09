# Example 3: swap values in memory and compute min() on 24-bit numbers
mem[800] = 1000000
mem[801] = 250000
mem[802] = 0
mem[803] = 16777215

# Swap mem[800] and mem[801] using temporary cell 805
mem[805] = mem[800]
mem[801] -> mem[800]
mem[805] -> mem[801]

# Pointers to second operands
mem[810] = 801
mem[811] = 803

# Compute minima into 830..831
mem[830] = min(mem[800], mem[mem[810]])
mem[831] = min(mem[802], mem[mem[811]])
