"""Part 1: run the Airbnb market simulation and save the graphs.

Run it from the repository root (the folder with this file):

    python main.py

It simulates 15 years (180 monthly steps) of a 10 x 10 city twice, with the
same random seed:
- with the original bidding rule (v0): reports/graph1.png and
  reports/graph2_v0.png
- with our proposed bidding rule (v1): reports/graph2_v1.png
The seed makes the results the same every time the file is run.
"""
import random

import matplotlib
matplotlib.use("Agg")  # we only save the graphs to files, no window needed
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import pandas as pd

from final_project.city import City

SEED = 42
STEPS = 180  # 15 years x 12 months

area_rates = {
    0: (100, 200),
    1: (50, 250),
    2: (250, 350),
    3: (150, 450),
}

# One colour per area of origin, and a readable name for the legend
area_colours = {0: "#1b9e77", 1: "#d95f02", 2: "#7570b3", 3: "#e7298a"}
area_names = {
    0: "0: bottom-left (rates 100-200)",
    1: "1: bottom-right (rates 50-250)",
    2: "2: top-left (rates 250-350)",
    3: "3: top-right (rates 150-450)",
}


def run_simulation(bid_rule):
    """Simulate STEPS months with one bidding rule.

    Returns the city at the end and a list with one dict per sale.
    """
    # Same seed before each run: both rules start from the same city
    # (setup() draws the rates) and the results can be repeated
    random.seed(SEED)
    city = City(size=10, area_rates=area_rates, bid_rule=bid_rule)
    city.initialize()

    sales = []
    for _ in range(STEPS):
        transactions = city.iterate()
        for t in transactions:
            sales.append({"step": city.step, "price": t["bid_price"]})
    return city, sales


def host_wealth(city, host):
    """Wealth = profits + most recent sale price of every owned listing."""
    value = 0
    for place_id in host.assets:
        place = city.places[place_id]
        value += place.price[max(place.price)]
    return host.profits + value


def print_summary(city, sales, bid_rule):
    """Print the key numbers of one run."""
    owners = [host for host in city.hosts if len(host.assets) > 0]
    richest = max(city.hosts, key=lambda host: host_wealth(city, host))
    print(f"Rule {bid_rule}: {len(sales)} sales in {STEPS} months, "
          f"{len(owners)} hosts still own a listing, richest host "
          f"{richest.host_id} has {host_wealth(city, richest):,.0f}")


def plot_wealth(city, path):
    """Graph 1: one bar per host, sorted by wealth, coloured by area."""
    hosts = sorted(city.hosts, key=lambda host: host_wealth(city, host))
    wealth = [host_wealth(city, host) / 1e6 for host in hosts]
    colours = [area_colours[host.area] for host in hosts]

    # Share of all the wealth held by the 10 richest hosts (for the title)
    top10_share = sum(wealth[-10:]) / sum(wealth)

    plt.figure(figsize=(12, 5.5))
    plt.bar(range(len(hosts)), wealth, color=colours)
    plt.title(f"After 15 years the 10 richest hosts hold {top10_share:.0%} "
              "of all the wealth (original rule)")
    plt.xlabel("100 hosts, sorted from least to most wealthy")
    plt.ylabel("Wealth after 15 years (millions)")
    plt.xticks([])
    plt.xlim(-1, len(hosts))
    # Legend: one coloured box per area of origin
    handles = [Patch(color=area_colours[a], label=area_names[a])
               for a in area_colours]
    plt.legend(handles=handles, title="Area of origin", loc="upper left")
    plt.figtext(0.01, 0.01, "Wealth = profits + most recent sale price of "
                "every listing owned. Seed 42, 180 monthly steps.",
                fontsize=8, color="grey")
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()


def plot_sale_prices(city, sales, title, path):
    """Graph 2: price of every sale over time (log scale).

    Both versions (v0 and v1) use the same axes so they can be compared.
    """
    sales_df = pd.DataFrame(sales)
    sales_df["year"] = sales_df["step"] / 12
    # Year of the sale as a whole number (months 1-12 -> year 1, ...)
    sales_df["year_number"] = (sales_df["step"] - 1) // 12 + 1
    yearly = sales_df.groupby("year_number").agg(
        median_price=("price", "median"), n_sales=("price", "count"))

    # Range of the starting values (900 nights x rate) of all listings
    start_values = [place.price[0] for place in city.places]

    plt.figure(figsize=(10, 5.5))
    plt.axhspan(min(start_values), max(start_values), color="grey",
                alpha=0.15, label="Starting values (900 x nightly rate)")
    plt.scatter(sales_df["year"], sales_df["price"], s=12, alpha=0.35,
                color="#1f77b4", label="One sale")
    plt.plot(yearly.index - 0.5, yearly["median_price"], marker="o",
             color="black", label="Median sale price of the year")
    plt.yscale("log")
    plt.ylim(1e4, 3e7)
    plt.xlim(0, 15)
    plt.yticks([1e4, 1e5, 1e6, 1e7], ["10k", "100k", "1M", "10M"])
    plt.xticks(range(0, 16))
    plt.title(title)
    plt.xlabel("Year of the simulation")
    plt.ylabel("Sale price (log scale)")
    plt.legend(loc="upper left")

    last_year = yearly.loc[yearly.index.max()]
    plt.text(14.8, 1.4e4,
             f"{len(sales)} sales in 15 years\n"
             f"Year 15: {int(last_year['n_sales'])} sales, "
             f"median price {last_year['median_price']:,.0f}",
             ha="right", va="bottom", fontsize=10,
             bbox=dict(facecolor="white", edgecolor="grey"))
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()


# Original rule (v0): graph 1 and graph 2 v0
city, sales = run_simulation("v0")
print_summary(city, sales, "v0")
plot_wealth(city, "reports/graph1.png")
plot_sale_prices(city, sales,
                 "Original rule: the buyer pays all its profits, "
                 "so prices explode and sales dry up",
                 "reports/graph2_v0.png")

# Proposed rule (v1): graph 2 v1 (same seed, same axes)
city_v1, sales_v1 = run_simulation("v1")
print_summary(city_v1, sales_v1, "v1")
plot_sale_prices(city_v1, sales_v1,
                 "Proposed rule (asking price + 10% of the spread): "
                 "prices stay moderate and sales go on",
                 "reports/graph2_v1.png")

print("Saved reports/graph1.png, reports/graph2_v0.png and "
      "reports/graph2_v1.png")
