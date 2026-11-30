
print("labtask4")
print("--------------------------------------------------------------------------")
print("--------------------------------------------------------------------------")

n = 6
e = 7
arr = ['S', 'A', 'B', 'C', 'E', 'H']
edges = [
    ('S', 'A'), ('S', 'H'),
    ('A', 'B'), ('A', 'E'),
    ('B', 'E'), ('B', 'H'),
    ('C', 'E')
]

adj = [[0] * n for _ in range(n)]
idx = {node: i for i, node in enumerate(arr)}

for u, v in edges:
    adj[idx[u]][idx[v]] = 1
    adj[idx[v]][idx[u]] = 1

print("Graph (iv) Adjacency Matrix:")
print("  ", " ".join(arr))
for i, row in enumerate(adj):
    print(f"{arr[i]}: ", row)

print("--------------------------------------------------------------------------")
print("--------------------------------------------------------------------------")
