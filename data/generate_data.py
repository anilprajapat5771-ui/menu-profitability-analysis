"""
Builds a synthetic restaurant dataset: menu, recipes (bill of materials),
ingredient costs and 3 months of item-level sales.

All items, costs and quantities are made up for demonstration.

Usage:  python data/generate_data.py
"""
import csv
import random
from pathlib import Path

random.seed(11)
OUT = Path(__file__).parent

# ingredient -> (unit, cost per unit in ₹)
# yield_pct = usable share after trimming, cooking loss and wastage
INGREDIENTS = {
    "Paneer": ("kg", 380), "Chicken": ("kg", 260), "Mutton": ("kg", 780),
    "Basmati Rice": ("kg", 110), "Wheat Flour": ("kg", 38), "Butter": ("kg", 520),
    "Cream": ("l", 240), "Tomato": ("kg", 40), "Onion": ("kg", 35),
    "Cooking Oil": ("l", 150), "Spice Mix": ("kg", 600), "Dal": ("kg", 130),
    "Cheese": ("kg", 480), "Mixed Veg": ("kg", 70), "Milk": ("l", 62),
    "Sugar": ("kg", 45), "Coffee": ("kg", 1400), "Mint & Lime": ("kg", 160),
    "Soda": ("l", 40), "Mushroom": ("kg", 220),
}

# item -> (category, menu price ₹, {ingredient: qty per portion}, base monthly qty)
MENU = {
    "Paneer Tikka":        ("Starters", 360, {"Paneer": .18, "Spice Mix": .01, "Cooking Oil": .02, "Onion": .05}, 520),
    "Chicken Tikka":       ("Starters", 390, {"Chicken": .25, "Spice Mix": .012, "Cooking Oil": .02, "Onion": .05}, 610),
    "Mushroom Galouti":    ("Starters", 340, {"Mushroom": .2, "Spice Mix": .012, "Butter": .02}, 140),
    "Mutton Seekh Kebab":  ("Starters", 520, {"Mutton": .22, "Spice Mix": .012, "Onion": .04}, 210),
    "Veg Spring Roll":     ("Starters", 260, {"Mixed Veg": .15, "Wheat Flour": .05, "Cooking Oil": .06}, 380),
    "Cheese Nachos":       ("Starters", 300, {"Cheese": .12, "Wheat Flour": .08, "Tomato": .05}, 150),
    "Butter Chicken":      ("Mains", 460, {"Chicken": .28, "Butter": .04, "Cream": .05, "Tomato": .12, "Spice Mix": .01}, 820),
    "Paneer Butter Masala":("Mains", 410, {"Paneer": .2, "Butter": .04, "Cream": .05, "Tomato": .12, "Spice Mix": .01}, 700),
    "Dal Makhani":         ("Mains", 340, {"Dal": .12, "Butter": .03, "Cream": .04, "Tomato": .05}, 900),
    "Mutton Rogan Josh":   ("Mains", 590, {"Mutton": .28, "Onion": .1, "Cooking Oil": .04, "Spice Mix": .015}, 260),
    "Kadai Mushroom":      ("Mains", 360, {"Mushroom": .25, "Onion": .08, "Tomato": .08, "Spice Mix": .01}, 170),
    "Mixed Veg Curry":     ("Mains", 320, {"Mixed Veg": .25, "Onion": .06, "Tomato": .06, "Cooking Oil": .03}, 240),
    "Chicken Biryani":     ("Rice & Breads", 420, {"Chicken": .2, "Basmati Rice": .18, "Spice Mix": .012, "Cooking Oil": .03}, 760),
    "Veg Biryani":         ("Rice & Breads", 340, {"Mixed Veg": .18, "Basmati Rice": .18, "Spice Mix": .01, "Cooking Oil": .03}, 330),
    "Jeera Rice":          ("Rice & Breads", 220, {"Basmati Rice": .16, "Butter": .01}, 480),
    "Butter Naan":         ("Rice & Breads", 80, {"Wheat Flour": .09, "Butter": .012}, 2100),
    "Garlic Naan":         ("Rice & Breads", 95, {"Wheat Flour": .09, "Butter": .015}, 1300),
    "Cheese Naan":         ("Rice & Breads", 140, {"Wheat Flour": .09, "Cheese": .06}, 260),
    "Gulab Jamun":         ("Desserts", 160, {"Milk": .15, "Sugar": .06, "Cooking Oil": .03}, 420),
    "Rasmalai":            ("Desserts", 190, {"Milk": .25, "Sugar": .05}, 180),
    "Brownie with Ice Cream": ("Desserts", 260, {"Wheat Flour": .04, "Butter": .04, "Sugar": .05, "Cream": .06}, 230),
    "Masala Chaas":        ("Beverages", 110, {"Milk": .2, "Spice Mix": .003}, 640),
    "Fresh Lime Soda":     ("Beverages", 140, {"Mint & Lime": .05, "Soda": .3, "Sugar": .02}, 720),
    "Cold Coffee":         ("Beverages", 210, {"Coffee": .015, "Milk": .25, "Sugar": .03, "Cream": .03}, 410),
    "Virgin Mojito":       ("Beverages", 220, {"Mint & Lime": .06, "Soda": .3, "Sugar": .03}, 360),
}
MONTHS = ["2026-09", "2026-10", "2026-11"]


def write(name, header, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


YIELD = {"Chicken": .65, "Mutton": .6, "Paneer": .9, "Mushroom": .75, "Mixed Veg": .7,
         "Tomato": .8, "Onion": .8, "Mint & Lime": .6}
# Garnish, gravy base, packaging, gas etc. — costed per plate (₹1 per "unit")
INGREDIENTS["Consumables & Garnish"] = ("plate", 1)
CONSUMABLES = {"Starters": 28, "Mains": 34, "Rice & Breads": 6, "Desserts": 18, "Beverages": 14}
for k, (cat, p, rec, b) in MENU.items():
    rec["Consumables & Garnish"] = CONSUMABLES[cat] if not k.endswith("Naan") else 4

write("ingredients.csv", ["ingredient", "unit", "cost_per_unit", "yield_pct"],
      [[k, u, c, YIELD.get(k, .95)] for k, (u, c) in INGREDIENTS.items()])
write("menu.csv", ["item", "category", "menu_price"],
      [[k, cat, p] for k, (cat, p, _, _) in MENU.items()])
write("recipes.csv", ["item", "ingredient", "qty_per_portion"],
      [[k, ing, q] for k, (_, _, rec, _) in MENU.items() for ing, q in rec.items()])
write("sales.csv", ["month", "item", "qty_sold"],
      [[m, k, int(base * random.uniform(0.85, 1.15))]
       for m in MONTHS for k, (_, _, _, base) in MENU.items()])

print("Wrote ingredients.csv, menu.csv, recipes.csv, sales.csv")
