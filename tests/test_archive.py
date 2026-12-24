import copy
import io
import json
import tempfile
import unittest
from pathlib import Path
from contextlib import redirect_stdout
from scripts import editions as archive

def saved():
    status=json.loads((archive.DATA/'status.json').read_bytes())
    last=status['editions'][-1]
    return json.loads((archive.DATA/last['file']).read_bytes())

class ArchiveTests(unittest.TestCase):
    def test_fingerprints(self):
        status=json.loads((archive.DATA/'status.json').read_bytes())
        self.assertEqual(status['sha256'],status['editions'][-1]['sha256'])
        for entry in status['editions']:
            data=(archive.DATA/entry['file']).read_bytes()
            self.assertEqual(archive.hashof(data),entry['sha256'])
            self.assertEqual(json.loads(data)['asof'],entry['asof'])

    def test_revision_and_shortcuts(self):
        payload=saved()
        keys=payload['shortcuts']
        with tempfile.TemporaryDirectory() as td, redirect_stdout(io.StringIO()):
            folder=Path(td)
            archive.publish(payload,{},keys,folder)
            archive.publish(payload,{},keys,folder)
            new=next(r for r in payload['regions'] if r not in keys)
            archive.publish(payload,{},keys+[new],folder)
            index=folder/'status.json'
            entries=json.loads(index.read_bytes())['editions']
            self.assertEqual(len(entries),2)
            self.assertEqual(json.loads((folder/entries[0]['file']).read_bytes()),payload)
            before=index.read_bytes()
            with self.assertRaises(ValueError):
                archive.publish(dict(payload,asof='1990-01-01'),{},keys,folder)
            with self.assertRaises(ValueError):
                archive.publish(dict(payload,regions=payload['regions'][:-1]),{},keys,folder)
            with self.assertRaises(ValueError):
                archive.publish(payload,{},['bad region'],folder)
            self.assertEqual(index.read_bytes(),before)

from scripts.refresh import validate, parse_plan, quarter, IDS

class SourceTests(unittest.TestCase):
    def test_period_alignment(self):
        t=saved()
        tables={k:t[k] for k in IDS}
        self.assertEqual(validate(tables,archive.CFG)['asof'],t['asof'])
        day=t['dates'][-1]
        tables['types']['Canada'][day][1]+=1
        with self.assertRaises(ValueError):validate(tables,archive.CFG)
        with self.assertRaises(ValueError):quarter('2025-11-01')
    def test_plan_requires_all_targets(self):
        html=b'<h2>Our levels targets for 2027</h2>220,000 new temporary workers in 2027<br>150,000 new student arrivals in 2027'
        with self.assertRaises(ValueError):parse_plan(html)
        self.assertEqual(parse_plan(html+b'<br>380,000 new permanent residents in 2027')['students'],150000)
