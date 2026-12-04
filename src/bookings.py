from datetime import datetime, timezone
from .db import connect

class BookingError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status

TRANSITIONS = {
    ('Pending', 'confirm'): ('Confirmed', 'Administrator'),
    ('Pending', 'cancel'): ('Cancelled', 'Owner'),
    ('Confirmed', 'cancel'): ('Cancelled', 'Owner'),
    ('Confirmed', 'issue'): ('Active', 'Administrator'),
    ('Active', 'complete'): ('Completed', 'Administrator'),
}

def next_status(status, event, role, is_owner):
    rule = TRANSITIONS.get((status, event))
    if rule is None:
        raise BookingError('Invalid state transition', 409)
    target, guard = rule
    if not (role == 'Administrator' if guard == 'Administrator' else role == 'Customer' and is_owner):
        raise BookingError('Transition not permitted', 403)
    return target

def utc_now():
    return datetime.now(timezone.utc)

def parse_time(value):
    try:
        dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
        if dt.tzinfo is None:
            raise ValueError()
        return dt.astimezone(timezone.utc)
    except (ValueError, TypeError, AttributeError):
        raise BookingError('Invalid time slot: use ISO 8601 with timezone')

def stamp(dt):
    return dt.isoformat(timespec='microseconds')

def simulated_email(message):
    print('SIMULATED EMAIL:', message)

def create_booking(path, user_id, board_game_id, start_time, end_time, send=simulated_email):
    start, end = parse_time(start_time), parse_time(end_time)
    if start <= utc_now() or end <= start:
        raise BookingError('Invalid time slot')
    db = connect(path)
    try:
        with db:
            db.execute('BEGIN IMMEDIATE')
            user = db.execute('SELECT * FROM users WHERE id=?', (user_id,)).fetchone()
            if not user or user['role'] != 'Customer':
                raise BookingError('Customer required', 403)
            if not db.execute('SELECT id FROM board_games WHERE id=?', (board_game_id,)).fetchone():
                raise BookingError('Board game not found', 404)
            overlap = db.execute("SELECT id FROM bookings WHERE board_game_id=? AND status IN ('Pending','Confirmed','Active') AND start_time < ? AND end_time > ?", (board_game_id, stamp(end), stamp(start))).fetchone()
            if overlap:
                raise BookingError('Board game is unavailable for this time slot', 409)
            booking_id = db.execute("INSERT INTO bookings(user_id,board_game_id,start_time,end_time,status) VALUES (?,?,?,?,'Pending')", (user_id,board_game_id,stamp(start),stamp(end))).lastrowid
            message = f'Booking {booking_id} is Pending for {user["email"]}'
            notification_id = db.execute('INSERT INTO notifications(booking_id,message) VALUES (?,?)', (booking_id,message)).lastrowid
        try:
            send(message)
        except Exception:
            pass  # retain the undelivered notification
        else:
            with db:
                db.execute('UPDATE notifications SET sent_at=? WHERE id=?', (stamp(utc_now()),notification_id))
        return dict(db.execute('SELECT * FROM bookings WHERE id=?', (booking_id,)).fetchone())
    finally:
        db.close()

def change_status(path, booking_id, event, user_id):
    db = connect(path)
    try:
        with db:
            db.execute('BEGIN IMMEDIATE')
            booking = db.execute('SELECT * FROM bookings WHERE id=?', (booking_id,)).fetchone()
            user = db.execute('SELECT * FROM users WHERE id=?', (user_id,)).fetchone()
            if not booking:
                raise BookingError('Booking not found', 404)
            if not user:
                raise BookingError('User not found', 403)
            status = next_status(booking['status'], event, user['role'], booking['user_id'] == user_id)
            db.execute('UPDATE bookings SET status=? WHERE id=?', (status,booking_id))
        return dict(db.execute('SELECT * FROM bookings WHERE id=?', (booking_id,)).fetchone())
    finally:
        db.close()
