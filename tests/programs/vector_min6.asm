# Main task (Variant 15): elementwise min() of two vectors of length 6
# Result is stored back into the second vector (addresses 1010..1015)

# Vector 1 at addresses 1000..1005
mem[1000] = 45
mem[1001] = 12
mem[1002] = 88
mem[1003] = 7
mem[1004] = 100
mem[1005] = 33

# Vector 2 at addresses 1010..1015
mem[1010] = 20
mem[1011] = 50
mem[1012] = 88
mem[1013] = 19
mem[1014] = 42
mem[1015] = 10

# Pointers to Vector 2 elements at addresses 1020..1025
mem[1020] = 1010
mem[1021] = 1011
mem[1022] = 1012
mem[1023] = 1013
mem[1024] = 1014
mem[1025] = 1015

# Elementwise min(Vector1[i], Vector2[i]) -> Vector2[i]
mem[1010] = min(mem[1000], mem[mem[1020]])
mem[1011] = min(mem[1001], mem[mem[1021]])
mem[1012] = min(mem[1002], mem[mem[1022]])
mem[1013] = min(mem[1003], mem[mem[1023]])
mem[1014] = min(mem[1004], mem[mem[1024]])
mem[1015] = min(mem[1005], mem[mem[1025]])
