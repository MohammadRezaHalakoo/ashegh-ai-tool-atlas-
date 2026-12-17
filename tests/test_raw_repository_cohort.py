"""Integrity checks for the pinned public-discovery reconciliation."""
import collections
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
def read(path):
    return json.loads((ROOT / path).read_text())

class RawRepositoryCohortTest(unittest.TestCase):
    def test_receipt_reconciles_every_remaining_identity(self):
        receipt = read('docs/reviews/RAW_REPOSITORY_COHORT_2026-12-17.json')
        rows = receipt['records']
        self.assertEqual(len({r['id'] for r in rows}), len(rows))
        self.assertEqual(receipt['discovery_total'],
                         receipt['covered_by_existing_catalogue_or_receipts'] + len(rows))
        self.assertEqual(collections.Counter(r['decision'] for r in rows),
                         receipt['status_counts'])
        curated = {x['id'].lower() for x in read('data/public_examples.json')['items']}
        for row in rows:
            self.assertEqual(row['runtime'], 'NOT_RUN')
            if row['decision'] == 'CURATED_SOURCE_LINK_ONLY':
                self.assertIn('github:' + row['canonical_repository'].lower(), curated)
                self.assertRegex(row['source_pin'], r'^[0-9a-f]{40}$')
                self.assertRegex(row['readme']['blob'], r'^[0-9a-f]{40}$')
                self.assertGreater(len(row['root_license_files']), 0)
                for license_file in row['root_license_files']:
                    self.assertRegex(license_file['blob'], r'^[0-9a-f]{40}$')
            if row['decision'] == 'EXCLUDED_PINNED_DISCOVERY_GATE':
                self.assertLess(row['snapshot_stars'], 100)
