print("--------------------------------------------------------------------------")


nodes_2 = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']
edges_2 = [
    ('A', 'B'), ('A', 'C'), ('A', 'D'),
    ('B', 'E'),
    ('C', 'F'),
    ('D', 'G'),
    ('E', 'H'), ('F', 'H'), ('G', 'H'),
    ('E', 'F'), ('F', 'G')
]

n2 = len(nodes_2)
adj_2 = [[0] * n2 for _ in range(n2)]
idx_2 = {node: i for i, node in enumerate(nodes_2)}

for u, v in edges_2:
    adj_2[idx_2[u]][idx_2[v]] = 1

print("Graph (ii) Adjacency Matrix:")
print("   ", " ".join(nodes_2))
for i, row in enumerate(adj_2):
    print(f"{nodes_2[i]}: ", row)


print("--------------------------------------------------------------------------")
