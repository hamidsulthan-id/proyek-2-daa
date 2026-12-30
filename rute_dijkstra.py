import csv
import heapq
import time
import tracemalloc


class DisasterRouter:
    def __init__(self, edges_csv):
       
        self.edges = []
        with open(edges_csv, mode='r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                u = int(row['u'])
                v = int(row['v'])
                cost = float(row['cost'])
                self.edges.append((u, v, cost))

    def build_subgraph(self, max_nodes):
        # Siapkan daftar tetangga kosong sebanyak max_nodes
        adj = [[] for _ in range(max_nodes)]

        # Masukkan hanya jalan (edge) yang u dan v < max_nodes
        for u, v, cost in self.edges:
            if u < max_nodes and v < max_nodes:
                adj[u].append((v, cost))

        return adj

    def dijkstra(self, adj, start=0):
        n = len(adj)
        dist = [float('inf')] * n
        dist[start] = 0.0
        pq = [(0.0, start)]

        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]:
                continue

            for v, w in adj[u]:
                jarak_baru = d + w
                if jarak_baru < dist[v]:
                    dist[v] = jarak_baru
                    heapq.heappush(pq, (jarak_baru, v))

        return dist

    def run_benchmark(self, sizes=(50, 250, 1000, 5000)):
        print("=== HASIL PENGUJIAN GREEDY (DIJKSTRA) ===")
        print(f"{'Ukuran':<8} | {'Waktu (ms)':<12} | {'Memori (MB)':<12} | {'Rekursi':<8} | {'Cost (ke node akhir)'}")
        print("-" * 70)

        for size in sizes:
            adj = self.build_subgraph(size)

            tracemalloc.start()
            t0 = time.perf_counter()

            dist = self.dijkstra(adj, start=0)

            elapsed_ms = (time.perf_counter() - t0) * 1000
            _, peak_bytes = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            peak_mb = peak_bytes / (1024 * 1024)

            target_cost = dist[size - 1]
            print(f"{size:<8} | {elapsed_ms:<12.2f} | {peak_mb:<12.3f} | {0:<8} | {target_cost:.2f}")


if __name__ == '__main__':
    router = DisasterRouter('dataset/disaster_routing_edges_L5_50000.csv')
    router.run_benchmark()