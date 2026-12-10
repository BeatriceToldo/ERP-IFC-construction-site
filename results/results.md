# Results of the worked example

All the tables are computed from `models/without_wbs/`, `models/with_wbs/` and `data/example/`; the case-study data of the article are not included. The cost comparison of every pair is in [`cost_comparison.csv`](cost_comparison.csv) (made with `scripts/check_costs.py --csv`).

## 1. Size of the models and of what was written

| File | Size before | Size after | WBS tasks | Element-specific tasks | Distinct elements | Resource assignments | Cost items | Planned cost (EUR) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ARC | 0.71 MB | 0.76 MB | 5 | 68 | 41 | 31 | 30 | 54,629.20 |
| STR | 0.13 MB | 0.15 MB | 3 | 28 | 28 | 13 | 13 | 40,353.00 |
| **Total** | | | **8** | **96** | **69** | **44** | **43** | **94,982.20** |

The 7 WBS items give 8 WBS tasks because item 3 has elements in both files. The 96 element-specific tasks refer to 69 distinct elements: 27 elements belong to more than one item. There are 44 resource assignments and 43 cost items: the door hardware has a zero price and no cost item.

## 2. Result for each WBS item

| Item | Description | Planned period | Files | Element tasks | Distinct elements | Resources (labour / materials / equipment / products) | ERP cost (EUR) | IFC cost (EUR) | Difference |
|---|---|---|---|---:|---:|---|---:|---:|---:|
| 1 | Foundation raft and ground beams | 2027-01-11 to 2027-01-29 | STR | 7 | 7 | 2 / 3 / 1 / 0 | 15,484.00 | 15,484.00 | +0.00 |
| 2 | Reinforced concrete columns and floor beams | 2027-02-01 to 2027-02-26 | STR | 18 | 18 | 2 / 3 / 2 / 0 | 24,869.00 | 24,869.00 | +0.00 |
| 3 | Roof structure and covering | 2027-03-01 to 2027-03-19 | ARC + STR | 6 | 6 | 2 / 4 / 1 / 0 | 9,760.80 | 9,760.80 | +0.00 |
| 4 | Masonry walls | 2027-03-08 to 2027-04-02 | ARC | 15 | 15 | 2 / 3 / 2 / 0 | 18,775.00 | 18,775.00 | +0.00 |
| 5 | Wall lining and plastering | 2027-04-05 to 2027-04-30 | ARC | 12 | 12 | 2 / 3 / 1 / 0 | 10,838.40 | 10,838.40 | +0.00 |
| 6 | Windows and doors | 2027-04-12 to 2027-04-23 | ARC | 11 | 11 | 2 / 1 / 0 / 3 | 8,769.00 | 8,769.00 | +0.00 |
| 7 | Wall painting | 2027-05-03 to 2027-05-14 | ARC | 27 | 27 | 2 / 2 / 1 / 0 | 6,486.00 | 6,486.00 | +0.00 |

The resource columns count the resource assignments of the item (a resource used by several items is counted once for each item).
