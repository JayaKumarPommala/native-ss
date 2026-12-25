"""Exact SS checks on declared inputs, separate from observational claims."""
from fractions import Fraction as Q
import unittest
from ss_accuracy import ss_v9 as v, ss_only as s

A = v.OPERATORS
W = 'RANGANATHA_RECURRENCE'


class SourceBoundaries(unittest.TestCase):
    def test_01_cycle(self):
        for day in (-1, 0, 1, 1577917828):
            x = A['mean_longitude']('SUN', day, 17)
            self.assertEqual(x['mean_longitude_degrees'], (17 + Q(day*4320000*360, 1577917828)) % 360)

    def test_02_sine(self):
        for w in s.WITNESSES:
            for n in range(5401):
                angle = Q(n, 60)
                j = s.jy(angle, w)
                self.assertEqual(s.arc(j, w), angle)
                self.assertEqual(s.jy(180-angle, w), j)
                self.assertEqual(s.jy(-angle, w), -j)

    def test_03_ascendant(self):
        table = list(s.LANKA)
        for t in range(21600):
            longitude = A['lagna'](0, t, table)['longitude_deg']
            self.assertEqual(A['time_from_lagna'](0, longitude, table)['elapsed_since_sunrise_prana'], t)

    def test_04_contacts(self):
        for lat in range(61):
            for g in range(61):
                z = A['time_for_grasa'](30, 90, lat, 720, g)
                r = Q((60-g)**2-lat**2, 144)
                if r < 0:
                    self.assertEqual(z['status'], 'UNKNOWN')
                else:
                    x = z['offset_ghatika']
                    self.assertLessEqual(x['lower']**2, r)
                    self.assertGreaterEqual(x['upper']**2, r)
                    self.assertLessEqual(x['upper']-x['lower'], Q(1, 10**60))

    def test_05_parallax(self):
        for k in (-3438, -1, 0, 1, 3438):
            for rule, value in [('MEAN_MOTION', Q(48*k,3438)), ('DIVIDE_70', Q(k,70)), ('MULTIPLY_49', Q(49*k,3438))]:
                self.assertEqual(A['parallax_tabular'](90, 0, k, 720, W, latitude_rule=rule)['avanati_arcmin'], value)

    def test_06_projection(self):
        for k in range(1, 31):
            z = A['projection_path']([-3*k,4*k], [0,5*k], [3*k,4*k])
            self.assertEqual(z['radius']['lower'], 5*k)

    def test_07_conjunction(self):
        for d in range(-179, 180):
            self.assertEqual(s.conjunction(0, d%360, 120, 60)['signed_days'], d)
        self.assertEqual(s.conjunction(0, 180, 120, 60)['status'], 'UNKNOWN')

    def test_08_stars(self):
        for i in range(28):
            for k in (0, 1, 79):
                self.assertEqual(s.star_dhruvaka(i,k)['polar_longitude_deg'], Q(80*i+k,6)%360)

    def test_09_visibility(self):
        for k, kind in [(20,'BELOW'), (21,'AT'), (22,'ABOVE')]:
            self.assertEqual(A['star_visibility_rule']('BHARANI', k, reading='RECEIVED_SANSKRIT')['threshold_class'], kind)

    def test_10_disc(self):
        for n in range(360):
            x = s.moon_bright(n, 12)
            self.assertEqual(x['portion_kind'], 'BRIGHT' if n <= 180 else 'DARK')
            self.assertEqual(x['portion_width_digits'], Q(n if n <= 180 else n-180,15))

    def test_11_pata(self):
        for t in (-100, 0, 100):
            x = s.pata_duration(t, 30, 30, 60, 660)
            self.assertEqual(x['half_nadi'], 3)
            self.assertEqual(x['begin_day']+x['end_day'], 2*t)

    def test_12_poles(self):
        for p in (-90,90):
            for d in range(-24,25):
                z = A['polar_day'](p,d,W)
                if d:
                    self.assertEqual(z['day_prana'], 21600 if p*d > 0 else 0)
                else:
                    self.assertEqual(z['status'], 'UNKNOWN')

    def test_13_clock(self):
        for n in range(1,61):
            self.assertEqual(A['kapalaka_calibration'](n)['elapsed_prana'], 360*n)

    def test_14_measures(self):
        m = A['measures']()['mean_civil_days']
        self.assertEqual(m['LUNAR_TITHI']*30, m['PITR_DAY_NIGHT'])
        for n in range(21600):
            x = A['panchanga_angles'](0, Q(n,60))
            self.assertEqual(x['tithi_index_zero_based'], n//720)
            self.assertEqual(x['karana_half_tithi_index_zero_based'], n//360)
            self.assertEqual(x['yoga_index_zero_based'], n//800)
            self.assertEqual(x['nakshatra_index_zero_based'], n//800)
            self.assertEqual(x['remaining_arcmin_to_next_tithi'], 720-n%720)


if __name__ == '__main__':
    unittest.main()
