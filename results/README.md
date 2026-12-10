# Results

The results of the worked example. The case-study data of the article are not included.

| What the article shows | Result on the worked example | Where |
|---|---|---|
| Costs are transferred without loss | 43 of 43 pairs (item, resource) equal; planned cost 94,982.20 EUR in the ERP data and in the IFC files; largest difference 0.00 EUR | [`cost_comparison.csv`](cost_comparison.csv), [`results.md`](results.md) section 2 |
| Valid IFC files | 0 errors or warnings (IFC4X3_ADD2) in both files | [`schema_validation.txt`](schema_validation.txt) |
| Two-level task structure | 7 WBS items written as 8 WBS tasks; 96 element-specific tasks linked to 69 distinct elements | [`results.md`](results.md) sections 1-2 |
| Elements in several WBS items | 27 walls belong to two items each: one task per item, no double counting of cost | [`results.md`](results.md) section 1, `models/with_wbs/` |
| One WBS item in two files | item 3 has the same Identification and GlobalId in ARC and STR; its resources and costs only in ARC | [`results.md`](results.md) section 1, `models/with_wbs/` |
| Zero-price resource | the door hardware is written as a resource and assigned to its task, without cost item (44 assignments, 43 cost items) | [`results.md`](results.md) section 1 |

| File | What it is |
|---|---|
| `results.md` | The results as two tables: size and counts per file, and result for each WBS item. |
| `cost_comparison.csv` | ERP and IFC cost of every pair of item and resource. |
| `cost_check.txt`, `counts.txt`, `schema_validation.txt` | Output of the three checks on `models/with_wbs/`. |
