# ERP-IFC-construction-site

Supplementary material for the article *Integrating ERP data into IFC models for project schedule, resource and cost management* (Toldo & Zanchetta, ITcon): a worked example with its input data and enriched output, the checks and the results.

Information fragmentation between management systems and BIM models is a major barrier to the control of the construction process. The article proposes an IFC-based framework that connects directly to the relational database of a commercial ERP (SQL Server), extracts the activities of the Work Breakdown Structure (WBS), their planned dates, resources and costs, and maps them to IFC entities. A two-level task structure then links the WBS tasks, which carry resources and costs, to element-specific tasks associated with the physical elements of the model. The framework was tested on a real residential building; the case-study model and the ERP data belong to the construction company and are not included, so this repository uses two small models and an invented WBS. The web application that selects the elements and generates the element-specific tasks is not part of this repository; its output is provided in `models/with_wbs/`.

The flowchart of the framework is:

<p align="center"><img src="docs/images/flowchart.png" width="900"></p>
The entities written for each WBS task (schedule, resources, quantities, unit costs and cost items):

<p align="center"><img src="docs/images/ifc_structure.png" width="800"></p>
Example of the output. What the enriched model contains for WBS item 3 of the example (STEP excerpt of `models/with_wbs/ARC_enriched.ifc`): the task with its dates, a resource assigned to it, the cost item of that use, and the element-specific tasks nested under the task.

<p align="center"><img src="docs/images/example_step_excerpt.svg" width="900"></p>
Two design choices are worth knowing before reading the files:

- **Cost structure.** Each resource carries its quantity (`BaseQuantity`) and unit cost (`BaseCosts`); an `IfcCostItem` per use of the resource in a task, linked with `IfcRelAssignsToControl`, stores the total planned cost (unit cost x quantity), with no `CostQuantities`.
- **Two-level task structure.** WBS-level `IfcTask`s keep the project schedule with its resources and costs; element-specific `IfcTask`s, nested under them with `IfcRelNests`, are linked to the physical elements with `IfcRelAssignsToProcess`. A WBS item is written only in the files where it has elements; an item with elements in several files keeps the same Identification and GlobalId in each file, and its resources and costs are written once, on one instance only (the primary instance).

The two SQL queries used for the ERP of the case study are reported, in simplified form, in Section 3.4 of the article.

## Folders

| Folder | What it is |
|---|---|
| [`models/`](models/) | The two models of the example before (`without_wbs/`) and after (`with_wbs/`) the insertion of tasks, resources and costs. |
| [`data/example/`](data/example/) | Input of the example: the two extracted tables (`wbs.csv`, `resources.csv`) and the selection criteria. All invented. |
| [`scripts/`](scripts/) | An example of the mapping and the three checks, with the steps to run them. |
| [`results/`](results/) | The results of the example as tables, and the cost comparison of every pair. |
| [`docs/`](docs/) | `mapping_specification.md` (ERP data to IFC entities) and `intermediate_dataset.md` (the data to extract from an ERP and how to adapt them). |
| [`config/`](config/) | `resource_classes.json`: resource classification (code prefix to IFC class, unit to quantity type). |
