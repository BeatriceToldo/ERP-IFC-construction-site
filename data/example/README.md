# Example data

Input of the worked example. The WBS items, dates, quantities and prices are invented.

| File | What it is |
|---|---|
| `wbs.csv` | The extracted WBS: one row per item (`wbs_code`, `wbs_description`, `planned_start`, `planned_finish`). |
| `resources.csv` | The extracted resources: one row per resource requirement of an item (`wbs_code`, `resource_code`, `resource_description`, `unit`, `quantity`, `unit_price`, `amount`). |
| `criteria.json` | The selection criteria (IFC class, storey, name) with which the prototype linked the tasks to the elements in `models/with_wbs/`. The example script does not read it. |

The columns, with examples, and how to produce them from another ERP are described in [`../../docs/intermediate_dataset.md`](../../docs/intermediate_dataset.md).
