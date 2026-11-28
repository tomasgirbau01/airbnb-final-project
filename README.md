# airbnb-final-project

Programming I (UPF, 2026/27) - Final Project.

Group members:
- David Calvera (davidcalvera01)
- Tomàs Girbau (tomasgirbau01)
- Erik Guillén ([GitHub username of Erik])
- Paula Martínez ([GitHub username of Paula])

Datasets:
- Dataset 1: [Barcelona, 14 December 2025](https://data.insideairbnb.com/spain/catalonia/barcelona/2025-12-14/data/listings.csv.gz)
- Dataset 2: [Barcelona, 17 September 2026](https://data.insideairbnb.com/spain/catalonia/barcelona/2026-09-17/data/listings.csv.gz)

Part 1:
- We would change the rule "the buyer bids all its profits" (`bid_price = self.profits`) to "the buyer bids the asking price plus 10% of the spread" (`bid_price = ask_price + 0.1 * spread`).
- Our proposed graph illustrates that, under the original rule, sale prices explode (median sale price from about 68,000 in year 2 to about 12.3 million in year 15) while sales dry up (433 sales in 15 years, only 12 in the last year).
- This adjustment aims to keep sale prices closer to the value of the listings and to keep the market trading (with the new rule: 2,006 sales in 15 years and a median price of about 600,000 in year 15).
- In conclusion, we would change this rule because a buyer that pays everything it has saved pushes prices far above what a listing earns and is left with no money after every purchase.

Part 2:
- We based our work on the datasets Inside Airbnb Barcelona listings of 14 December 2025 and of 17 September 2026.
- Our main variables of interest were the number of listings of each host (host size, from `host_id`) and the room type.
- We narrowed our scope to entire homes and private rooms (99% of the listings), grouping hosts by size: 1, 2-4, 5-9 and 10+ listings.
- The graph reveals that more than half of the entire homes belong to hosts with 10+ listings at both dates (58% and 56%): Barcelona lost 16% of its listings, but the concentration did not go down.

## How to run

1. Download the two datasets with the links above and save them in the `data/` folder **with these exact names** (keep them compressed, do not unzip):

   | Link | Save it as |
   |---|---|
   | Barcelona, 14 December 2025 | `data/bcn_listings_2025-12-14.csv.gz` |
   | Barcelona, 17 September 2026 | `data/bcn_listings_2026-09-17.csv.gz` |

   Both links download a file called `listings.csv.gz`, so rename each one as in the table. The notebook reads these two names.

2. In a terminal, **from the repository root** (the folder with `main.py`):

   ```
   conda env create -f environment.yml
   conda activate airbnb_pot
   pip install -e .
   python main.py
   ```

   `python main.py` must be run from the repository root. It creates `reports/graph1.png`, `reports/graph2_v0.png` and `reports/graph2_v1.png` (seed 42: the same results every run).

3. Open `notebooks/part2.ipynb`, choose the kernel **airbnb_pot** and click **Run All**. It reads the two files from `../data/` and creates `reports/graph3.png`.

## Design notes

- **Rule change (Part 1).** `City(size, area_rates, bid_rule="v0")` takes a `bid_rule` parameter. In `Host.make_bids` both versions are in the code, with the comments `# Original rule (v0)` and `# Proposed rule (v1)`. `main.py` runs the simulation twice with the same seed: v0 for `graph1.png` and `graph2_v0.png`, v1 for `graph2_v1.png`.
- **Randomness.** Rates are random whole numbers inside the area's range (`random.randint`, both ends included). The seed is set before `city.initialize()` because `setup()` draws the rates.
- **Prices in Part 2.** The `price` column of the December 2025 release is empty, so Part 2 does not use prices.

Repository structure:

```
data/.gitkeep                 (datasets go here; ignored by Git)
notebooks/part2.ipynb         Part 2
reports/graph1.png            Part 1, wealth per host (original rule)
reports/graph2_v0.png         Part 1, sale prices with the original rule
reports/graph2_v1.png         Part 1, sale prices with the proposed rule
reports/graph3.png            Part 2
reports/presentation.pdf      the three slides
src/final_project/            Place, Host and City classes
main.py                       runs the simulation and saves the graphs
```
