import unittest
from unittest.mock import patch

from schedule_parser import fetch_and_convert_schedule


class SessionTest(unittest.TestCase):
    @patch('schedule_parser.requests.get')
    def test_exact_dates(self, get):
        exam = {'sbj': 'Алгебра', 'type': 'Экзамен', 'location': '101'}
        get.return_value.json.return_value = {'status': 'ok', 'grid': {
            '2026-12-27': {'2': [exam]},
            '2027-01-12': {'1': [dict(exam, time='13:00-14:00')]},
        }}
        _, ics = fetch_and_convert_schedule('session-242-621')
        self.assertEqual(get.call_args.kwargs['params'], {'group': '242-621', 'session': '1'})
        self.assertEqual(ics.count('BEGIN:VEVENT'), 2)
        self.assertIn('X-WR-CALNAME:Сессия', ics)
        self.assertIn('DTSTART;TZID=Europe/Moscow:20261227T104000', ics)
        self.assertIn('DTEND;TZID=Europe/Moscow:20270112T140000', ics)
        self.assertNotIn('RRULE', ics)
        self.assertEqual(len({x for x in ics.splitlines() if x.startswith('UID:')}), 2)

    @patch('schedule_parser.requests.get')
    def test_day_from_record(self, get):
        exam = dict(sbj='История', df='2027-01-04', dt='2027-01-04')
        get.return_value.json.return_value = {'status': 'ok', 'grid': {'1': {'3': [exam]}}}
        _, ics = fetch_and_convert_schedule('session-242-621')
        self.assertIn('20270104T122000', ics)
        exam['dt'] = '2027-01-11'
        with self.assertRaises(ValueError):
            fetch_and_convert_schedule('session-242-621')

    @patch('schedule_parser.requests.get')
    def test_empty_session_and_regular_calendar(self, get):
        get.return_value.json.return_value = {'status': 'ok', 'grid': {}}
        with self.assertRaises(ValueError):
            fetch_and_convert_schedule('session-242-621')
        _, ics = fetch_and_convert_schedule('242-621')
        self.assertEqual(get.call_args.kwargs['params']['session'], '0')
        self.assertNotIn('Сессия', ics)
