print("--------------------------------------------------------------------------")

nodes_3 = ['S', 'A', 'B', 'C', 'D', 'G']
edges_3 = [
    ('S', 'A'), ('S', 'D'),
    ('A', 'B'),
    ('B', 'C'),
    ('C', 'G'),
    ('D', 'G')
]

n3 = len(nodes_3)
adj_3 = [[0] * n3 for _ in range(n3)]
idx_3 = {node: i for i, node in enumerate(nodes_3)}

for u, v in edges_3:
    adj_3[idx_3[u]][idx_3[v]] = 1

print("Graph (iii) Adjacency Matrix:")
print("  ", " ".join(nodes_3))
for i, row in enumerate(adj_3):
    print(f"{nodes_3[i]}: ", row)

print("--------------------------------------------------------------------------")
