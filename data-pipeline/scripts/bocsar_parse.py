import pandas as pd

CSV_PATH = "raw/bocsar/SuburbData26Q1.csv"

TARGET_SUBURBS = ["Surry Hills", "Newtown", "Bondi"]

def load_and_filter():
    df = pd.read_csv(CSV_PATH)

    df_filtered = df[df["Suburb"].isin(TARGET_SUBURBS)]

    print(f"Rows after filtering to target suburbs: {len(df_filtered)}")
    print(df_filtered[["Suburb", "Offence category", "Subcategory"]].head(15))

    # Show total incidents in the most recent 12 months per suburb, as a sanity check
    recent_months = [col for col in df.columns if col not in
                      ["Suburb", "Offence category", "Subcategory"]][-12:]
    print(f"\nMost recent 12 months in data: {recent_months}")

    df_filtered = df_filtered.copy()
    df_filtered["total_recent_12mo"] = df_filtered[recent_months].sum(axis=1)

    summary = df_filtered.groupby("Suburb")["total_recent_12mo"].sum()
    print("\nTotal incidents (all offence types) in last 12 months, by suburb:")
    print(summary)

if __name__ == "__main__":
    load_and_filter()



# import pandas as pd

# CSV_PATH = "raw/bocsar/SuburbData26Q1.csv"

# def inspect():
#     df = pd.read_csv(CSV_PATH)
#     print("Shape (rows, columns):", df.shape)
#     print("\nColumn names (first 5):", list(df.columns[:5]))
#     print("\nFirst 10 unique suburbs:")
#     print(df["Suburb"].unique()[:10])
#     print("\nLast 10 unique suburbs:")
#     print(df["Suburb"].unique()[-10:])

# if __name__ == "__main__":
#     inspect()



