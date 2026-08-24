import pandas as pd

CORRESPONDENCE_PATH = "processed/postcode_suburb_correspondence.csv"
APPROVALS_XLSX_PATH = "raw/development/greater_sydney_approvals.xlsx"

# Suburbs with the most postcodes, per the correspondence table diagnostic
SUBURBS_TO_CHECK = [
    "Austral - Greendale",
    "Petersham - Stanmore",
    "Bayview - Elanora Heights",
    "Bankstown",
    "Schofields",
    "Bilpin - Colo - St Albans",
    "Dural - Kenthurst - Wisemans Ferry",
    "Douglas Park - Appin",
    "Kurrajong Heights - Ebenezer",
]


def main():
    correspondence = pd.read_csv(CORRESPONDENCE_PATH)
    rent = pd.read_excel(APPROVALS_XLSX_PATH, sheet_name="Postcode Rent")
    rent["Date"] = pd.to_datetime(rent["Date"])
    rent = rent[(rent["Dwelling Type"] == "Total") & (rent["Aggregated Dwelling Type"] == "Total")]

    for suburb in SUBURBS_TO_CHECK:
        sub_postcodes = correspondence[correspondence["suburb"] == suburb].sort_values("weight", ascending=False)
        if len(sub_postcodes) < 2:
            continue  # only care about actual multi-postcode cases

        print(f"\n{'=' * 70}")
        print(f"{suburb}  ({len(sub_postcodes)} postcodes)")
        print(f"{'=' * 70}")
        print(sub_postcodes[["postcode", "weight"]].to_string(index=False))

        # Pivot: rows = quarter, columns = postcode, values = median weekly rent
        pcs = sub_postcodes["postcode"].tolist()
        pc_rent = rent[rent["Postcode"].isin(pcs)]
        pivot = pc_rent.pivot_table(index="Date", columns="Postcode", values="Median weekly rent")

        if pivot.empty:
            print("  (no rent data for any of these postcodes)")
            continue

        print("\nQuarterly median rent by postcode:")
        print(pivot.to_string())

        # Quick divergence signal: correlation between postcode rent series
        # (only meaningful where 2+ postcodes have overlapping non-null quarters)
        if pivot.shape[1] >= 2:
            corr = pivot.corr()
            print("\nCorrelation between postcodes' rent series:")
            print(corr.round(3).to_string())


if __name__ == "__main__":
    main()