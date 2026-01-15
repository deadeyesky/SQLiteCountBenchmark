import sqlite3
import random
import string
import time
import statistics
import matplotlib.pyplot as plt

# --------------------------
# Config
# --------------------------
NUM_RECORDS = 100000
NUM_RUNS = 30
DB_PATH = "count_index_benchmark.sqlite"
TABLE_NAME = "records"

def random_string(length=10):
    return ''.join(random.choices(string.ascii_letters, k=length))

# --------------------------
# Database setup
# --------------------------
def create_database():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute(f"DROP TABLE IF EXISTS {TABLE_NAME}")
    c.execute(f"""
        CREATE TABLE {TABLE_NAME} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            col_text TEXT,
            col_num INTEGER
        )
    """)

    conn.commit()
    conn.close()

def populate_data():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    data = [(random_string(), random.randint(0, 1000)) for _ in range(NUM_RECORDS)]
    c.executemany(f"INSERT INTO {TABLE_NAME} (col_text, col_num) VALUES (?, ?)", data)

    # ✅ Create index on col_num
    c.execute(f"CREATE INDEX IF NOT EXISTS idx_col_num ON {TABLE_NAME}(col_num)")

    conn.commit()
    conn.close()

# --------------------------
# Benchmarking
# --------------------------
def time_query(query):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    start = time.perf_counter()
    c.execute(query)
    _ = c.fetchone()
    end = time.perf_counter()

    conn.close()
    return (end - start) * 1000  # ms

def benchmark():
    times_count_star = []
    times_count_col = []

    for _ in range(NUM_RUNS):
        # Count all rows
        t1 = time_query(f"SELECT COUNT(*) FROM {TABLE_NAME}")
        times_count_star.append(t1)

        # Count indexed column
        t2 = time_query(f"SELECT COUNT(col_num) FROM {TABLE_NAME}")
        times_count_col.append(t2)

    return times_count_star, times_count_col

# --------------------------
# Plotting
# --------------------------
def plot_results(times1, times2):
    plt.figure(figsize=(6, 8))
    plt.boxplot([times1, times2], vert=True, labels=["COUNT(*)", "COUNT(indexed_column)"])
    plt.ylabel("Query Time (ms)")
    plt.title("SQLite COUNT(*) vs COUNT(indexed column) Performance")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("count_index_benchmark_plot.png")
    plt.show()

# --------------------------
# Main
# --------------------------
def main():
    print("Creating database...")
    create_database()

    print("Populating data...")
    populate_data()

    print("Running benchmarks...")
    times_star, times_col = benchmark()

    avg_star = statistics.mean(times_star)
    avg_col = statistics.mean(times_col)

    print(f"\nCOUNT(*) Average Time:          {avg_star:.6f} ms")
    print(f"COUNT(indexed column) Avg Time: {avg_col:.6f} ms")

    if avg_star < avg_col:
        print("\n✅ COUNT(*) is faster on average.")
    elif avg_col < avg_star:
        print("\n✅ COUNT(indexed column) is faster on average.")
    else:
        print("\n⚖️  They perform about the same.")

    print("\nPlotting results...")
    plot_results(times_star, times_col)

if __name__ == "__main__":
    main()

