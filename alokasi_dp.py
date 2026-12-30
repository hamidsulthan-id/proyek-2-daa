import csv
import time
import tracemalloc


class AllocationDP:
    def __init__(self, items_csv):
        # Baca daftar barang dari CSV dan simpan ke self.items
        self.items = []
        with open(items_csv, mode='r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Sesuaikan nama kolom dengan isi CSV-mu jika berbeda
              berat = int(float(row['weight_kg']))
              urgency = int(float(row['urgency_value']))
            self.items.append((berat, urgency))

    def knapsack_dp_1d(self, max_items, kapasitas_w):
        # Potong jumlah barang sesuai ukuran uji (jika data < max_items, pakai semua)
        subset = self.items[:max_items]

        # Array DP 1D: indeks = kapasitas (0..kapasitas_w), isi = urgency_val maksimal
        dp = [0] * (kapasitas_w + 1)

        for berat, urgency in subset:
            # WAJIB loop mundur agar 1 barang tidak terambil berkali-kali (0/1 Knapsack)
            for w in range(kapasitas_w, berat - 1, -1):
                nilai_baru = dp[w - berat] + urgency
                if nilai_baru > dp[w]:
                    dp[w] = nilai_baru

        # Iteratif -> kedalaman rekursi = 0
        return dp[kapasitas_w], 0

    def run_benchmark(self, sizes=(50, 250, 1000, 5000), kapasitas_w=500):
        print("=== HASIL PENGUJIAN DYNAMIC PROGRAMMING 1D (BARANG) ===")
        print(f"{'Ukuran':<8} | {'Waktu (ms)':<12} | {'Memori (MB)':<12} | {'Rekursi':<8} | {'urgency_val'}")
        print("-" * 66)

        for size in sizes:
            tracemalloc.start()
            t0 = time.perf_counter()

            max_urgency, depth = self.knapsack_dp_1d(size, kapasitas_w)

            elapsed_ms = (time.perf_counter() - t0) * 1000
            _, peak_bytes = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            peak_mb = peak_bytes / (1024 * 1024)

            print(f"{size:<8} | {elapsed_ms:<12.2f} | {peak_mb:<12.4f} | {depth:<8} | {max_urgency}")


if __name__ == '__main__':
    allocator = AllocationDP('dataset/disaster_allocation_items_S5_2000.csv')
    allocator.run_benchmark(kapasitas_w=500)