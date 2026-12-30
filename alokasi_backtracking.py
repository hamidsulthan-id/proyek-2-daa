import csv
import sys
import time
import tracemalloc

# Batas rekursi proyek (<= 1000)
sys.setrecursionlimit(1000)


class AllocationBacktracking:
    def __init__(self, items_csv):
        self.items = []
        with open(items_csv, mode='r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                berat = int(float(row['weight_kg']))
                urgency = int(float(row['urgency_value']))
                self.items.append((berat, urgency))

    def knapsack_bt(self, max_items, kapasitas_w, timeout_sec=2.0):
        subset = self.items[:max_items]
        n = len(subset)

        # Prefix/suffix sum sisa urgency_value untuk Bound Pruning
        sisa_nilai = [0] * (n + 1)
        for i in range(n - 1, -1, -1):
            sisa_nilai[i] = sisa_nilai[i + 1] + subset[i][1]

        best = [0]
        max_depth = [0]
        timed_out = [False]
        start_time = time.perf_counter()

        def bt(idx, b_skrg, n_skrg, depth):
            if timed_out[0]:
                return
            if time.perf_counter() - start_time > timeout_sec:
                timed_out[0] = True
                return
            if depth > max_depth[0]:
                max_depth[0] = depth

            # 1. Feasibility Pruning (berat melebihi kapasitas truk)
            if b_skrg > kapasitas_w:
                return
            # 2. Bound Pruning (meski semua sisa diambil, tidak bisa mengalahkan best)
            if n_skrg + sisa_nilai[idx] <= best[0]:
                return
            if idx == n:
                best[0] = n_skrg
                return

            berat, urgency = subset[idx]
            # Cabang 1: Ambil barang ini
            bt(idx + 1, b_skrg + berat, n_skrg + urgency, depth + 1)
            # Cabang 2: Lewati barang ini
            bt(idx + 1, b_skrg, n_skrg, depth + 1)

        try:
            bt(0, 0, 0, 0)
            status = "OK" if not timed_out[0] else "TIMEOUT (>2s)"
        except RecursionError:
            status = "STACK OVERFLOW"

        return best[0], max_depth[0], status

    def run_benchmark(self, sizes=(50, 250, 1000, 5000), kapasitas_w=500):
        print("=== HASIL PENGUJIAN BACKTRACKING (BARANG) ===")
        print(f"{'Ukuran':<8} | {'Waktu (ms)':<12} | {'Memori (MB)':<12} | {'Rekursi':<8} | {'urgency_val':<12} | {'Status'}")
        print("-" * 80)

        for size in sizes:
            tracemalloc.start()
            t0 = time.perf_counter()

            max_urgency, depth, status = self.knapsack_bt(size, kapasitas_w)

            elapsed_ms = (time.perf_counter() - t0) * 1000
            _, peak_bytes = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            peak_mb = peak_bytes / (1024 * 1024)

            print(f"{size:<8} | {elapsed_ms:<12.2f} | {peak_mb:<12.4f} | {depth:<8} | {max_urgency:<12} | {status}")


if __name__ == '__main__':
    bt_allocator = AllocationBacktracking('dataset/disaster_allocation_items_S5_2000.csv')
    bt_allocator.run_benchmark(kapasitas_w=500)