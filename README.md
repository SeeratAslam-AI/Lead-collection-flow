# SafeX Solutions – WhatsApp Auto-Reply Bot
## Module: Lead Collection Flow (Week 2 – Individual Contribution, Group 1)

### What this module does
This module handles one specific part of the group's WhatsApp bot: when a
new prospect messages SafeX on WhatsApp, this module has a short
conversation with them to collect:

1. **Name**
2. **Contact info** (phone number or email)
3. **Interest** (what service/product they want)

Once all three are collected, the lead is saved to the database and a
summary is sent back to the user, simulating a "handoff" to the sales team.

### How it works (architecture)
- `lead_collection.py` – the core state machine. Tracks each user's
  conversation stage (`START` → `AWAITING_NAME` → `AWAITING_CONTACT` →
  `AWAITING_INTEREST` → `DONE`) in an in-memory session dictionary, and
  decides the bot's next question based on the current stage.
- `database.py` – SQLite storage (`leads.db`). Saves completed leads and
  exposes `get_all_leads()` for the group's dashboard/analytics module.
- `main.py` – FastAPI server with:
  - `POST /webhook` – Twilio WhatsApp webhook (receives real WhatsApp
    messages via Twilio, replies with TwiML).
  - `POST /test-message` – plain JSON endpoint for testing without Twilio.
  - `GET /leads` – returns all stored leads as JSON (for integration with
    the other group members' modules, e.g. the analytics dashboard).
- `test_flow.py` – sample script simulating full conversations with two
  test users; run this to see input/output for the demo/screenshots.

### Prerequisites
- Python 3.10+ installed (tested on Python 3.14)
- pip (comes with Python)
- A free [Twilio](https://twilio.com/try-twilio) account (only needed if you want to test with real WhatsApp messages)
- [ngrok](https://ngrok.com/download) (only needed for local testing with real WhatsApp — not needed if the server is deployed to a public host like Render)

### How to run it

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Run the sample conversation demo (no server needed):
   ```
   python test_flow.py
   ```

3. Run the actual server:
   ```
   uvicorn main:app --reload
   ```
   Then test it with:
   ```
   curl -X POST http://127.0.0.1:8000/test-message \
        -H "Content-Type: application/json" \
        -d '{"user_id": "923001234567", "message": "Hi"}'
   ```

4. To connect with real WhatsApp via Twilio Sandbox:

   a. **Create a Twilio account** at https://twilio.com/try-twilio (choose the
      free "Trial" plan — no cost, sufficient for testing/demo purposes).

   b. **Activate the WhatsApp Sandbox**: in the Twilio Console, go to
      `Messaging → Try it out → Send a WhatsApp message`. You'll see a
      Twilio WhatsApp number (e.g. `+1 415 523 8886`) and a join code
      (e.g. `join busy-mill`).

   c. **Connect your phone to the sandbox**: from your own WhatsApp, send
      the join code (e.g. `join busy-mill`) to that Twilio number. You
      should get a reply confirming you're connected. Any phone number
      can be used to join — it doesn't need to match the number used to
      sign up for Twilio.

   d. **Expose your local server to the internet with ngrok** (skip this
      step if deploying to a public host like Render/Railway instead):
      - Download ngrok from https://ngrok.com/download and sign up for a
        free account to get an authtoken.
      - Run: `ngrok config add-authtoken YOUR_AUTHTOKEN`
      - With the FastAPI server already running (`uvicorn main:app --reload`)
        in one terminal, open a **second** terminal and run:
        `ngrok http 8000`
      - ngrok will print a public URL like
        `https://xxxx-xx-xx.ngrok-free.app`. Keep this terminal open —
        closing it stops the tunnel.

   e. **Set the webhook URL in Twilio**: on the same Sandbox page, click
      the "Sandbox settings" tab. In the "When a message comes in" field,
      enter your public URL + `/webhook`, e.g.:
      `https://xxxx-xx-xx.ngrok-free.app/webhook`
      Make sure the method is set to `POST`, then click Save.

   f. **Test it**: send any message (e.g. "Hi") from your WhatsApp to the
      Twilio sandbox number. The bot should reply immediately, walking
      you through the name/contact/interest questions.

   Note: the ngrok free tier generates a new URL every time it's restarted,
   so the Twilio webhook URL will need to be updated again after restarting
   ngrok. Deploying to a host like Render/Railway avoids this by giving a
   permanent URL.

### Integration notes for the group
- Other modules can call `GET /leads` to pull collected lead data
  (e.g. for the analytics dashboard module).
- `database.py`'s `save_lead()` / `get_all_leads()` functions use a
  simple SQLite file (`leads.db`) — if the group is using one shared
  database across all 5 modules, this schema can be merged into the
  shared FastAPI/SQLite backend from Week 1 instead of a separate file.
- The state machine is intentionally kept in-memory (a Python dict) for
  simplicity during development/demo. For production use across multiple
  server workers, this should be swapped for a persistent store (e.g.
  Redis or a DB table) — noted here as a known limitation / future
  improvement.

### Deployment considerations
For this demo, the bot was tested end-to-end on real WhatsApp using the
Twilio Sandbox with ngrok exposing the local FastAPI server (see setup
steps above). We also explored deploying to free hosting platforms for a
permanent public URL:
- **Render** requires payment card verification even on its free instance
  tier (no charge, but verification is mandatory).
- **PythonAnywhere**'s free tier does not support the threading required
  to run async frameworks like FastAPI under its WSGI-based workers,
  causing request timeouts (HARAKIRI worker kills) even with an ASGI-to-WSGI
  adapter (`a2wsgi`) in place.

For a production deployment with a permanent public URL, a paid hosting
tier (Render Starter, Railway, etc.) or a proper ASGI-compatible host
would be needed. This is noted as a known limitation/future improvement
rather than a blocker for the current demo scope.

### Known limitations (for the report)
- Name extraction uses simple filler-word stripping rather than a full
  NLP model (spaCy NER); works well for typical short replies but is not
  perfect for unusual phrasing.
- Session state is stored in memory, so it resets if the server restarts.
