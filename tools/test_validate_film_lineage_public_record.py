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
        self.assertEqual(len(sources), 13)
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
        self.assertEqual(self.record['record_version'], '0.1.2')
        self.assertTrue(self.record['corrections'])

    def test_shared_title_and_negative_lead_are_not_identification(self):
        for surface in (self.full, self.view):
            self.assertIn('concludes that Guy was describing the 1902', surface)
            self.assertIn('six of the same 1902 screenings', surface)
            self.assertIn('not six independently authenticated film identities', surface)
            self.assertIn('not proof of the negative’s present custody or identity', surface)
            self.assertIn('does not show where the quotation ends', surface)
        sources = {s['id']: s for s in self.record['sources']}
        self.assertIn('grimh626', sources)
        self.assertIn('No notation key', sources['grimh626']['observation'])
        for key in ('gaumont', 'grimh379', 'grimhguy'):
            source = next(s for s in self.registry if s['id'] == sources[key]['source_registry_id'])
            self.assertGreaterEqual(len(source['observations']), 2)

    def test_recollection_route_and_conflicting_accounts(self):
        for surface in (self.full, self.view):
            self.assertIn('A recorded recollection is not a production record', surface)
            self.assertIn('its audio has not been inspected', surface)
            self.assertIn('Kim Tomadjoglou', surface)
            self.assertIn('https://www.youtube.com/watch?v=_0SHuseACTY', surface)
            self.assertIn('not two independent witnesses', surface)
        sources = {s['id']: s for s in self.record['sources']}
        self.assertTrue({'bnfina', 'inameta', 'loc2020', 'loc2022'} <= sources.keys())

    def test_selection_and_rights_boundary(self):
        self.assertIn('community-held specialist knowledge', self.record['selection'])
        self.assertIn('no film footage', self.record['authority_and_consent'])
        self.assertIn('exact DCP bytes', self.record['not_checked'][0])

if __name__ == '__main__':
    unittest.main()
