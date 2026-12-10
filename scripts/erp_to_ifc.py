#!/usr/bin/env python
"""EXAMPLE of the mapping of ERP data to IFC (the mapping step of the article).

It shows how the rows of the two extracted tables become IFC entities:

  wbs.csv       one row per WBS item
                  -> IfcTask (Name "<code> - <description>", Identification = ERP code, Status PLANNED)
                     with an IfcTaskTime (ScheduleStart, ScheduleFinish)
  resources.csv one row per resource requirement of a WBS item
                  -> one resource per ERP code, shared by the tasks that use it; the class comes from the code prefix
                     (2.1 IfcLaborResource, 2.2 IfcConstructionMaterialResource, 2.3 IfcConstructionProductResource,
                     2.4 IfcConstructionEquipmentResource, see config/resource_classes.json)
                       BaseQuantity  IfcQuantity* chosen by the unit (hours -> IfcQuantityTime, m3 -> IfcQuantityVolume, ...)
                       BaseCosts     IfcCostValue "Unit Cost" (price of one unit)
                  -> IfcRelAssignsToResource: resource -> task
                  -> IfcCostItem with IfcCostValue "Total Cost" = quantity x unit price, linked to the resource with
                     IfcRelAssignsToControl (no CostQuantities; not written when the total is zero)

It is an illustration, not the application. It writes all the WBS tasks into ONE model and stops there: it does not select
building elements, does not create the element-specific tasks and does not handle WBS items spread over several files.
Those steps are done by the application of the article (see README).

Usage:  python erp_to_ifc.py <model.ifc> <wbs.csv> <resources.csv> <output.ifc> [--project NAME] [--config FILE]
        The input model is never modified. --project NAME gives, with the ERP code, the deterministic GlobalId of each task.
"""
import argparse, csv, json, os, sys, uuid
import ifcopenshell, ifcopenshell.guid

HERE = os.path.dirname(os.path.abspath(__file__))


def read_csv(path):
    """Rows of a CSV file with ';' or ',' as separator."""
    with open(path, encoding='utf-8-sig', newline='') as f:
        head = f.readline()
        f.seek(0)
        return list(csv.DictReader(f, delimiter=';' if head.count(';') >= head.count(',') else ','))


def number(v):
    s = str(v or '').strip().replace(' ', '')
    if ',' in s and '.' not in s:
        s = s.replace(',', '.')
    return float(s) if s else 0.0


def iso(d):
    d = (d or '').strip()
    return d if 'T' in d else (d + 'T00:00:00' if d else None)


def task_guid(project, code):
    """The same project and ERP code always give the same GlobalId (so a WBS item has one identity in every file).
    The seed is the one of the prototype, so the tasks get the same GlobalId as in models/with_wbs/."""
    return ifcopenshell.guid.compress(uuid.uuid5(uuid.NAMESPACE_URL, f'matrix-wbs|{project}|{code}').hex)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('model'); ap.add_argument('wbs'); ap.add_argument('resources'); ap.add_argument('output')
    ap.add_argument('--project', default='project')
    ap.add_argument('--config', default=os.path.join(HERE, '..', 'config', 'resource_classes.json'))
    a = ap.parse_args()

    with open(a.config, encoding='utf-8') as f:
        cfg = json.load(f)
    class_by_prefix = cfg['prefixes']                                    # "2.1" -> "IfcLaborResource", ...
    quantity_by_unit = {u: tuple(v) for u, v in cfg['units'].items()}    # "m3" -> (entity, attribute, name)

    m = ifcopenshell.open(a.model)
    new = m.create_entity
    resources = {}                                                       # ERP code -> resource entity (one per code)
    n = dict(wbs_tasks=0, resources=0, assignments=0, cost_items=0)
    total_cost = 0.0

    def money(v):
        return new('IfcMonetaryMeasure', float(v))

    def resource_for(row):
        """The resource entity of an ERP row; created the first time its code is met."""
        code = row['resource_code'].strip()
        if code in resources:
            return resources[code]
        cls = class_by_prefix.get('.'.join(code.split('.')[:2]))        # classification: first two levels of the code
        if not cls:
            print('skipped (code prefix not in the configuration):', code)
            return None
        unit, qty, price = (row['unit'] or '').strip(), number(row['quantity']), number(row['unit_price'])
        kw = dict(GlobalId=ifcopenshell.guid.new(), Name=row['resource_description'], Identification=code)
        if qty > 0 and unit in quantity_by_unit:                          # BaseQuantity: type chosen by the unit
            entity, attribute, name = quantity_by_unit[unit]
            kw['BaseQuantity'] = new(entity, Name=name, **{attribute: int(round(qty)) if entity == 'IfcQuantityCount' else qty})
        if price > 0:                                                     # BaseCosts: unit price (a list cannot be empty)
            kw['BaseCosts'] = [new(
                'IfcCostValue', Name='Unit Cost', AppliedValue=money(price),
                UnitBasis=new('IfcMeasureWithUnit', ValueComponent=new('IfcLabel', unit),
                              UnitComponent=new('IfcContextDependentUnit',
                                                Dimensions=new('IfcDimensionalExponents', 0, 0, 0, 0, 0, 0, 0),
                                                UnitType='USERDEFINED', Name=unit)))]
        resources[code] = new(cls, **kw)
        n['resources'] += 1
        return resources[code]

    rows_by_item = {}
    for r in read_csv(a.resources):
        rows_by_item.setdefault(r['wbs_code'].strip(), []).append(r)

    for item in read_csv(a.wbs):
        code = item['wbs_code'].strip()
        label = f"{code} - {item['wbs_description'].strip()}"
        # 1. WBS item -> IfcTask with IfcTaskTime
        task = new('IfcTask', GlobalId=task_guid(a.project, code), Name=label, Identification=code,
                   Description=f'Task from WBS - {code}', Status='PLANNED', IsMilestone=False,
                   TaskTime=new('IfcTaskTime', ScheduleStart=iso(item['planned_start']), ScheduleFinish=iso(item['planned_finish'])))
        n['wbs_tasks'] += 1
        for row in rows_by_item.get(code, []):
            res = resource_for(row)
            if res is None:
                continue
            # 2. resource used by the task -> IfcRelAssignsToResource
            new('IfcRelAssignsToResource', GlobalId=ifcopenshell.guid.new(), RelatedObjects=[task], RelatingResource=res)
            n['assignments'] += 1
            # 3. cost of this use = quantity x unit price -> IfcCostItem linked to the resource
            total = number(row['quantity']) * number(row['unit_price'])
            if total > 0:
                cost = new('IfcCostItem', GlobalId=ifcopenshell.guid.new(), Name=row['resource_description'],
                           Identification=row['resource_code'].strip(),
                           Description=f"Total cost for {row['resource_description']} - Task: {label}",
                           CostValues=[new('IfcCostValue', Name='Total Cost', AppliedValue=money(total))])
                new('IfcRelAssignsToControl', GlobalId=ifcopenshell.guid.new(), RelatedObjects=[res], RelatingControl=cost)
                n['cost_items'] += 1
                total_cost += total

    os.makedirs(os.path.dirname(os.path.abspath(a.output)), exist_ok=True)
    m.write(a.output)
    print(a.output, n, 'planned cost', round(total_cost, 2))


if __name__ == '__main__':
    sys.exit(main())
