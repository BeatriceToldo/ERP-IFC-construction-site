"""Counts what the enrichment wrote into the IFC files (the size table of the article). Read-only.

Usage: python count_enriched.py file1.ifc [file2.ifc ...]
"""
import collections, os, sys
import ifcopenshell

tot = collections.Counter()
elements, resources = set(), collections.defaultdict(set)
for path in sys.argv[1:]:
    f = ifcopenshell.open(path)
    nested = set()
    for rel in f.by_type('IfcRelNests'):
        for o in rel.RelatedObjects:
            if o.is_a('IfcTask'):
                nested.add(o.id())
    roots = [t for t in f.by_type('IfcTask') if t.id() not in nested]
    subs = len(nested)
    linked = {o.GlobalId for rel in f.by_type('IfcRelAssignsToProcess') for o in rel.RelatedObjects if not o.is_a('IfcTask')}
    assignments = collections.Counter()
    for rel in f.by_type('IfcRelAssignsToResource'):
        r = rel.RelatingResource
        assignments[r.is_a()] += len(rel.RelatedObjects)
        resources[r.is_a()].add(r.Identification)
    items = f.by_type('IfcCostItem')
    cost = 0.0
    for ci in items:
        for cv in ci.CostValues or []:
            v = cv.AppliedValue
            cost += float(getattr(v, 'wrappedValue', v))
    print(f'{os.path.basename(path)} {os.path.getsize(path) / 1e6:.2f} MB | WBS tasks {len(roots)} | element tasks {subs} | '
          f'distinct elements {len(linked)} | resource assignments {sum(assignments.values())} {dict(assignments)} | '
          f'IfcCostItem {len(items)} | total cost {cost:.2f}')
    tot.update(wbs=len(roots), sub=subs, items=len(items), assign=sum(assignments.values()))
    elements |= linked
print(f"TOTAL | WBS tasks {tot['wbs']} | element tasks {tot['sub']} | distinct elements {len(elements)} | "
      f"assignments {tot['assign']} | IfcCostItem {tot['items']} | distinct resources " +
      ', '.join(f'{k} {len(v)}' for k, v in sorted(resources.items())))
