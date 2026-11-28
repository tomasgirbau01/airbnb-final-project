"""Host: an owner of one or more listings in the simulated city.

Each host starts with one listing. Every month it earns money from its
listings (profits) and, when it has saved enough, it makes bids to buy
listings next to the ones it already owns.
"""


class Host:
    """A host (owner) of listings."""

    def __init__(self, host_id, place, city, profits=0):
        """Create a host that owns one listing.

        host_id: id of the host (the same number as its first listing).
        place: the first Place object the host owns.
        city: the City object.
        profits: money saved so far (starts at 0).
        """
        self.host_id = host_id
        self.city = city
        self.profits = profits

        # Area of origin: the area of the first listing. It never changes,
        # even if the host later buys listings in other areas.
        self.area = place.area
        # Ids of the listings the host owns (a set: no repeated ids)
        self.assets = set([place.place_id])

    def update_profits(self):
        """Add this month's earnings of every owned listing to profits."""
        for place_id in self.assets:
            place = self.city.places[place_id]
            # Monthly earnings = nightly rate x nights booked this month
            self.profits += place.rate * place.occupancy

    def make_bids(self):
        """Return the list of bids (dicts) the host makes this month."""
        # Opportunities: listings next to any listing we own that we don't
        # own yet. A set avoids counting the same neighbour twice.
        opportunities = set()
        for place_id in self.assets:
            opportunities.update(self.city.places[place_id].neighbours)
        opportunities = opportunities - self.assets

        bids = []
        # sorted() so the bids are always made in the same order
        for place_id in sorted(opportunities):
            place = self.city.places[place_id]
            # Asking price = the most recent sale price (largest step key)
            ask_price = place.price[max(place.price)]

            # We can only bid if our savings cover the asking price
            if self.profits >= ask_price:
                spread = self.profits - ask_price

                if self.city.bid_rule == "v0":
                    # Original rule (v0): the buyer offers all its profits
                    bid_price = self.profits
                else:
                    # Proposed rule (v1): the buyer offers the asking price
                    # plus 10% of what it has left after paying it
                    bid_price = ask_price + 0.1 * spread

                bids.append({'place_id': place_id,
                             'seller_id': place.host_id,
                             'buyer_id': self.host_id,
                             'spread': spread,
                             'bid_price': bid_price})
        return bids
