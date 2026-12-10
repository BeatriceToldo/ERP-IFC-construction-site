# Scripts

The commands are run from the root of the repository, one at a time (on Windows, write each command on one line).

| Script | What it does |
|---|---|
| `erp_to_ifc.py` | **Example of the mapping** described in the article: reads `wbs.csv` and `resources.csv` and writes into one IFC model the WBS tasks with their dates, the resources with `BaseQuantity` and `BaseCosts`, and the cost items. Not the application: no selection of elements, no element-specific tasks. |
| `check_costs.py` | Compares the costs read back from the IFC files with the ERP records, for every pair of item and resource (`--csv` writes the comparison). |
| `validate_schema.py` | Validates the files against the IFC schema (`ifcopenshell.validate`). |
| `count_enriched.py` | Counts tasks, element-specific tasks, distinct elements, resources and cost items. |

Requirements: Python 3.12 (the version used for the article; the example also runs on 3.14) and IfcOpenShell 0.8.x (0.8.5 in the article):

```
pip install -r requirements.txt
```

## Running the example

**1. See the mapping at work.** The script writes the 7 WBS tasks of the example, with their resources and costs, into the architectural model; the output goes to `out/` (not versioned):

```
python scripts/erp_to_ifc.py models/without_wbs/ARC.ifc data/example/wbs.csv data/example/resources.csv \
    out/ARC_tasks.ifc --project example
```

It writes 7 WBS tasks, 23 resources, 44 resource assignments and 43 cost items (the door hardware has a zero price), for a planned cost of 94,982.20 EUR. The tasks have the same GlobalId, name and dates as those in `models/with_wbs/`.

**2. Check the result:**

```
python scripts/validate_schema.py out/ARC_tasks.ifc
python scripts/check_costs.py --erp data/example/resources.csv --ifc out/ARC_tasks.ifc
python scripts/count_enriched.py out/ARC_tasks.ifc
```

No schema errors or warnings, and the planned cost in the IFC file equals the ERP data.

**3. Check the complete output** of the prototype in `models/with_wbs/` with the same three scripts (their results are in [`../results/`](../results/)):

```
python scripts/validate_schema.py models/with_wbs/ARC_enriched.ifc models/with_wbs/STR_enriched.ifc
python scripts/check_costs.py --erp data/example/resources.csv --ifc models/with_wbs/ARC_enriched.ifc models/with_wbs/STR_enriched.ifc --csv results/cost_comparison.csv
python scripts/count_enriched.py models/with_wbs/ARC_enriched.ifc models/with_wbs/STR_enriched.ifc
```

Expected result: 7 WBS items written as 8 WBS tasks (5 in ARC, 3 in STR; item 3 has elements in both files), 96 element-specific tasks linked to 69 distinct elements (the 27 walls belong to two items each), 44 resource assignments and 43 cost items, no schema errors or warnings, and a planned cost of 94,982.20 EUR equal to the ERP data. Unlike the example script, the prototype writes each task only in the files where it has elements; the `BaseQuantity` of a resource shared by several items holds the quantity of its first use, and the two process the uses in a different order, so it can differ.

## Using it with another project

1. Produce `wbs.csv` and `resources.csv` from your ERP (columns and examples in [`../docs/intermediate_dataset.md`](../docs/intermediate_dataset.md), which also says what to change for a different ERP).
2. Adapt `config/resource_classes.json` to the resource codes and units of the ERP.
3. Run `scripts/erp_to_ifc.py` on one of your models to see the tasks, resources and costs written, then the checks. Linking the tasks to the building elements is done in the application, with filters on the classes, storeys and element names of the model; `data/example/criteria.json` records those used for the example (the example models are small Revit exports with English names).
