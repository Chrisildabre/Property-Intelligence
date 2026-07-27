# import pandas as pd

# EXCEL_PATH = "raw/abs/SA2_population_2024-25.xlsx"

# COLUMN_NAMES = [
#     "GCCSA code", "GCCSA name", "SA4 code", "SA4 name",
#     "SA3 code", "SA3 name", "SA2 code", "SA2 name",
#     "ERP 2024", "ERP 2025", "ERP change no.", "ERP change pct",
#     "Natural increase", "Net internal migration", "Net overseas migration",
#     "Area km2", "Population density 2025"
# ]

# TARGET_SUBURBS = ["Surry Hills", "Newtown", "Bondi"]

# def load_population():
#     df = pd.read_excel(
#         EXCEL_PATH,
#         sheet_name="Table 1",
#         skiprows=6,       # skip title rows + merged header rows
#         header=None,
#         names=COLUMN_NAMES
#     )

#     # Drop any fully blank trailing rows
#     df = df.dropna(subset=["SA2 name"])

#     matches = df[df["SA2 name"].isin(TARGET_SUBURBS)]
#     print("Matches found:")
#     print(matches[["SA2 name", "ERP 2025", "Area km2", "Population density 2025"]])

# if __name__ == "__main__":
#     load_population()


# import pandas as pd

# EXCEL_PATH = "raw/abs/SA2_population_2024-25.xlsx"

# COLUMN_NAMES = [
#     "GCCSA code", "GCCSA name", "SA4 code", "SA4 name",
#     "SA3 code", "SA3 name", "SA2 code", "SA2 name",
#     "ERP 2024", "ERP 2025", "ERP change no.", "ERP change pct",
#     "Natural increase", "Net internal migration", "Net overseas migration",
#     "Area km2", "Population density 2025"
# ]

# TARGET_SUBURBS = ["Surry Hills", "Newtown", "Bondi"]

# def load_population():
#     df = pd.read_excel(
#         EXCEL_PATH,
#         sheet_name="Table 1",
#         skiprows=6,
#         header=None,
#         names=COLUMN_NAMES
#     )
#     df = df.dropna(subset=["SA2 name"])

#     for target in TARGET_SUBURBS:
#         matches = df[df["SA2 name"].str.contains(target, case=False, na=False)]
#         print(f"\nSA2 names containing '{target}':")
#         print(matches[["SA2 name", "ERP 2025"]])

# if __name__ == "__main__":
#     load_population()



import pandas as pd

EXCEL_PATH = "raw/abs/SA2_population_2024-25.xlsx"

COLUMN_NAMES = [
    "GCCSA code", "GCCSA name", "SA4 code", "SA4 name",
    "SA3 code", "SA3 name", "SA2 code", "SA2 name",
    "ERP 2024", "ERP 2025", "ERP change no.", "ERP change pct",
    "Natural increase", "Net internal migration", "Net overseas migration",
    "Area km2", "Population density 2025"
]

# Maps our project's suburb labels to the exact ABS SA2 name
SUBURB_TO_SA2 = {
    "Surry Hills": "Surry Hills",
    "Newtown": "Newtown (NSW)",
    "Bondi": "Bondi Beach - North Bondi",
}

def load_population():
    df = pd.read_excel(
        EXCEL_PATH,
        sheet_name="Table 1",
        skiprows=6,
        header=None,
        names=COLUMN_NAMES
    )
    df = df.dropna(subset=["SA2 name"])

    df_filtered = df[df["SA2 name"].isin(SUBURB_TO_SA2.values())]
    print(df_filtered[["SA2 name", "ERP 2025", "Area km2", "Population density 2025"]])

if __name__ == "__main__":
    load_population()