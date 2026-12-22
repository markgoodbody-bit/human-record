"""Keep the contemporary creation record's evidence and correction boundaries intact."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
RID = 'flamingone-competition-provenance'
class FlamingonePublicRecordTests(unittest.TestCase):
    def setUp(self):
        self.full = (ROOT / f'cases/{RID}.md').read_text()
        self.view = (ROOT / 'records/flamingone.html').read_text()
        self.machine = json.loads((ROOT / f'cases/{RID}.json').read_text())
        self.registry = {r['id']: r for r in json.loads((ROOT / 'registry/sources.json').read_text())['sources']}

    def test_sources_resolve_and_findings_align(self):
        sources = {s['id']:s for s in self.machine['sources']}
        self.assertEqual(len(sources),13)
        for s in sources.values():
            r = self.registry[s['source_registry_id']]
            self.assertIn(RID,r['used_by_records'])
            self.assertIn(s['observation_id'],{o['id'] for o in r['observations']})
        for f in self.machine['current_findings']:
            self.assertTrue(f['basis_sources'])
            self.assertLessEqual(set(f['basis_sources']),set(sources))
            self.assertIn(f['title'],self.full)
            self.assertIn(f['title'],self.view)

    def test_receipts_not_inferred_and_rules_dated(self):
        for surface in (self.full,self.view):
            self.assertIn('request, receipt, checks performed and outcome for this entry are not shown',surface)
            self.assertIn('later rules cannot certify a 2025 event',surface)
            self.assertIn('4 June 2025',surface)
            self.assertIn('No camera RAW',surface)
            self.assertIn('The photographer’s authorship claim is not refuted by that gap.',surface)
            self.assertIn('does not infer whether awards were directly reassigned',surface)
        self.assertTrue(self.machine['corrections'])
        for surface in (self.full,self.view):
            self.assertIn('not an authenticated pre-June-2024 public snapshot',surface)
            self.assertIn('November 2023',surface)
            self.assertIn('PDF page 89',surface)
        self.assertIn('NO_PUBLIC_RECEIPT != NO_CHECK',self.machine['ceilings'])

    def test_no_artist_image_reproduction(self):
        self.assertNotIn('<img',self.view.lower())
        self.assertIn('No photograph, image file, screenshot',self.machine['authority_and_consent'])

if __name__ == '__main__':
    unittest.main()
