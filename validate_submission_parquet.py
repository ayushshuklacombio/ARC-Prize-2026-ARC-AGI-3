import pandas as pd
import pyarrow.parquet as pq

# Test generating a submission.parquet matching the harness specification
df = pd.DataFrame(
    [["1_0", "1", True, 1]],
    columns=["row_id", "game_id", "end_of_game", "score"]
)
parquet_path = "smoke_submission.parquet"
df.to_parquet(parquet_path, index=False)

# Validate schema
table = pq.read_table(parquet_path)
print("Schema:")
print(table.schema)
print("\nData:")
print(table.to_pandas())

expected_cols = ["row_id", "game_id", "end_of_game", "score"]
assert list(table.column_names) == expected_cols, f"Expected {expected_cols}, got {table.column_names}"
assert len(table) == 1, "Expected 1 row for smoke artifact"
print("\nValidation PASSED: submission.parquet conforms to official competition harness schema.")
