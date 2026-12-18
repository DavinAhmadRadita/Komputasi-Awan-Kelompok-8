"""
Tugas 10 - Load Test Sederhana

Mengirim banyak request konkuren ke Load Balancer (http://localhost:8080)
dan menghitung berapa kali masing-masing instance app menangani request,
untuk membuktikan distribusi beban.
"""

import os
import urllib.request
import threading
import time
from collections import Counter

TARGET_URL = os.environ.get("TARGET_URL", "http://127.0.0.1:8080/")
TOTAL_REQUESTS = 300
CONCURRENCY = 30

hasil = Counter()
latencies = []
lock = threading.Lock()
semaphore = threading.Semaphore(CONCURRENCY)


def kirim_request():
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(TARGET_URL, timeout=5) as resp:
            body = resp.read().decode("utf-8").strip()
            elapsed_ms = (time.perf_counter() - t0) * 1000
            if ":" in body:
                instance_id = body.split(":", 1)[1].strip()
            else:
                instance_id = body or "UNKNOWN"
            with lock:
                hasil[instance_id] += 1
                latencies.append(elapsed_ms)
    except Exception:
        with lock:
            hasil["ERROR"] += 1
    finally:
        semaphore.release()


def main():
    print(f"Mengirim {TOTAL_REQUESTS} request dengan concurrency {CONCURRENCY} ke {TARGET_URL} ...")
    start = time.perf_counter()

    threads = []
    for _ in range(TOTAL_REQUESTS):
        semaphore.acquire()
        t = threading.Thread(target=kirim_request)
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    durasi = time.perf_counter() - start
    sukses = sum(v for k, v in hasil.items() if k != "ERROR")
    errors = hasil.get("ERROR", 0)
    throughput = TOTAL_REQUESTS / durasi if durasi > 0 else 0

    print(f"\nSelesai dalam {durasi:.2f} detik ({throughput:.1f} req/s)")
    print(f"Sukses: {sukses} | Error: {errors}")
    if latencies:
        sorted_lat = sorted(latencies)
        avg_lat = sum(sorted_lat) / len(sorted_lat)
        p95_idx = min(len(sorted_lat) - 1, int(len(sorted_lat) * 0.95))
        print(f"Latensi rata-rata: {avg_lat:.1f} ms | P95: {sorted_lat[p95_idx]:.1f} ms")

    print("Distribusi beban per instance:")
    for instance_id, jumlah in hasil.most_common():
        persen = (jumlah / TOTAL_REQUESTS) * 100
        print(f"  {instance_id}: {jumlah} request ({persen:.1f}%)")


if __name__ == "__main__":
    main()
