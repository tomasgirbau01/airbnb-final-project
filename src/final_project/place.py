"""Place: one Airbnb listing of the simulated city.

The city is a grid of size x size cells. Each cell is one listing (a Place).
A Place knows its owner (host_id), its neighbours on the grid, its area
(quadrant), its nightly rate, its sale-price history and how many nights it
was booked in the current month (occupancy).
"""
import random


class Place:
    """One listing (one cell of the grid)."""

    def __init__(self, place_id, host_id, city):
        """Create a listing.

        place_id: number of the cell (0 to size*size - 1).
        host_id: id of the host who owns the listing now.
        city: the City object, so the place can read the city's data.
        """
        self.place_id = place_id
        self.host_id = host_id
        self.city = city

    def setup(self):
        """Add neighbours, area, nightly rate and price history."""
        n = self.city.size
        # Position on the grid: x = column (left to right),
        # y = row (bottom to top, so row 0 is the bottom row)
        x = self.place_id % n
        y = self.place_id // n

        # The 8 cells around (x, y); on the border some of them don't exist,
        # so we keep only the ones inside the grid and turn them into ids
        neighbours = [(x-1, y-1), (x, y-1), (x+1, y-1),
                      (x-1, y  ),           (x+1, y  ),
                      (x-1, y+1), (x, y+1), (x+1, y+1)]
        neighbours = [i + j*n for i, j in neighbours
                      if 0 <= i < n and 0 <= j < n]
        self.neighbours = neighbours

        # Quadrant: True counts as 1 and False as 0, so
        # 0 = bottom-left, 1 = bottom-right, 2 = top-left, 3 = top-right
        self.area = (x >= n/2) + 2 * (y >= n/2)

        # Nightly rate: a random whole number inside the area's range
        # (randint includes both ends, e.g. 100 and 200 for area 0)
        low, high = self.city.area_rates[self.area]
        self.rate = random.randint(low, high)

        # Sale-price history: key = step (month), value = sale price.
        # At step 0 a listing is worth 900 nights at its rate.
        self.price = {0: 900 * self.rate}

    def update_occupancy(self):
        """Draw the nights booked this month (self.occupancy).

        Listings more expensive than the average of their area get
        fewer bookings: 5 to 15 nights instead of 10 to 20.
        """
        # Mean rate of all the listings in the same area
        area_rates = [place.rate for place in self.city.places
                      if place.area == self.area]
        mean_rate = sum(area_rates) / len(area_rates)

        # "Above the mean" means strictly greater; equal counts as cheap
        if self.rate > mean_rate:
            self.occupancy = random.randint(5, 15)
        else:
            self.occupancy = random.randint(10, 20)
