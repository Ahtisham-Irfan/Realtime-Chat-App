# QuickChat — Real-time Chat Rooms

A simple real-time chat app built with Flask and Flask-SocketIO. Create a
room, share the code, and chat live with anyone who joins it.
 
## What was fixed

The original project pinned **eventlet** as the WebSocket server backend.
Eventlet is no longer actively maintained, and it's one of the most common
causes of install/run failures for Flask-SocketIO projects on newer Python
versions (build errors, `ssl` module errors, or the app just hanging). The
official Flask-SocketIO docs now recommend avoiding it for new projects.

This version removes eventlet entirely. Flask-SocketIO automatically falls
back to Python's built-in **threading** mode, which needs no extra native
dependencies and "just works" on any machine with Python installed. It's
plenty fast for a chat app with normal usage.

Also fixed:
- `chat.js` (a static file) referenced `{{ username }}` — Jinja templating
  is never processed inside `/static` files, so that line silently did
  nothing. The username is now passed in properly via a `data-username`
  attribute on the page.
- Messages from other users are now HTML-escaped before being inserted into
  the page (basic safety fix).
- A typo'd CSS value (`space-of-between`) that broke the chat header layout.
- Room codes are now checked for uniqueness when created.

## Setup (VS Code / Terminal)

1. Open this folder in VS Code.
2. Create and activate a virtual environment:

   **Windows (PowerShell):**
   ```
   python -m venv venv
   venv\Scripts\activate
   ```

   **Mac/Linux:**
   ```
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Make sure VS Code's Python interpreter points at this `venv`
   (bottom-right corner, or `Ctrl+Shift+P` → "Python: Select Interpreter").
   This is the #1 cause of "ModuleNotFoundError" even after installing
   requirements.

4. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

5. Run the app:
   ```
   python app.py
   ```

6. Open http://127.0.0.1:5000 in your browser. Open it in a second
   (private/incognito) window too, so you have two separate sessions to
   chat between.

## Troubleshooting

- **"ModuleNotFoundError: No module named 'flask_socketio'"** — venv not
  activated, or wrong interpreter selected in VS Code (see step 3).
- **Messages not appearing / connection issues** — check the browser
  console (F12) for errors, and make sure nothing else is already using
  port 5000.
- **"Address already in use"** — change `port=5000` at the bottom of
  `app.py` to another number (e.g. `5050`).
- **If you previously had `eventlet` installed**, run
  `pip uninstall eventlet gevent -y` inside your venv first — having them
  installed changes which mode Flask-SocketIO picks automatically.
