import csv
import os
import heapq
import time
import tempfile

def external_sort_csv(input_file, output_file, key_index, memory_limit_mb=100):
    chunks = []
    split_start = time.time()
    with open(input_file, 'r') as f:
        header = f.readline().strip().split(',')
        reader = csv.reader(f)
        chunk = []
        current_mem = 0
        for row in reader:
            if not row: continue
            chunk.append(row)
            current_mem += 64
            if current_mem > memory_limit_mb * 1024 * 1024:
                chunk.sort(key=lambda x: float(x[key_index]))
                tmp = tempfile.NamedTemporaryFile(delete=False, mode='w', newline='')
                csv.writer(tmp).writerows(chunk)
                tmp.close()
                chunks.append(tmp.name)
                chunk = []
                current_mem = 0
        if chunk:
            chunk.sort(key=lambda x: float(x[key_index]))
            tmp = tempfile.NamedTemporaryFile(delete=False, mode='w', newline='')
            csv.writer(tmp).writerows(chunk)
            tmp.close()
            chunks.append(tmp.name)
    split_time = time.time() - split_start

    merge_start = time.time()
    with open(output_file, 'w', newline='') as f_out:
        writer = csv.writer(f_out)
        writer.writerow(header)
        files = [open(c, 'r') for c in chunks]
        readers = [csv.reader(f) for f in files]
        heap = []
        for i, r in enumerate(readers):
            try:
                row = next(r)
                heapq.heappush(heap, (float(row[key_index]), i, row))
            except StopIteration: pass
        while heap:
            val, idx, row = heapq.heappop(heap)
            writer.writerow(row)
            try:
                next_row = next(readers[idx])
                heapq.heappush(heap, (float(next_row[key_index]), idx, next_row))
            except StopIteration: pass
        for f in files: f.close()
        for c in chunks: os.remove(c)
    merge_time = time.time() - merge_start
    return split_time, merge_time