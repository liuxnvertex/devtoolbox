import unittest
from unittest.mock import patch
from zoneinfo import ZoneInfoNotFoundError

from app import app


class TimestampTest(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def convert(self, value, mode='to_date', **options):
        return self.client.post('/api/timestamp', json={
            'value': value, 'mode': mode, **options
        }).get_json()

    def test_default_shanghai_and_all_formats(self):
        page = self.client.get('/').get_data(as_text=True)
        self.assertIn('value="Asia/Shanghai" selected', page)
        result = self.convert('1735689600123')
        self.assertEqual(result['result'], '2025-01-01 08:00:00.123 (Asia/Shanghai, UTC+08:00)')
        self.assertEqual(result['formats'], {
            'standard': '2025-01-01 08:00:00',
            'milliseconds': '2025-01-01 08:00:00.123',
            'slash': '2025/01/01 08:00:00',
            'chinese': '2025年01月01日 星期三 08:00:00',
            'compact': '20250101080000',
            'iso8601': '2025-01-01T08:00:00.123+08:00',
            'rfc2822': 'Wed, 01 Jan 2025 08:00:00 +0800',
        })

    def test_copyable_timestamps(self):
        result = self.convert('2025-01-01 08:00:00', 'to_ts')
        self.assertEqual(result['zone'], 'Asia/Shanghai')
        self.assertEqual(result['formats'], {'seconds': '1735689600', 'milliseconds': '1735689600000'})
        self.assertEqual(result['result'], '秒级 (10位): 1735689600  |  毫秒级 (13位): 1735689600000  [Asia/Shanghai]')
        epoch = self.convert('1970-01-01 00:00:00', 'to_ts', timezone='UTC')
        self.assertEqual(epoch['formats'], {'seconds': '0', 'milliseconds': '0'})
        self.assertNotIn('formats', self.convert('invalid', 'to_ts'))

    def test_seconds_and_milliseconds(self):
        self.assertEqual(self.convert(1735689600), self.convert('1735689600000'))
        self.assertEqual(self.convert('1735689600.123'), self.convert('1735689600123'))
        result = self.convert('0000000001001', timezone='UTC')
        self.assertEqual(result['formats']['milliseconds'], '1970-01-01 00:00:01.001')

    def test_timezone_at_the_instant_of_dst_transition(self):
        before = self.convert('1710053999999', timezone='America/New_York')
        after = self.convert('1710054000', timezone='America/New_York')
        self.assertEqual(before['formats']['iso8601'], '2024-03-10T01:59:59.999-05:00')
        self.assertEqual(after['formats']['iso8601'], '2024-03-10T03:00:00.000-04:00')

    def test_custom_zone_and_fixed_offsets(self):
        for zone in ('Asia/Kathmandu', 'UTC+05:45', '+0545'):
            with self.subTest(zone=zone):
                result = self.convert(1735689600, timezone=zone)
                self.assertEqual(result['formats']['iso8601'], '2025-01-01T05:45:00.000+05:45')
                reverse = self.convert(result['formats']['standard'], 'to_ts', timezone=zone)
                self.assertEqual(reverse['formats'], {'seconds': '1735689600', 'milliseconds': '1735689600000'})
        result = self.convert(1735689600, timezone='UTC-03:30')
        self.assertEqual(result['formats']['iso8601'], '2024-12-31T20:30:00.000-03:30')

    def test_invalid_input(self):
        for zone in ('Unknown/City', 'UTC+14:01', 'UTC-04:60', 'UTC+8:3'):
            with self.subTest(zone=zone):
                self.assertIn('error', self.convert(1735689600, timezone=zone))
        for value in ('', 'not-a-timestamp', 'NaN'):
            self.assertIn('error', self.convert(value))

    @patch('app.ZoneInfo', side_effect=ZoneInfoNotFoundError)
    def test_missing_tzdata_flags_fixed_offset(self, _zone_info):
        result = self.convert(1735689600)
        self.assertIn('固定偏移', result['zone'])
        self.assertEqual(result['formats']['standard'], '2025-01-01 08:00:00')
