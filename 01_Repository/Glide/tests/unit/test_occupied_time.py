# SPDX-License-Identifier: MPL-2.0
import unittest
from datetime import date, datetime, timedelta, timezone
import occupied_time as busy
import timezones

# Mitgelieferte IANA-Daten statt Systemdatenbank: Windows bringt keine mit,
# Glide selbst löst Zonen ebenfalls über timezones.Resolver auf.
IANA = timezones.Resolver()

class OccupancyTests(unittest.TestCase):
    def setUp(self):
        self.zone = IANA("Europe/Berlin")
        self.day = date(2026, 10, 10)
    def at(self, hour, minute=0):
        return datetime(2026, 10, 10, hour, minute, tzinfo=self.zone)
    def test_union_clipping_and_unchanged_input(self):
        blocks = [busy.Block(self.at(9),self.at(10)), busy.Block(self.at(9,30),self.at(11)),
                  busy.Block(self.at(11),self.at(12)), busy.Block(self.at(13),self.at(14))]
        before = blocks[:]
        union = busy.merged_intervals(blocks,self.at(9,45),self.at(13,30))
        self.assertEqual(tuple((b-a).total_seconds()/60 for a,b in union),(135,30))
        self.assertEqual(blocks,before)
    def test_budget_subtracts_union_once(self):
        blocks=[busy.Block(self.at(9),self.at(11)),busy.Block(self.at(10),self.at(12))]
        result=busy.day_occupancy(blocks,self.day,self.zone,480)
        self.assertEqual((result['minutes'],result['capacity']),(180,300))
    def test_all_day_blocks_entire_budget(self):
        start,end=busy.day_bounds(self.day,self.zone)
        result=busy.day_occupancy([busy.Block(start,end,all_day=True)],self.day,self.zone,480)
        self.assertEqual((result['minutes'],result['capacity'],result['all_day']),(1440,0,True))
    def test_midnight_is_exclusive(self):
        start,end=busy.day_bounds(self.day,self.zone)
        block=busy.Block(start,end)
        self.assertFalse(busy.overlaps([block],end,end+timedelta(hours=1)))
        self.assertEqual(busy.day_occupancy([block],self.day+timedelta(days=1),self.zone,480)['minutes'],0)
    def test_dst_days(self):
        for day,minutes in ((date(2026,3,29),1380),(date(2026,10,25),1500)):
            start,end=busy.day_bounds(day,self.zone)
            result=busy.day_occupancy([busy.Block(start,end)],day,self.zone,480)
            self.assertEqual((result['minutes'],result['day_minutes'],result['capacity']),(minutes,minutes,0))
    def test_fold_counts_both_physical_hours(self):
        start=datetime(2026,10,25,2,30,tzinfo=self.zone,fold=0)
        end=start.replace(fold=1)
        self.assertEqual((busy.utc(end)-busy.utc(start)).total_seconds(),3600)
        result=busy.day_occupancy([busy.Block(start,end)],start.date(),self.zone,480)
        self.assertEqual(result['minutes'],60)
    def test_free_intervals(self):
        result=busy.free_intervals([busy.Block(self.at(9),self.at(10)),busy.Block(self.at(11),self.at(12))],self.at(8),self.at(13))
        self.assertEqual(tuple((b-a).total_seconds()/60 for a,b in result),(60,60,60))
    def test_buffer_union_overlaps_and_adjacent(self):
        overlapping = (
            busy.Block(self.at(10), self.at(11)),
            busy.Block(self.at(10,30), self.at(11,30)),
        )
        result = busy.day_occupancy(overlapping, self.day, self.zone, 480, 15)
        self.assertEqual(result["base_minutes"], 90)
        self.assertEqual(result["buffer_minutes"], 15)
        self.assertEqual(result["minutes"], 105)

        adjacent = (
            busy.Block(self.at(10), self.at(11)),
            busy.Block(self.at(11), self.at(12)),
        )
        result = busy.day_occupancy(adjacent, self.day, self.zone, 480, 15)
        self.assertEqual(result["minutes"], 135)
        self.assertEqual(result["buffer_minutes"], 15)

    def test_buffer_all_day_midnight_and_day_end(self):
        start, end = busy.day_bounds(self.day, self.zone)
        all_day = busy.day_occupancy(
            [busy.Block(start, end, all_day=True)], self.day, self.zone, 480, 15)
        self.assertEqual(all_day["minutes"], all_day["day_minutes"])
        self.assertEqual(all_day["buffer_minutes"], 0)

        overnight = busy.Block(
            datetime(2026,10,9,23,30,tzinfo=self.zone),
            datetime(2026,10,10,1,30,tzinfo=self.zone),
        )
        result = busy.day_occupancy([overnight], self.day, self.zone, 480, 15)
        self.assertEqual(result["base_minutes"], 90)
        self.assertEqual(result["buffer_minutes"], 15)
        self.assertEqual(result["minutes"], 105)
    def test_validation_and_seconds(self):
        with self.assertRaises(ValueError): busy.Block(datetime(2026,1,1),datetime(2026,1,2))
        with self.assertRaises(ValueError): busy.Block(self.at(9),self.at(9))
        with self.assertRaises(ValueError): busy.day_occupancy([],self.day,self.zone,True)
        block=busy.Block(self.at(9),self.at(9)+timedelta(seconds=1))
        self.assertEqual(busy.day_occupancy([block],self.day,self.zone,480)['minutes'],1)

if __name__ == '__main__': unittest.main()
