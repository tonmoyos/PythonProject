print("--------------------------------------------------------------------------")



nodes_1 = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']
edges_1 = [
    ('A', 'B'), ('A', 'C'), ('A', 'D'),
    ('B', 'E'),
    ('C', 'F'),
    ('D', 'G'),
    ('E', 'H'), ('F', 'H'), ('G', 'H')
]

n1 = len(nodes_1)
adj_1 = [[0] * n1 for _ in range(n1)]
idx_1 = {node: i for i, node in enumerate(nodes_1)}


for u, v in edges_1:
    adj_1[idx_1[u]][idx_1[v]] = 1



print("Graph (i) Adjacency Matrix:")
print("   ", " ".join(nodes_1))
for i, row in enumerate(adj_1):
    print(f"{nodes_1[i]}: ", row)

print("--------------------------------------------------------------------------")
