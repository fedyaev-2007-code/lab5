import csv
import struct
import random
import time
import os

def generate_data(target_gb=1.1):
    csv_file = "data.csv"
    bin_file = "data.bin"
    target_bytes = target_gb * 1024 * 1024 * 1024
    bin_format = "iififf"
    
    with open(csv_file, 'w', newline='') as f_csv, open(bin_file, 'wb') as f_bin:
        writer = csv.writer(f_csv)
        header = ["id_датчика", "время", "температура", "влажность", "давление", "скорость_ветра"]
        writer.writerow(header)
        
        count = 0
        current_bytes = 0
        while current_bytes < target_bytes:
            row = [
                random.randint(1000, 9999),
                random.randint(1600000000, 1700000000),
                round(random.uniform(-30.0, 40.0), 2),
                random.randint(0, 100),
                round(random.uniform(980.0, 1050.0), 1),
                round(random.uniform(0.0, 25.0), 1)
            ]
            writer.writerow(row)
            f_bin.write(struct.pack(bin_format, *row))
            current_bytes = f_csv.tell()
            count += 1
            
if __name__ == "__main__":
    generate_data(1.1)