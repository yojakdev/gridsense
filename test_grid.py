import unittest
from run import *

class Replay(unittest.TestCase):
    def test_asof(self):
        raw=pd.read_csv('azps.csv',parse_dates=['day'])
        x,a,p,q=prepare(raw)
        raw['published']=0
        raw.loc[raw.day>='2025-06-30','mw']=1
        changed=prepare(raw)[0]
        pd.testing.assert_frame_equal(x.loc[:'2025-07-01'],changed.loc[:'2025-07-01'])
        self.assertEqual(q.actual.sum(),1089)
        self.assertEqual(x.loc[('2025-01-01',24),'he2'],a.loc['2024-12-30',24])
    def test_ties(self):
        self.assertEqual(daily({'actual':pd.DataFrame([[9,9]],columns=[1,2])}).actual_he.iloc[0],1)
    def test_results(self):
        r=pd.read_csv('test.csv',index_col=0)
        self.assertEqual(len(r),365)
        self.assertAlmostEqual(scores(r).loc['boost','MAE_MW'],448.389846,5)
        z=pd.read_csv('profiles.csv')
        for k in ['actual','weekly','boost','published']:
            c=z.pivot(index='day',columns='he',values=k)
            np.testing.assert_allclose(c.max(axis=1),r[k])
            np.testing.assert_array_equal(c.idxmax(axis=1),r[k+'_he'])
