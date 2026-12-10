"""Compares the planned costs read back from the enriched IFC files with the ERP records (the check of Table 4 of the article).

For every pair (WBS item, ERP resource code) the total of the IfcCostItem "Total cost for <resource> - Task: <WBS task>" linked
to the resource is compared with the amount of the ERP rows (the amount is rounded to two decimals, the IFC total is quantity x unit price). Several files are pooled by WBS code.

Usage: python check_costs.py --erp data/example/resources.csv --ifc out/ARC_enriched.ifc out/STR_enriched.ifc [--tol 0.01] [--csv pairs.csv]
--csv writes one row per pair (item, resource) with quantity, unit price, ERP amount, IFC cost and difference.
Exit code 1 if a pair is missing, extra or differs by more than the tolerance (EUR).
"""
import argparse, collections, csv, sys
import ifcopenshell


def number(v):
    s = str(v or '').strip().replace(' ', '')
    if not s:
        return 0.0
    if ',' in s and '.' not in s:
        s = s.replace(',', '.')
    return float(s)


def code_of(label):
    return (label or '').split(' - ', 1)[0].strip()


def read_erp(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        head = f.readline()
        f.seek(0)
        rows = list(csv.DictReader(f, delimiter=';' if head.count(';') >= head.count(',') else ','))
    erp = collections.defaultdict(float)
    for r in rows:
        computed = number(r['quantity']) * number(r['unit_price'])
        if computed > 0:   # rows with a zero total have no IfcCostItem
            # the ERP amount is rounded to two decimals, the IFC total is quantity x unit price
            erp[(r['wbs_code'].strip(), r['resource_code'].strip())] += number(r.get('amount')) or computed
    return erp


def read_ifc(paths):
    ifc = collections.defaultdict(float)
    for p in paths:
        m = ifcopenshell.open(p)
        for rel in m.by_type('IfcRelAssignsToControl'):
            ci = rel.RelatingControl
            if not ci.is_a('IfcCostItem') or 'Task: ' not in (ci.Description or ''):
                continue
            task = ci.Description.split('Task: ', 1)[1]
            for cv in ci.CostValues or []:
                v = cv.AppliedValue
                v = getattr(v, 'wrappedValue', v)
                ifc[(code_of(task), (ci.Identification or '').strip())] += float(v)
    return ifc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--erp', required=True)
    ap.add_argument('--ifc', nargs='+', required=True)
    ap.add_argument('--tol', type=float, default=0.01)
    ap.add_argument('--csv', help='write the comparison of every pair to this CSV file')
    a = ap.parse_args()
    erp, ifc = read_erp(a.erp), read_ifc(a.ifc)
    # only the WBS items that were written in the IFC files are in scope (items without elements are not written)
    in_scope = {k[0] for k in ifc}
    erp = {k: v for k, v in erp.items() if k[0] in in_scope}
    missing = sorted(set(erp) - set(ifc))
    extra = sorted(set(ifc) - set(erp))
    diffs = {k: ifc[k] - erp[k] for k in set(erp) & set(ifc)}
    bad = {k: d for k, d in diffs.items() if abs(d) > a.tol}
    if a.csv:
        with open(a.erp, encoding='utf-8-sig', newline='') as f:
            head = f.readline()
            f.seek(0)
            info = {(r['wbs_code'].strip(), r['resource_code'].strip()): r
                    for r in csv.DictReader(f, delimiter=';' if head.count(';') >= head.count(',') else ',')}
        with open(a.csv, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter=';')
            w.writerow(['wbs_code', 'resource_code', 'resource_description', 'unit', 'quantity', 'unit_price',
                        'erp_amount_eur', 'ifc_cost_eur', 'difference_eur'])
            for k in sorted(set(erp) | set(ifc), key=lambda k: ([int(x) if x.isdigit() else x for x in k[0].split('.')], k[1])):
                r = info.get(k, {})
                w.writerow([k[0], k[1], r.get('resource_description', ''), r.get('unit', ''), r.get('quantity', ''),
                            r.get('unit_price', ''), f'{erp.get(k, 0):.2f}', f'{ifc.get(k, 0):.2f}', f'{ifc.get(k, 0) - erp.get(k, 0):+.2f}'])
    print(f'WBS items in the IFC files: {len(in_scope)} | pairs (item, resource): ERP {len(erp)}, IFC {len(ifc)}')
    print(f'missing in IFC: {len(missing)} | extra in IFC: {len(extra)} | differing by more than {a.tol} EUR: {len(bad)}')
    print(f'largest difference per pair: {max((abs(d) for d in diffs.values()), default=0):.4f} EUR')
    print(f'total ERP {sum(erp.values()):.2f} EUR | total IFC {sum(ifc.values()):.2f} EUR | difference {sum(ifc.values()) - sum(erp.values()):+.2f} EUR')
    for k in missing[:10]:
        print('  missing', k)
    for k in extra[:10]:
        print('  extra', k)
    for k, d in list(bad.items())[:10]:
        print('  differs', k, round(d, 4))
    sys.exit(1 if (missing or extra or bad) else 0)


if __name__ == '__main__':
    main()
