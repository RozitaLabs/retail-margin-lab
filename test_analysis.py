import unittest
from analysis import analyze, bridge, demo, CHANNELS


class TestRetail(unittest.TestCase):
    def test_weighted_margin(self):
        row = analyze([(1,'Online',100,10),(1,'Stores',900,890)])['All'][0]
        self.assertEqual(row['margin'], 10)

    def test_monthly_reconciliation(self):
        data = analyze(demo())
        self.assertEqual(len(data['All']), 12)
        for i, row in enumerate(data['All']):
            for key in ('sales','profit'):
                self.assertEqual(row[key], sum(data[c][i][key] for c in CHANNELS))

    def test_bridge(self):
        series = [dict(sales=1000, profit=300)]*11 + [dict(sales=1200, profit=240)]
        self.assertEqual(bridge(series),dict(revenue_effect=60,margin_effect=-120,change=-60))

    def test_negative_profit(self):
        self.assertEqual(analyze([(1,'Stores',100,120)])['Stores'][0]['margin'],-20)
