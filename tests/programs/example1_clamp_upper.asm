# Example 1: clamp 4 array values to an upper bound of 100 using min()
mem[600] = 120
mem[601] = 45
mem[602] = 300
mem[603] = 80

# Upper bound and indirect pointer
mem[605] = 100
mem[606] = 605

# Store clamped values into 610..613
mem[610] = min(mem[600], mem[mem[606]])
mem[611] = min(mem[601], mem[mem[606]])
mem[612] = min(mem[602], mem[mem[606]])
mem[613] = min(mem[603], mem[mem[606]])
