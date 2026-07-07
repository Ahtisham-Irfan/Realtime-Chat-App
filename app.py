import os
import random
import string
from datetime import datetime

from flask import Flask, render_template, request, session, redirect, url_for
from flask_socketio import SocketIO, join_room, leave_room, send, emit

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', os.urandom(24).hex())

# Initialize SocketIO.
# NOTE: we intentionally do NOT force async_mode='eventlet' here.
# Eventlet is no longer actively maintained and is a very common source of
# pip install failures / runtime crashes on newer Python versions (3.11+).
# Leaving async_mode unset lets Flask-SocketIO pick the best available
# option automatically - since we don't install eventlet/gevent, it uses
# the built-in 'threading' mode, which has the widest compatibility and
# needs zero extra native dependencies.
socketio = SocketIO(app, cors_allowed_origins="*")

# In-memory storage for active rooms (for demo purposes).
# In a real-world app, you'd use a database like PostgreSQL or Redis.
rooms = {}


def generate_unique_room_code(length=6):
    """Generate a room code that isn't already in use."""
    while True:
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))
        if code not in rooms:
            return code


@app.route('/', methods=['GET', 'POST'])
def index():
    """Main landing page for entering a chat room."""
    if request.method == 'POST':
        username = (request.form.get('username') or '').strip()
        room_code = (request.form.get('room_code') or '').strip().upper()
        join = request.form.get('join', False)
        create = request.form.get('create', False)

        if not username:
            return render_template('index.html', error="Please enter a username.", code=room_code, name=username)

        if join and not room_code:
            return render_template('index.html', error="Please enter a room code.", code=room_code, name=username)

        if create:
            room = generate_unique_room_code()
            rooms[room] = {"members": 0}
        else:
            room = room_code
            if room not in rooms:
                return render_template('index.html', error="Room does not exist.", code=room_code, name=username)

        session['room'] = room
        session['username'] = username
        return redirect(url_for('chat'))

    return render_template('index.html')


@app.route('/chat')
def chat():
    """Chat room interface."""
    room = session.get('room')
    username = session.get('username')

    if room is None or username is None or room not in rooms:
        return redirect(url_for('index'))

    return render_template('chat.html', room=room, username=username)


@socketio.on('connect')
def handle_connect():
    """Triggered when a user connects via WebSockets."""
    room = session.get('room')
    username = session.get('username')

    if not room or not username or room not in rooms:
        return

    join_room(room)
    rooms[room]["members"] += 1

    emit('status', {
        'msg': f"👋 {username} has entered the room.",
        'timestamp': datetime.now().strftime('%H:%M')
    }, to=room)

    print(f"[INFO] {username} joined room {room}")


@socketio.on('disconnect')
def handle_disconnect():
    """Triggered when a user disconnects."""
    room = session.get('room')
    username = session.get('username')

    if room in rooms:
        rooms[room]["members"] = max(0, rooms[room]["members"] - 1)

        emit('status', {
            'msg': f"🚪 {username} has left the room.",
            'timestamp': datetime.now().strftime('%H:%M')
        }, to=room)

        print(f"[INFO] {username} left room {room}")


@socketio.on('message')
def handle_message(data):
    """Handles incoming chat messages."""
    room = session.get('room')
    username = session.get('username')

    if not room or room not in rooms:
        return

    msg = (data or {}).get('msg', '').strip()
    if not msg:
        return

    content = {
        'username': username,
        'msg': msg,
        'timestamp': datetime.now().strftime('%H:%M')
    }

    # Broadcast message to everyone in the room (including the sender)
    send(content, to=room)
    print(f"[MSG] {username} in {room}: {msg}")


if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
