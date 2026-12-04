from flask import Flask, jsonify, request
from .db import DEFAULT_DB, connect, initialize
from .bookings import BookingError, create_booking, change_status, simulated_email

def create_app(path=DEFAULT_DB, send=simulated_email):
    app = Flask(__name__)
    initialize(path)

    @app.errorhandler(BookingError)
    def handle_error(error):
        return jsonify(error=str(error)), error.status

    def read(sql, params=()):
        db = connect(path)
        try:
            return [dict(row) for row in db.execute(sql, params)]
        finally:
            db.close()

    def body():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            raise BookingError('JSON object required')
        return data

    def identifier(data, key):
        value = data.get(key)
        if type(value) is not int or value <= 0:
            raise BookingError(f'{key} must be a positive integer')
        return value

    @app.get('/board-games')
    def games():
        return jsonify(read('SELECT * FROM board_games'))

    @app.get('/board-games/<int:game_id>')
    def game(game_id):
        rows = read('SELECT * FROM board_games WHERE id=?', (game_id,))
        if not rows:
            raise BookingError('Board game not found', 404)
        rows[0]['occupied_slots'] = read("SELECT start_time,end_time FROM bookings WHERE board_game_id=? AND status IN ('Pending','Confirmed','Active')", (game_id,))
        return jsonify(rows[0])

    @app.post('/bookings')
    def book():
        data = body()
        return jsonify(create_booking(path, identifier(data,'user_id'), identifier(data,'board_game_id'), data.get('start_time'), data.get('end_time'), send)), 201

    @app.get('/bookings/<int:booking_id>')
    def get_booking(booking_id):
        rows = read('SELECT * FROM bookings WHERE id=?', (booking_id,))
        if not rows:
            raise BookingError('Booking not found', 404)
        return jsonify(rows[0])

    @app.post('/bookings/<int:booking_id>/<event>')
    def transition(booking_id, event):
        return jsonify(change_status(path, booking_id, event, identifier(body(),'user_id')))

    return app

if __name__ == '__main__':
    create_app().run(host='127.0.0.1', port=8000)
