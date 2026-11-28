"""City: the simulated Airbnb market.

The city holds all the listings (Places) and all the hosts. Every month
(one iteration) it updates bookings and profits, collects the hosts' bids,
approves the best ones and executes the sales.
"""
import pandas as pd

from final_project.host import Host
from final_project.place import Place


class City:
    """A size x size grid of listings split into four areas."""

    def __init__(self, size, area_rates, bid_rule="v0"):
        """Create an empty city.

        size: number of cells per side (10 -> 100 listings).
        area_rates: dict area -> (lowest, highest) nightly rate.
        bid_rule: "v0" = original bidding rule, "v1" = our proposed rule
            (see Host.make_bids).
        """
        self.size = size
        self.area_rates = area_rates
        self.bid_rule = bid_rule
        # Current month; it goes up by 1 in every iteration
        self.step = 0

    def initialize(self):
        """Create one listing per cell and one host per listing."""
        n = self.size
        # place_id = host_id = cell number: at the start each listing
        # belongs to a different host
        places = [Place(place_id=x, host_id=x, city=self)
                  for x in range(n*n)]
        _ = [place.setup() for place in places]
        self.places = places
        hosts = [Host(host_id=x, place=places[x], city=self)
                 for x in range(n*n)]
        self.hosts = hosts

    def execute_transactions(self, transactions):
        """Move money and ownership for every approved sale."""
        for t in transactions:
            # Ids come back from a DataFrame, so we make sure they are int
            place_id = int(t['place_id'])
            buyer = self.hosts[int(t['buyer_id'])]
            seller = self.hosts[int(t['seller_id'])]
            place = self.places[place_id]
            bid_price = t['bid_price']

            # The buyer pays, the seller gets paid
            buyer.profits -= bid_price
            seller.profits += bid_price
            # The listing changes owner
            buyer.assets.add(place_id)
            seller.assets.remove(place_id)
            place.host_id = buyer.host_id
            # Record the sale price in the history, key = this month
            place.price[self.step] = bid_price

    def approve_bids(self, bids):
        """Return the approved bids, best spread first.

        A buyer buys at most one listing and a listing is sold at most once
        per month, so we go through the bids from the largest spread down
        and skip any bid whose buyer or listing is already taken.
        """
        # No bids this month: an empty DataFrame has no 'spread' column,
        # so we stop here
        if len(bids) == 0:
            return []

        bids_df = pd.DataFrame(bids)
        bids_df = bids_df.sort_values("spread", ascending=False, kind="stable")

        buyers = set()  # hosts that already bought this month
        sold = set()    # listings already sold this month
        approved = []
        for bid in bids_df.to_dict("records"):
            if bid['buyer_id'] in buyers or bid['place_id'] in sold:
                continue
            buyers.add(bid['buyer_id'])
            sold.add(bid['place_id'])
            approved.append(bid)
        return approved

    def clear_market(self):
        """Collect all bids, approve some and execute them."""
        bids = []
        for host in self.hosts:
            bids.extend(host.make_bids())

        transactions = self.approve_bids(bids)
        if len(transactions) > 0:
            self.execute_transactions(transactions)
        return transactions

    def iterate(self):
        """Simulate one month and return its sales."""
        self.step += 1
        for place in self.places:
            place.update_occupancy()
        for host in self.hosts:
            host.update_profits()
        return self.clear_market()
