"""Bounded source/reader checks for the film-lineage public record."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

class FilmLineagePublicRecordTests(unittest.TestCase):
    def setUp(self):
        self.record = json.loads((ROOT / 'cases/cabbage-fairy-film-lineage.json').read_text())
        self.view = (ROOT / 'records/cabbage-fairy.html').read_text()
        self.full = (ROOT / 'cases/cabbage-fairy-film-lineage.md').read_text()
        self.registry = json.loads((ROOT / 'registry/sources.json').read_text())['sources']

    def test_sources_are_distinct_observations_and_findings_resolve(self):
        sources = {r['id']: r for r in self.record['sources']}
        reg = {s['id']: s for s in self.registry}
        self.assertEqual(len(sources), 8)
        for source in sources.values():
            rs = reg[source['source_registry_id']]
            self.assertIn(self.record['record_id'], rs['used_by_records'])
            self.assertIn(source['observation_id'], {o['id'] for o in rs['observations']})
        for finding in self.record['current_findings']:
            self.assertTrue(finding['basis_sources'])
            self.assertTrue(set(finding['basis_sources']) <= sources.keys())
            self.assertIn(finding['title'], self.view)
            self.assertIn(finding['title'], self.full)

    def test_dates_and_carrier_limits_survive_in_both_readings(self):
        for surface in (self.full, self.view):
            self.assertIn('1985 duplicate negative', surface)
            self.assertIn('2008 print', surface)
            self.assertIn('supplied titles', surface)
            self.assertIn('content identity of the two DCPs has not been checked', surface)
            self.assertIn('memoir (1976, p. 73)', surface)
            self.assertIn('has not been inspected directly here', surface)
            self.assertIn('director of catalogue item 379', surface)
        self.assertFalse(self.record['corrections'])

    def test_selection_and_rights_boundary(self):
        self.assertIn('community-held specialist knowledge', self.record['selection'])
        self.assertIn('no film footage', self.record['authority_and_consent'])
        self.assertIn('exact DCP bytes', self.record['not_checked'][0])

if __name__ == '__main__':
    unittest.main()
