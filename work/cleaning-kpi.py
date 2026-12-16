from IPython.display import display
import os
import pandas as pd
import numpy as np

# Data directory
DATA = r"C:\Users\Mahyar\Desktop\Task_CoverTech\data"

# Load the three original datasets
loop = pd.read_csv(
    os.path.join(DATA, "bms-cooling-loop-15min.csv"),
    parse_dates=["timestamp"]
)

site = pd.read_csv(
    os.path.join(DATA, "bms-site-hourly.csv"),
    parse_dates=["timestamp"]
)

fill = pd.read_csv(
    os.path.join(DATA, "filling-hourly-by-format.csv"),
    parse_dates=["timestamp"]
)

datasets = {
    "Cooling loop": loop,
    "Site weather": site,
    "Filling production": fill
}

# Expected timestamp intervals
expected_intervals = {
    "Cooling loop": pd.Timedelta(minutes=15),
    "Site weather": pd.Timedelta(hours=1),
    "Filling production": pd.Timedelta(hours=1)
}

print("DATASET OVERVIEW")
print("=" * 80)

for name, df in datasets.items():

    print(f"\n{'=' * 80}")
    print(f"DATASET: {name.upper()}")
    print("=" * 80)

    # Work on a sorted copy; original data remains unchanged
    data = df.copy()
    data["timestamp"] = pd.to_datetime(data["timestamp"])
    data = data.sort_values("timestamp").reset_index(drop=True)

    # --------------------------------------------------
    # 1. GENERAL INFORMATION
    # --------------------------------------------------

    print("\n1. GENERAL INFORMATION")
    print("-" * 60)

    print(f"Rows: {len(data):,}")
    print(f"Columns: {len(data.columns)}")
    print(f"First timestamp: {data['timestamp'].min()}")
    print(f"Last timestamp: {data['timestamp'].max()}")

    print("\nColumn names:")
    print(data.columns.tolist())

    print("\nData types:")
    print(data.dtypes)

    # --------------------------------------------------
    # 2. DUPLICATE TIMESTAMPS
    # --------------------------------------------------

    print("\n2. DUPLICATE TIMESTAMPS")
    print("-" * 60)

    duplicate_mask = data["timestamp"].duplicated(keep=False)
    duplicates = data.loc[duplicate_mask]

    print(f"Duplicated rows: {len(duplicates):,}")
    print(
        f"Duplicated timestamp values: "
        f"{duplicates['timestamp'].nunique():,}"
    )

    if not duplicates.empty:
        print("\nAll duplicate records:")
        display(duplicates)
    else:
        print("No duplicate timestamps found.")

    # --------------------------------------------------
    # 3. IRREGULAR TIMESTAMP INTERVALS
    # --------------------------------------------------

    print("\n3. IRREGULAR TIMESTAMP INTERVALS")
    print("-" * 60)

    expected = expected_intervals[name]

    intervals = data["timestamp"].diff()

    irregular_mask = intervals.notna() & (intervals != expected)

    irregular = pd.DataFrame({
        "Previous timestamp": data["timestamp"].shift(1),
        "Current timestamp": data["timestamp"],
        "Actual interval": intervals
    })

    irregular = irregular.loc[irregular_mask]

    print(f"Expected interval: {expected}")
    print(f"Number of irregular intervals: {len(irregular):,}")

    if not irregular.empty:
        display(irregular)
    else:
        print("No irregular intervals found.")

    # --------------------------------------------------
    # 4. COMPLETELY MISSING TIMESTAMPS
    # --------------------------------------------------

    print("\n4. COMPLETELY MISSING TIMESTAMPS")
    print("-" * 60)

    expected_timestamps = pd.date_range(
        start=data["timestamp"].min(),
        end=data["timestamp"].max(),
        freq=expected
    )

    missing_timestamps = expected_timestamps.difference(
        data["timestamp"]
    )

    print(f"Missing timestamps: {len(missing_timestamps):,}")

    if len(missing_timestamps) > 0:
        missing_dates = pd.DataFrame({
            "Missing timestamp": missing_timestamps
        })
        display(missing_dates)
    else:
        print("No completely missing timestamps found.")

    # --------------------------------------------------
    # 5. MISSING VALUES
    # --------------------------------------------------

    print("\n5. MISSING VALUES")
    print("-" * 60)

    missing_summary = data.isnull().sum()
    missing_summary = missing_summary[missing_summary > 0]

    total_missing = data.isnull().sum().sum()

    print(f"Total missing cells: {total_missing:,}")

    if not missing_summary.empty:

        print("\nMissing values by column:")
        display(
            missing_summary.rename("Missing count").to_frame()
        )

        print("\nAll rows containing missing values:")
        missing_rows = data.loc[data.isnull().any(axis=1)]
        display(missing_rows)

    else:
        print("No missing values found.")

    # --------------------------------------------------
    # 6. DATASET SUMMARY
    # --------------------------------------------------

    print("\n6. DATASET SUMMARY")
    print("-" * 60)

    print(f"Total rows: {len(data):,}")
    print(f"Duplicate rows: {len(duplicates):,}")
    print(f"Irregular intervals: {len(irregular):,}")
    print(f"Missing timestamps: {len(missing_timestamps):,}")
    print(f"Missing cells: {total_missing:,}")

    print("\nInspection completed.")

