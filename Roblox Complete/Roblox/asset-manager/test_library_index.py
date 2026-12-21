"""Check offline records without editing the registry or the library."""
import json
import unittest
from library_index import HERE, LIB, PRE, CATEGORIES, read, records


class LibraryIndexTests(unittest.TestCase):
    def test_current_catalog(self):
        expected = records(read(HERE/'registry.json'))
        doc = read(LIB/'catalog.json')
        self.assertEqual(doc['categories'], CATEGORIES)
        self.assertEqual(doc['assets'], expected, 'Recheck sources and refresh with AssetTools.ps1 catalog')
        text = (LIB/'index.html').read_text(encoding='utf8')
        embedded = text.split('const data=', 1)[1].split(';\nconst $=', 1)[0]
        self.assertEqual(json.loads(embedded), doc)

    def test_indexes_link_to_records(self):
        rows = read(LIB/'catalog.json')['assets']
        for cat in CATEGORIES:
            index = (LIB/cat/'Index.md').read_text(encoding='utf8')
            expected = [r for r in rows if cat in r['categories']]
            self.assertEqual(index.count('[Record]('), len(expected))
            for r in expected:
                self.assertIn('#'+r['id']+')', index)
        self.assertTrue(all(r['categories'] and set(r['categories'])<=set(CATEGORIES) for r in rows))

    def test_batch_sources(self):
        batch = read(HERE/'preview-batch-01.json')
        self.assertEqual([r['i'] for r in batch],list(range(1,45)))
        for row in batch:
            report = read(PRE / ('%02d.json' % row['i']))
            for key in ('name','profile','path'):
                self.assertEqual(report[key],row[key])
