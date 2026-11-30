
print("labtask4")
print("--------------------------------------------------------------------------")



nodes_4 = ['S', 'A', 'B', 'C', 'E', 'H']
edges_4 = [
    ('S', 'A'), ('S', 'C'),
    ('A', 'B'), ('A', 'E'),
    ('B', 'H'),
    ('C', 'B'), ('C', 'E'),
    ('E', 'C')
]

n4 = len(nodes_4)
adj_4 = [[0] * n4 for _ in range(n4)]
idx_4 = {node: i for i, node in enumerate(nodes_4)}

for u, v in edges_4:
    adj_4[idx_4[u]][idx_4[v]] = 1

print("Graph (iv) Adjacency Matrix:")
print("  ", " ".join(nodes_4))
for i, row in enumerate(adj_4):
    print(f"{nodes_4[i]}: ", row)

print("--------------------------------------------------------------------------")
