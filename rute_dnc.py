import csv
import heapq
import time
import tracemalloc


class DisasterRouterDnC:
    def __init__(self, nodes_csv, edges_csv):
        # 1. Baca koordinat x tiap node dari file CSV nodes
        self.node_x = {}
        with open(nodes_csv, mode='r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                node_id = int(row['node_id'])
                self.node_x[node_id] = float(row['x'])

        # 2. Baca semua edge dari file CSV edges
        self.edges = []
        with open(edges_csv, mode='r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                u = int(row['u'])
                v = int(row['v'])
                cost = float(row['cost'])
                self.edges.append((u, v, cost))

    def build_subgraph(self, max_nodes):
        adj = [[] for _ in range(max_nodes)]
        for u, v, cost in self.edges:
            if u < max_nodes and v < max_nodes:
                adj[u].append((v, cost))
        return adj

    def dc_routing(self, adj, start=0):
        n = len(adj)
        dist = [float('inf')] * n
        dist[start] = 0.0

        # TAHAP 1: DIVIDE (Bagi peta jadi Kiri: x < 0, Kanan: x >= 0)
        left = [i for i in range(n) if self.node_x.get(i, 0.0) < 0]
        right = [i for i in range(n) if self.node_x.get(i, 0.0) >= 0]

        # Kumpulkan jalan jembatan (crossing edges) yang menyeberangi Kiri <-> Kanan
        crossing = []
        for u in range(n):
            sisi_u = self.node_x.get(u, 0.0) < 0
            for v, w in adj[u]:
                if sisi_u != (self.node_x.get(v, 0.0) < 0):
                    crossing.append((u, v, w))

        # TAHAP 2: CONQUER (Selesaikan Dijkstra lokal di masing-masing sisi)
        def solve_local(subset):
            allowed = set(subset)
            pq = [(dist[u], u) for u in subset if dist[u] < float('inf')]
            heapq.heapify(pq)
            while pq:
                d, u = heapq.heappop(pq)
                if d > dist[u]:
                    continue
                for v, w in adj[u]:
                    if v in allowed and d + w < dist[v]:
                        dist[v] = d + w
                        heapq.heappush(pq, (d + w, v))

        solve_local(right)
        solve_local(left)

        # TAHAP 3: COMBINE (Relaksasi crossing edges berulang sampai stabil)
        changed = True
        iters = 0
        while changed and iters < 5:
            changed = False
            for u, v, w in crossing:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    changed = True
            iters += 1

        # Mengembalikan jarak dan kedalaman rekursi (1 level partisi)
        return dist, 1

    def run_benchmark(self, sizes=(50, 250, 1000, 5000)):
        print("=== HASIL PENGUJIAN DIVIDE AND CONQUER (RUTE) ===")
        print(f"{'Ukuran':<8} | {'Waktu (ms)':<12} | {'Memori (MB)':<12} | {'Rekursi':<8} | {'Cost (ke node akhir)'}")
        print("-" * 70)

        for size in sizes:
            adj = self.build_subgraph(size)

            tracemalloc.start()
            t0 = time.perf_counter()

            dist, depth = self.dc_routing(adj, start=0)

            elapsed_ms = (time.perf_counter() - t0) * 1000
            _, peak_bytes = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            peak_mb = peak_bytes / (1024 * 1024)

            target_cost = dist[size - 1]
            print(f"{size:<8} | {elapsed_ms:<12.2f} | {peak_mb:<12.3f} | {depth:<8} | {target_cost:.2f}")


if __name__ == '__main__':
    router_dnc = DisasterRouterDnC(
        'dataset/disaster_routing_nodes_L5_5000.csv',
        'dataset/disaster_routing_edges_L5_50000.csv'
    )
    router_dnc.run_benchmark()