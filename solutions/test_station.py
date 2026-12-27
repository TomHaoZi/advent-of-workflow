"""Regression tests against unmodified local dashboard captures and SDK results."""
import importlib,json,unittest
from pathlib import Path

def read(n,label='run'):
    return json.loads(Path(f'challenge-{n:02}/{label}.json').read_text())

def output(n,label='run'):
    return read(n,label)['output']

def module(n):
    return importlib.import_module(f'challenge-{n:02}.app')

class Rules(unittest.TestCase):
    def test_catalogue_order_duplicates_and_case(self):
        app=module(1)
        data=app.extract_wishes(None,dict(child='Bo',letterId='L-0007',text='Puppy KITE puppy BICYCLE'))
        self.assertEqual(data['wishes'],['BIK','KIT','PUP'])
        self.assertEqual(app.assign_gift(None,app.check_nice_list(None,data))['giftCode'],'COAL-0007')
        self.assertEqual(app.assign_gift(None,dict(data,niceScore=70))['giftCode'],'GIFT-BIK-0007')

    def test_bad_letter(self):
        app=module(1)
        with self.assertRaises(ValueError): app.check_nice_list(None,dict(child='missing'))
        with self.assertRaises(ValueError): app.assign_gift(None,dict(letterId='L-5',niceScore=94,wishes=[]))
        with self.assertRaises(ValueError): app.assign_gift(None,dict(letterId='L-bad'))

    def test_capacity(self):
        self.assertEqual([module(5).allocate_capacity(None,n) for n in (0,1,49,50,51)],[0,1,1,1,2])
        with self.assertRaises(ValueError): module(12).calculate_loads(None,-1)

    def test_edge_cases(self):
        self.assertTrue(module(2).manufacture(None,'YOYO')['defective'])
        self.assertEqual(module(3).score_conduct(None,[]),0)
        with self.assertRaises(ValueError): module(4).read_telemetry(None,dict(reindeer='Comet',cycle=0))
        with self.assertRaises(ValueError): module(7).reserve_stock(None,dict(quantity=0))
        self.assertEqual(module(7).assign_pilot(None,dict(bookingId='test',pilot='R',pilotAvailable=True))['pilot'],'R')

class RecordedRuns(unittest.TestCase):
    def test_artifacts(self):
        ids=set()
        for n in range(1,13):
            root=Path(f'challenge-{n:02}')
            labels={3:['operator','timeout'],8:['original','rerun'],9:['v1','v2']}.get(n,['run'])
            for label in labels:
                record=read(n,label)
                self.assertEqual(record['runtime_status'],'COMPLETED')
                self.assertNotIn(record['instance_id'],ids)
                ids.add(record['instance_id'])
                if n!=4:
                    data=record['input'] if 'input' in record else json.loads(record['serialized_input'])
                    self.assertEqual(data,read(n,'input'))
            if n>=11: labels.append('apps')
            for label in labels:
                raw=(root/(label+'.png')).read_bytes()
                self.assertEqual(raw[:8],b'\x89PNG\r\n\x1a\n')
                self.assertGreater(len(raw),30000)
        self.assertEqual(len(ids),15)

    def test_letters_and_toys(self):
        a=output(1)
        self.assertEqual((a['wishes'],a['niceScore'],a['giftCode']),(['BIK','CHM','PUP'],92,'GIFT-BIK-0042'))
        b=output(2)
        self.assertEqual((b['count'],b['built'],b['defective'],b['totalWeightGrams']),(6,5,['YOYO'],5000))

    def test_durable_waits(self):
        for key,verdict,budget in [('operator','naughty',0),('timeout','nice',100)]:
            self.assertEqual(output(3,key),dict(score=50,band='grey',verdict=verdict,decidedBy=key,giftBudget=budget))
        a=output(4)
        self.assertEqual((a['cyclesRun'],a['alertCount'],a['status']),(4,2,'flight-ready'))
        self.assertEqual([(x['cycle'],x['value']) for x in a['alerts']],[(2,91),(3,455)])

    def test_districts_and_fuel(self):
        for n in [5,12]:
            a=output(n)
            self.assertEqual(a['totalSleighLoads'],10)
            self.assertEqual([x['sleighLoads'] for x in a['districts']],[3,2,5])
            self.assertTrue(all(x['manifestId']=='MAN-'+x['district'] for x in a['districts']))
        self.assertEqual(output(5)['totalHouseholds'],405)
        self.assertEqual((a['status'],a['fuelKg'],a['fueledBy']),('launched',900,'hangar'))

    def test_recovery(self):
        a=output(6)
        self.assertEqual((a['totalAttempts'],a['wornCount'],a['worn']),(11,3,['T1','T3','T5']))
        self.assertEqual(a['replacement'],dict(status='failed',reason='supplier closed'))
        b=output(7)
        self.assertEqual((b['status'],b['failedStep'],b['compensationsRun']),('compensated','assign_pilot',3))
        self.assertEqual(b['compensations'],['release_sleigh_bay','release_wrapping_line','release_stock'])

    def test_launch(self):
        for label in ['original','rerun']:
            obj=read(8,label)
            self.assertEqual(obj['output']['stagesCompleted'],4)
            self.assertEqual(obj['output']['status'],'launched')
            kinds=[event[1] for event in obj['events']]
            self.assertEqual(kinds.count('CHILD_WORKFLOW_INSTANCE_CREATED'),4)
            self.assertLess(kinds.index('EXECUTION_SUSPENDED'),kinds.index('EXECUTION_RESUMED'))
            self.assertIn('EVENT_RAISED',kinds)
            self.assertIn('/'+obj['instance_id']+'/purge',Path('challenge-08/calls.jsonl').read_text())

    def test_versioning(self):
        for version in ['v1','v2']:
            a=output(9,version)
            self.assertEqual((a['totalLegs'],a['version']),(7,version))
        self.assertEqual(a['airspace'],'clear')

    def test_batch_and_shipment(self):
        a=output(10)
        self.assertEqual([x['weightGrams'] for x in a['crates']],[4050,2350,4200])
        self.assertEqual((a['totalItems'],a['totalWeightGrams']),(12,10600))
        b=output(11)
        self.assertEqual((b['carrier'],b['passed'],b['paintAttempts']),('polar-express',True,4))
        self.assertEqual(b['checkedBy'],'southern-workshop')
        self.assertTrue(all(t['paintedBy']==b['checkedBy'] and t['colour']=='red' for t in b['toys']))
