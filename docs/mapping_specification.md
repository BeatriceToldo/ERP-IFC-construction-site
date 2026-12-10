# Mapping specification

## 1. ERP data → IFC entities (IFC4X3_ADD2)

| ERP data | IFC entity | Notes |
|---|---|---|
| WBS item | `IfcTask` | Name "code - description", Identification = ERP code, GlobalId = UUIDv5(project, code) (same in every file), Description "Task from WBS - code", Status PLANNED |
| Planned (and actual) dates | `IfcTaskTime` | ScheduleStart, ScheduleFinish (ActualStart/ActualFinish available) |
| Labour resource | `IfcLaborResource` | `BaseQuantity` = `IfcQuantityTime` (hours); Identification = ERP code |
| Equipment and hire | `IfcConstructionEquipmentResource` | `BaseQuantity` = `IfcQuantityTime` |
| Material | `IfcConstructionMaterialResource` | `BaseQuantity` = `IfcQuantityVolume`, `Area`, `Length` or `Weight`, according to the unit recorded in the ERP |
| Product counted in units | `IfcConstructionProductResource` | `BaseQuantity` = `IfcQuantityCount` |
| Unit price | `IfcCostValue` "Unit Cost" in `BaseCosts` | cost of one unit of the `BaseQuantity` |
| Quantity × unit price | `IfcCostItem`, `CostValues` = `IfcCostValue` "Total Cost" | one per use of a resource in a task, Description "Total cost for <resource> - Task: <WBS task>"; linked to the resource with `IfcRelAssignsToControl`; `CostQuantities` left empty so the value is read as a total; not written when the total is zero |
| Resource used by a task | `IfcRelAssignsToResource` | one resource entity per ERP code and file, shared by the tasks that use it (`BaseQuantity` holds the quantity of the first use; the quantity of each use is in its cost item) |
| Element-specific task | `IfcTask` nested under the WBS task with one `IfcRelNests` | Name = WBS task name, Description "element name \| GlobalId", Identification = element GlobalId, Status PLANNED, same `IfcTaskTime` |
| Task → physical element | `IfcRelAssignsToProcess` | one per selected element; the selection is made in the application with the filters Category, Level, Name (those of the example are in `criteria.json`, see `intermediate_dataset.md`) |

The element-specific tasks carry the same schedule as the WBS task; during execution they may hold different time information. Cost is kept at WBS-task level (not distributed over elements) because the ERP records costs against resources and WBS items.

## 2. Tools

| Script | Purpose |
|---|---|
| `scripts/erp_to_ifc.py` | example of the first rows of the mapping above: writes the WBS tasks, resources and cost items from the two tables into one model; resource classes and units in `config/resource_classes.json` |
| `scripts/check_costs.py` | compares the costs read back from the IFC files with the ERP records |
| `scripts/validate_schema.py` | validates the files against the IFC4X3_ADD2 schema (`ifcopenshell.validate`) |
| `scripts/count_enriched.py` | counts tasks, element tasks, distinct elements, resources and cost items |
