# SQLite `GROUP BY` vs `DENSE_RANK`

Simple benchmark of SQLite3 using Python to test comparable queries for a test case

## How to run

1. Make sure that you have uv installed.
2. Run `uv venv --python 3.13.8 && uv sync` to install the virtual environment and add the dependencies.
2. After installing it, run `uv run main.py`.
4. To view the results, open up the count_index_benchmark_plot.png image to see the box and whisker plot.

Here is an example:

Table schema:
```sql
CREATE TABLE records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            col_text TEXT,
            col_num INTEGER
        )
CREATE INDEX IF NOT EXISTS idx_col_num ON records(col_num)
```

Query 1:
```sql
SELECT COUNT(*) FROM records
```

Query 2:
```sql
SELECT COUNT(col_num) FROM records
```

![bench_results](count_index_benchmark_plot.png)

You can change the executing code in `main.py` to test different configurations of the query.
