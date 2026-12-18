# Menu Profitability & Menu Engineering (Python)

Costs every dish on a restaurant menu from its recipe and calculates gross profit per plate. It then classifies items with the **menu-engineering matrix** (Stars, Plowhorses, Puzzles, Dogs) to show which dishes to promote, reprice, rework or remove.

This is a public demo of an analysis I've run for a multi-outlet restaurant group, rebuilt on **synthetic data** (all items, costs and volumes are made up).

![Menu engineering matrix](output/menu_engineering_matrix.png)

---

## 🎯 Business Problem

The menu has 25 items. Prices were set years ago, ingredient costs keep rising, and nobody knows which dishes actually make money. Management wants to know:
- What is the true food cost of each dish, including trimming and wastage?
- Which popular dishes are quietly eroding margin?
- Where can price or recipe changes lift gross profit without hurting sales?

## 📂 Data

| File | Contents |
|---|---|
| `ingredients.csv` | 21 ingredients: unit, cost per unit (₹), **yield %** (usable share after trimming and wastage) |
| `menu.csv` | 25 items: category, menu price |
| `recipes.csv` | Bill of materials: quantity of each ingredient per portion |
| `sales.csv` | Units sold per item per month (Sep–Nov 2026) |

## 🛠️ Method

1. **Plate cost** = Σ (qty per portion × cost per unit ÷ yield %). Using yield matters: 250 g of cooked chicken needs ~385 g raw.
2. **Gross profit** per plate, GP %, and total GP from 3 months of sales.
3. **Menu engineering (Kasavana & Smith)**, run *within each category*, so naans are compared with naans and not with mutton curries:
   - *Popularity:* an item is popular if its share of category sales is ≥ 70% of a fair share (1 ÷ number of items)
   - *Profitability:* an item is profitable if its GP per plate (₹) is ≥ the category's weighted-average GP
4. **What-if price test.** Raise Plowhorse prices by 5% (configurable), assume a 3% volume drop, and measure the GP change.

## 📈 Results (synthetic data, 3 months)

| Revenue | Gross Profit | GP % | Food Cost % |
|---|---|---|---|
| ₹99.6 L | ₹67.8 L | 68.1% | 31.9% |

| Class | Items | What to do |
|---|---|---|
| ⭐ **Star** (popular, profitable) | Chicken Biryani, Dal Makhani, Butter Chicken, Chicken Tikka, Paneer Tikka, Cold Coffee, Brownie | Keep recipe and price; feature prominently |
| 🐴 **Plowhorse** (popular, low GP) | Butter Naan, Garlic Naan, Paneer Butter Masala, Veg Spring Roll, Fresh Lime Soda, Masala Chaas, Gulab Jamun | Small price increase or portion/recipe re-engineering |
| 🧩 **Puzzle** (profitable, slow) | Veg Biryani, Jeera Rice, Virgin Mojito, Mixed Veg Curry, Rasmalai, Mushroom Galouti | Reposition on menu, rename, staff upselling |
| 🐶 **Dog** (low on both) | Mutton Rogan Josh, Mutton Seekh Kebab, Kadai Mushroom, Cheese Naan, Cheese Nachos | Remove, replace or fully re-cost |

### 💡 Takeaways
- **Mutton dishes are the biggest margin leak.** Rogan Josh runs at **29% GP** and Seekh Kebab at **38%**, against a 68% menu average. A 60% meat yield makes them expensive per plate. They need repricing, smaller portions, or replacing.
- **Mains have the thinnest margin (60.9%).** Butter Chicken and Paneer Butter Masala sell well but run below 60% GP because of high butter and cream content. A recipe review could make a big difference here.
- **A 5% price rise on the 7 Plowhorses alone adds ~0.9% to total GP**, even assuming a 3% volume loss, without touching any Star.
- **Veg Biryani is a hidden gem.** It earns 2× the category's average GP per plate but sells little, which makes it the best candidate for menu placement and upselling.

## 📤 Outputs (`output/`)
- `menu_analysis.csv` / `.xlsx` (created when you run the script): item-level costing, GP, class and recommended action, plus a category summary
- `menu_engineering_matrix.png`: the chart above

## ▶️ How to Run
```bash
pip install -r requirements.txt
python data/generate_data.py                  # optional, CSVs are included
python menu_profitability.py                  # default: test +5% on Plowhorses
python menu_profitability.py --price-uplift 0.08
```

## 🧰 Tools
Python · pandas · matplotlib · openpyxl

---
**Author:** Anil Kumar · [LinkedIn](https://www.linkedin.com/in/anil-prajapat-data)
