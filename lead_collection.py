"""
SafeX Solutions - WhatsApp Auto-Reply Bot
Module: Lead Collection Flow
Author: Seerat (Group 1 - Week 2 individual contribution)

This module implements a simple state machine that walks a WhatsApp
user through 3 questions (name, contact, interest) and then hands off
the collected lead to the sales/database layer.

Design:
    Each user (identified by their WhatsApp number / user_id) has a
    "session" that tracks which state they are currently in. States:

    START            -> bot sends greeting + asks for name
    AWAITING_NAME     -> user's reply is saved as name, bot asks for contact
    AWAITING_CONTACT  -> user's reply is validated (phone/email), bot asks interest
    AWAITING_INTEREST -> user's reply is saved as interest, lead is completed
    DONE              -> conversation finished, lead has been handed off

This keeps sessions in memory (a dict) for simplicity/testing.
In production this dict would be swapped for a Redis/DB-backed store
so state survives server restarts (noted in documentation).
"""

import re
from datetime import datetime

# ---------------------------------------------------------------------
# In-memory session store: { user_id: { "state": ..., "data": {...} } }
# ---------------------------------------------------------------------
sessions = {}

# Simple validation patterns
EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_PATTERN = re.compile(r"(\+?\d[\d\s\-]{7,15}\d)")


def extract_name(text: str) -> str:
    """
    Very simple name cleanup: removes common filler words and
    capitalizes properly. (Can be upgraded to spaCy NER later —
    noted as a future improvement in documentation.)
    """
    filler = ["my name is", "this is", "i am", "im", "naam", "mera"]
    cleaned = text.lower()
    for f in filler:
        # \b...\b ensures we only remove whole-word matches, so filler
        # words like "im" don't accidentally strip letters out of real
        # names (e.g. "Fatima" contains "im" as a substring).
        cleaned = re.sub(rf"\b{re.escape(f)}\b", "", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" .,-")
    return cleaned.title() if cleaned else text.strip().title()


def extract_contact(text: str):
    """
    Tries to find an email or phone number inside the user's message.
    Returns the matched string, or None if nothing valid found.
    """
    email_match = EMAIL_PATTERN.search(text)
    if email_match:
        return email_match.group(0)

    phone_match = PHONE_PATTERN.search(text)
    if phone_match:
        # strip spaces/dashes for a clean stored format
        return re.sub(r"[\s\-]", "", phone_match.group(0))

    return None


def get_session(user_id: str):
    """Fetch existing session or create a fresh one in START state."""
    if user_id not in sessions:
        sessions[user_id] = {"state": "START", "data": {}}
    return sessions[user_id]


def reset_session(user_id: str):
    """Used for testing / when a user wants to restart the flow."""
    sessions[user_id] = {"state": "START", "data": {}}


def handle_message(user_id: str, message: str, save_lead_callback=None) -> str:
    """
    Main entry point. Given a user_id and their incoming WhatsApp
    message, advances the state machine and returns the bot's reply.

    save_lead_callback: optional function(lead_dict) called once the
    lead is fully collected (used to plug in the database layer
    without this module depending directly on it).
    """
    session = get_session(user_id)
    state = session["state"]
    message = message.strip()

    # --- STATE: START ---------------------------------------------
    if state == "START":
        session["state"] = "AWAITING_NAME"
        return ("Welcome to SafeX Solutions! 👋\n"
                "I can help connect you with our team.\n"
                "Could you tell me your *name* to get started?")

    # --- STATE: AWAITING_NAME ---------------------------------------
    if state == "AWAITING_NAME":
        name = extract_name(message)
        session["data"]["name"] = name
        session["state"] = "AWAITING_CONTACT"
        return (f"Nice to meet you, {name}! 🙂\n"
                 "Could you share your *phone number or email* "
                 "so our team can reach you?")

    # --- STATE: AWAITING_CONTACT -------------------------------------
    if state == "AWAITING_CONTACT":
        contact = extract_contact(message)
        if not contact:
            return ("Hmm, I couldn't quite catch a valid phone number "
                    "or email there. Could you please share it again?\n"
                    "(e.g. 03001234567 or name@email.com)")
        session["data"]["contact"] = contact
        session["state"] = "AWAITING_INTEREST"
        return ("Got it, thank you! 📌\n"
                "Lastly, what service or product are you *interested in*?")

    # --- STATE: AWAITING_INTEREST ------------------------------------
    if state == "AWAITING_INTEREST":
        session["data"]["interest"] = message
        session["data"]["timestamp"] = datetime.now().isoformat(timespec="seconds")
        session["data"]["status"] = "completed"
        session["state"] = "DONE"

        lead = session["data"].copy()
        lead["user_id"] = user_id

        if save_lead_callback:
            save_lead_callback(lead)

        return (f"Perfect, thank you {lead['name']}! ✅\n"
                "I've passed your details to our sales team — "
                "someone will contact you shortly.\n\n"
                f"Summary:\n"
                f"• Name: {lead['name']}\n"
                f"• Contact: {lead['contact']}\n"
                f"• Interest: {lead['interest']}")

    # --- STATE: DONE --------------------------------------------------
    if state == "DONE":
        return ("You're all set! Our team already has your details. "
                "Type 'restart' if you'd like to submit a new inquiry.")

    # Fallback (should not normally be reached)
    reset_session(user_id)
    return "Let's start over. What is your name?"
