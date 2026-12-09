# Test ALU min() operation with indirect addressing
# First operands at 500..503
mem[500] = 15
mem[501] = 100
mem[502] = 50
mem[503] = 0

# Second operands at 510..513
mem[510] = 40
mem[511] = 23
mem[512] = 50
mem[513] = 999

# Pointers to second operands at 520..523
mem[520] = 510
mem[521] = 511
mem[522] = 512
mem[523] = 513

# Store min(mem[D], mem[mem[B]]) into mem[530..533]
mem[530] = min(mem[500], mem[mem[520]])
mem[531] = min(mem[501], mem[mem[521]])
mem[532] = min(mem[502], mem[mem[522]])
mem[533] = min(mem[503], mem[mem[523]])
