import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from src.db import initialize, connect
from src.bookings import create_booking, change_status, BookingError

class BookingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'test.db'
        initialize(self.path)
        self.start = datetime.now(timezone.utc) + timedelta(days=1)
        self.end = self.start + timedelta(hours=2)

    def book(self, send=lambda _: None, start=None, end=None):
        return create_booking(self.path,1,1,(start or self.start).isoformat(),(end or self.end).isoformat(),send)

    def rows(self, table):
        db = connect(self.path)
        try:
            return db.execute(f'SELECT * FROM {table}').fetchall()
        finally:
            db.close()

    def test_main_lifecycle(self):
        booking = self.book()
        for event, expected in [('confirm','Confirmed'),('issue','Active'),('complete','Completed')]:
            self.assertEqual(change_status(self.path,booking['id'],event,2)['status'],expected)

    def test_invalid_transition(self):
        booking = self.book()
        with self.assertRaises(BookingError):
            change_status(self.path,booking['id'],'issue',2)
        self.assertEqual(self.rows('bookings')[0]['status'],'Pending')

    def test_cancel(self):
        booking = self.book()
        self.assertEqual(change_status(self.path,booking['id'],'cancel',1)['status'],'Cancelled')

    def test_active_cannot_cancel(self):
        booking = self.book()
        change_status(self.path,booking['id'],'confirm',2)
        change_status(self.path,booking['id'],'issue',2)
        with self.assertRaises(BookingError):
            change_status(self.path,booking['id'],'cancel',1)
        self.assertEqual(self.rows('bookings')[0]['status'],'Active')

    def test_overlap(self):
        self.book()
        with self.assertRaises(BookingError) as error:
            self.book()
        self.assertEqual(error.exception.status,409)
        self.assertEqual(len(self.rows('bookings')),1)
        self.assertEqual(len(self.rows('notifications')),1)

    def test_invalid_slot(self):
        with self.assertRaises(BookingError) as error:
            self.book(end=self.start)
        self.assertEqual(error.exception.status,400)
        self.assertFalse(self.rows('bookings'))

    def test_email_failure(self):
        def fail(_):
            raise RuntimeError('Offline')
        self.assertEqual(self.book(send=fail)['status'],'Pending')
        self.assertIsNone(self.rows('notifications')[0]['sent_at'])

    def test_customer_cannot_confirm(self):
        booking = self.book()
        with self.assertRaises(BookingError) as error:
            change_status(self.path,booking['id'],'confirm',1)
        self.assertEqual(error.exception.status,403)
        self.assertEqual(self.rows('bookings')[0]['status'],'Pending')

    def test_persistence(self):
        self.book()
        initialize(self.path)
        self.assertEqual(len(self.rows('bookings')),1)
        self.assertIsNotNone(self.rows('notifications')[0]['sent_at'])

    def test_adjacent_slots(self):
        self.book()
        self.book(start=self.end,end=self.end+timedelta(hours=1))
        self.assertEqual(len(self.rows('bookings')),2)

if __name__ == '__main__':
    unittest.main()
