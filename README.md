# Every city has 15 food trucks, yet the best city earns 27 times more than the weakest

*Project on Snowflake's Tasty Bytes sample data, a fictional food truck company. Not affiliated with any real company.*

## The business problem

Tasty Bytes sells food from trucks in 30 cities. Its sales, menu and truck records sit in separate raw tables, and "food type" is not in them at all.

The question: **where does the company make its money: which food types, dishes and cities?**

The main measures are gross profit (selling price minus food cost) and margin (profit as a share of sales).

## Executive summary

Period: 1 January to 1 November 2022.

- Sales were **$5.08 billion**, with **$2.66 billion** gross profit (**52.3% margin**).
- **Cities differ hugely.** Each has 15 trucks, but profit per truck runs from $0.35 million to $9.4 million.
- **Comfort food (18.2%) and Asian food (17.8%)** bring in the most profit.
- **The top three dishes are all ramen**, together 10.7% of profit.
- I found and fixed a naming error that had left **12% of profit with no food type**.

## Insights

### 1. Truck count does not explain the gap between cities

Tokyo earned $141 million and San Mateo $5 million, both with 15 trucks. Tokyo, Seoul and Delhi lead. Manchester, Nice and San Mateo trail.

**Why it matters:** adding trucks is not automatically the answer. Where a truck is, and what it sells there, deserves a closer look. I have not yet tested the cause.

### 2. The biggest food types are not all equally profitable per sale

| Food type | Gross profit | Share of profit | Margin |
|---|---|---|---|
| Comfort | $484M | 18.2% | 55.9% |
| Asian | $472M | 17.8% | 58.1% |
| Grill | $333M | 12.5% | 50.1% |
| Dessert | $322M | 12.1% | 61.6% |
| Indian | $202M | 7.6% | 41.3% |
| Mediterranean | $196M | 7.4% | 45.6% |
| Mexican | $194M | 7.3% | 57.4% |
| Ethiopian | $187M | 7.0% | 55.8% |
| Vegetarian | $140M | 5.3% | 48.3% |
| Bakery | $128M | 4.8% | 38.5% |

**Why it matters:** Comfort leads on total profit, but only just. Dessert keeps the most from each dollar sold. Bakery and Indian keep the least.

### 3. A spelling mismatch hid $330 million

My brand list said "Mac Shack" and "Tasty Niblets". The data says "The Mac Shack" and "Tasty Tibs". The sales were counted, but their food type was blank.

All tests passed, because none checked for a blank food type. After the fix, **Comfort moved above Asian** into first place.

**Why it matters:** a report can look complete and still name the wrong winner. A test now stops the build if a food type is blank.

## Recommendations

Expected impact is my expectation, not a measured result.

| Action | Owner | Expected impact | Metric to track |
|---|---|---|---|
| Compare the top three and bottom three cities (orders per truck, order size, menu) before adding trucks | Operations | Shows what can be copied to weak cities | Profit per truck by city |
| Review prices and food costs for Bakery and Indian | Menu and finance | Each 1 point of margin is about $3M (Bakery) or $5M (Indian) on this period's sales | Margin by food type |
| Keep the "no blank food type" test, and add new brands to the list when they launch | Analytics | Food type reports stay complete | Rows with a blank food type (target: 0) |

## Caveats

- Profit here takes off food cost only. It does not include staff, fuel, rent or other costs.
- The data is a fictional sample, so the patterns may not reflect a real business.
- The data stops on 1 November 2022, so this is not a full year.
- The food type for each brand comes from a list I maintain by hand.

---

## Appendix: how it was built

```mermaid
flowchart LR
    A[Raw data in Snowflake] --> B[Staging: clean]
    B --> C[Intermediate: price each item]
    C --> D[Marts: final tables]
    S[Brand list, a dbt seed] --> D
    H[Customer history, a dbt snapshot] --> D
```

- **Tools:** Snowflake, dbt Core, Git and GitHub, SQLFluff, GitHub Actions, Apache Airflow.
- **Main tables:** `fct_orders` (one row per order) and `fct_order_items` (one row per item line), with `dim_customer`, `dim_menu`, `dim_truck` and `dim_date`.
- **Tests:** no blank or repeated IDs, links between tables hold, no blank food type, and order totals match their lines.
- **History:** a snapshot keeps customer changes, so each order links to the customer as they were then.
- **Incremental load:** `fct_orders` re-reads the last 3 days to catch late orders.
- **Environments:** separate `dev` and `prod` schemas.
- **Checks on changes:** SQL style check on every pull request.
- **Schedule:** an Airflow job ran `dbt deps`, `dbt snapshot` and `dbt build` on my laptop, set for 6 am India time. The job file is in [`orchestration/`](orchestration/tasty_dbt_daily.py).

**To run it:** you need Snowflake with the Tasty Bytes sample data and your own `profiles.yml`. Then run `dbt deps`, `dbt snapshot` and `dbt build`.
