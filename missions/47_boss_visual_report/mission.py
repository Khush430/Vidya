# BOSS CASE: Why Did Sales Drop?
# df has columns: month (1..12), region ("north", "south", "east"), sales
# Q3 = months 7-9, Q4 = months 10-12.

import matplotlib.pyplot as plt


def findings(df):
    # Return a dict:
    #   "q3_total", "q4_total"   total sales in each quarter (floats)
    #   "change_pct"             total % change Q3 -> Q4, rounded to 1 dp
    #   "change_by_region"       {region: Q4 total minus Q3 total}
    #   "biggest_drop_region"    the region with the most negative change
    #   "others_change_pct"      % change of all OTHER regions combined, 1 dp
    #   "headline"               one sentence built from those numbers. It must
    #                            contain the region in Title Case ("North"), the
    #                            size of the total fall and the others' growth.
    pass   # YOUR CODE HERE


def build_report(df):
    # ONE figure, four panels (plt.subplots(2, 2)), in this order:
    #   [0, 0] total sales per month: a line through all 12 months
    #   [0, 1] one line per region, with a legend
    #   [1, 0] bars of each region's Q3 -> Q4 change, most negative first
    #   [1, 1] each region's share of Q4 sales
    # Every panel gets a title. fig.suptitle(...) is the headline.
    pass   # YOUR CODE HERE


if __name__ == "__main__":
    import pandas as pd
    from pathlib import Path
    sales = {
        "north": [100, 102, 98, 101, 99, 103, 100, 102, 104, 62, 58, 60],
        "south": [80, 81, 79, 82, 80, 83, 81, 82, 84, 85, 86, 86],
        "east": [50, 49, 51, 50, 52, 51, 50, 52, 53, 54, 55, 55],
    }
    df = pd.DataFrame([(mo, r, s) for r, ss in sales.items() for mo, s in enumerate(ss, 1)],
                      columns=["month", "region", "sales"])
    fig = build_report(df)
    if fig is not None:
        fig.savefig(Path(__file__).parent / "preview.png", dpi=120, bbox_inches="tight")
        print("Saved preview.png")
