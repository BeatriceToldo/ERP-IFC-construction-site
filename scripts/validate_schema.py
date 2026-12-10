"""Validates IFC files against their schema (ifcopenshell.validate), as done for the enriched models of the article.

Usage: python validate_schema.py file1.ifc [file2.ifc ...]       Exit code 1 if any file has errors or warnings.
"""
import collections, sys
import ifcopenshell
import ifcopenshell.validate

failed = False
for path in sys.argv[1:]:
    f = ifcopenshell.open(path)
    log = ifcopenshell.validate.json_logger()
    ifcopenshell.validate.validate(f, log)
    print(f'{path} | {f.schema_identifier} | errors/warnings: {len(log.statements)}')
    for msg, n in collections.Counter((s.get('message') or '')[:110] for s in log.statements).most_common(6):
        print('   ', n, msg)
    failed |= bool(log.statements)
sys.exit(1 if failed else 0)
