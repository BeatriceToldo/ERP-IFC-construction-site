# Intermediate dataset

The transformation to IFC does not read the ERP database. It reads two files (`wbs.csv`, `resources.csv`) and, for the selection of the elements, a third (`criteria.json`), which any ERP or project-management system able to provide the same information can produce, with a query, a report or a structured export. This page says how they must look and what to change to produce them from another ERP.

## `wbs.csv`: one row per WBS item

| Column | Type | Meaning | Example |
|---|---|---|---|
| `wbs_code` | text | ERP code of the WBS item; it becomes the `Identification` of the `IfcTask` and, with the project name, gives its GlobalId | `3` |
| `wbs_description` | text | description of the item; the name of the `IfcTask` is "`wbs_code` - `wbs_description`" | `Roof structure and covering` |
| `planned_start` | date `YYYY-MM-DD` | planned start (`ScheduleStart` of `IfcTaskTime`) | `2027-03-01` |
| `planned_finish` | date `YYYY-MM-DD` | planned finish (`ScheduleFinish`) | `2027-03-19` |

| wbs_code | wbs_description | planned_start | planned_finish |
|---|---|---|---|
| 1 | Foundation raft and ground beams | 2027-01-11 | 2027-01-29 |
| 3 | Roof structure and covering | 2027-03-01 | 2027-03-19 |
| 6 | Windows and doors | 2027-04-12 | 2027-04-23 |

Not read, because it is not in the dataset: precedence links between items, actual dates, progress. Only planned dates and the resulting durations are written to the model.

## `resources.csv`: one row per resource requirement of a WBS item

| Column | Type | Meaning | Example |
|---|---|---|---|
| `wbs_code` | text | code of the WBS item that requires the resource: the link with `wbs.csv` | `3` |
| `resource_code` | text | hierarchical ERP code of the resource; its first two levels give the class (see `config/resource_classes.json`) and it becomes the `Identification` of the resource | `2.2.3.1` |
| `resource_description` | text | resource name | `Bituminous membrane 4 mm` |
| `unit` | text | unit of measurement; gives the type of the `BaseQuantity` | `m2` |
| `quantity` | number | planned quantity for this item | `95` |
| `unit_price` | number | unit price (EUR per unit) | `8.4` |
| `amount` | number | amount recorded by the ERP, rounded to two decimals (used only by `check_costs.py`) | `798.00` |

| wbs_code | resource_code | resource_description | unit | quantity | unit_price | amount |
|---|---|---|---|---|---|---|
| 3 | 2.2.3.1 | Bituminous membrane 4 mm | m2 | 95 | 8.40 | 798.00 |
| 3 | 2.4.2 | Tower crane | h | 20 | 38.00 | 760.00 |
| 6 | 2.3.1 | Two-leaf window 80 x 100 | no | 7 | 410.00 | 2870.00 |

Minimum requirements: every WBS item and every resource row has a code, a unit, a quantity and a unit price. A resource used by several items appears once per item and is written once in each IFC file, shared by the items that use it. Rows with a zero price are written with the resource and the assignment but without cost item (the cost is zero). Rows whose code prefix is not in the configuration are skipped with a message. The tool does not repair inconsistent or incomplete records: inconsistencies are corrected in the ERP and the data are extracted again.

## `criteria.json`: association of WBS items with model elements

One entry per WBS item, one group per filter:

```json
[{"wbs": "3", "groups": [
   {"model": "STR", "categories": "IfcRoof"},
   {"model": "ARC", "categories": "IfcSlab", "name": "roof"}]}]
```

| Key | Meaning |
|---|---|
| `wbs` | code of the item (`wbs_code`) |
| `model` | the key of the IFC file given with `--model KEY=path` |
| `categories` | IFC classes, comma-separated (matched also on `ObjectType` and `PredefinedType`) |
| `levels` | storey names, comma-separated (the storey that directly contains the element) |
| `name` | case-insensitive substring of the element name |
| `exclude` | substrings of the name that remove elements |

All keys but `model` are optional. The filters of a group are combined with AND; the groups of an item are combined with OR. In the prototype the criteria are chosen in the web interface; `criteria.json` records those used for the example (`models/with_wbs/`) and is not read by `scripts/erp_to_ifc.py`.

## Adapting to another ERP

| What the ERP must provide | How it enters the dataset | If your ERP differs |
|---|---|---|
| The WBS items of the project with a code and planned dates | `wbs.csv` | Query the table or export that holds the schedule; if there is no separate code, use the item number or any unique key as `wbs_code` |
| The resources required by each item, with quantity and unit price | `resources.csv` | Join resource requirements to the items with a key shared by both (`wbs_code`). If the ERP links them only through a label, as in the system of the case study, build the code from the label |
| A way to tell labour, materials, products and equipment | first two levels of `resource_code` | Edit `config/resource_classes.json`; if the ERP has a type column instead of a hierarchical code, write the class into `resource_code` (for example `2.1.<code>` for labour) when producing the file |
| The units of measurement | `unit` | Add the units of your ERP to `config/resource_classes.json` |
| Which elements belong to which item | `criteria.json` | Independent of the ERP: written once per project |

In the application, the places to change are the three that depend on the ERP: the extraction of the two tables, the reading of their columns, and the classification by code prefix. The mapping to IFC does not change.
