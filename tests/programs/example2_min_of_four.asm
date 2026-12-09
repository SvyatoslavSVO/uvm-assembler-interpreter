# Example 2: tournament reduction finding global min of 4 numbers
mem[700] = 512
mem[701] = 77
mem[702] = 1024
mem[703] = 19

# Indirect pointers for pairwise comparisons
mem[710] = 701
mem[711] = 703
mem[712] = 721

# Pairwise minima and final minimum
mem[720] = min(mem[700], mem[mem[710]])
mem[721] = min(mem[702], mem[mem[711]])
mem[722] = min(mem[720], mem[mem[712]])

# Copy final result to address 730
mem[722] -> mem[730]
