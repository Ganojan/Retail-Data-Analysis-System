# Retail Data Analysis System
A Python and SQLite system that generates retail datasets, loads them into a relational database, runs SQL queries with joins and aggregations, and visualizes trends using Matplotlib and Seaborn.

---

## Software and Libraries Used

- Python
- SQLite
- Pandas
- Matplotlib
- Seaborn

---

## Files

| File | Description |
|------|-------------|
| main.py | Runs the complete program |
| generate_data.py | Generates 5 sample CSV datasets |
| database.py | Creates the database tables and loads CSV data into them |
| queries.py | SQL queries with joins, filters, and aggregations |
| visualize.py |  Generates 9 charts and graphs using Matplotlib and Seaborn |
| requirements.txt | Contains required Python libraries |

---

## Setup

```bash
pip install -r requirements.txt
python main.py
```
---

## Complete Process

1. **Generate Data** - Creates 5 CSV files: customers, products, orders, order items, and reviews
2. **Load Database** - Loads the CSV data into a SQLite database across 5 relational tables
3. **Run Queries** - Runs SQL analysis queries and prints results to the terminal
4. **Visualize** - Produces 9 charts saved as PNG files to the charts/ folder

---

## Sample Insights

- Monthly revenue trends from 2023 to 2025
- Top products and categories by revenue
- Customer lifetime value rankings
- Order status breakdown
- Product ratings by category
- Revenue by age group and province

---

## Skills Demonstrated

- **Python & Pandas** - Data generation, manipulation, and CSV input/output
- **SQLite** - Designed a relational database with multiple linked tables and foreign key constraints
- **SQL** - Wrote queries using joins, aggregations, filters, GROUP BY, and window functions
- **Matplotlib & Seaborn** - Created 9 charts including line, bar, pie, heatmap, and dual-axis plots
- **Data Engineering** - Built a pipeline that goes from generating data all the way to querying and visualizing it
