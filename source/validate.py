"""Validate a WFF watchface.xml against the official XSD 1.1 schema.

Usage: python3 validate.py <watchface.xml> <path/to/google-watchface-repo>
The schema lives in https://github.com/google/watchface (third_party/wff/specification/documents/<version>).
"""
import sys
import xmlschema

xml_path, repo = sys.argv[1], sys.argv[2]
version = sys.argv[3] if len(sys.argv) > 3 else '2'
xsd = f'{repo}/third_party/wff/specification/documents/{version}/watchface.xsd'
schema = xmlschema.XMLSchema11(xsd)
errors = list(schema.iter_errors(xml_path))
for e in errors[:20]:
    print('ERROR', e.path, '|', e.reason)
print('errors:', len(errors))
sys.exit(1 if errors else 0)
