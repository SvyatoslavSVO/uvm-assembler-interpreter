# Copy a 5-element array from addresses 500..504 to 510..514
mem[500] = 10
mem[501] = 25
mem[502] = 300
mem[503] = 4096
mem[504] = 77

mem[520] = mem[500]
mem[520] -> mem[510]

mem[520] = mem[501]
mem[520] -> mem[511]

mem[520] = mem[502]
mem[520] -> mem[512]

mem[520] = mem[503]
mem[520] -> mem[513]

mem[520] = mem[504]
mem[520] -> mem[514]
