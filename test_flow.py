"""
SafeX Solutions - WhatsApp Auto-Reply Bot
Module: Lead Collection Flow - Sample Test / Demo Script

This simulates a real WhatsApp conversation without needing an
actual Twilio/WhatsApp connection. Run this file directly to see
sample input/output for the demo, screenshots, and video.

Run with:
    python test_flow.py
"""

from lead_collection import handle_message, reset_session
from database import init_db, save_lead, get_all_leads

init_db()

# Simulate two different prospects messaging the bot
test_conversations = {
    "923001234567": [
        "Hi",
        "My name is Seerat Khan",
        "seerat@email.com",
        "I'm interested in web development services",
    ],
    "923217654321": [
        "Assalam o Alaikum",
        "Ali Raza",
        "03211234567",
        "AI chatbot integration for my business",
    ],
}

for user_id, messages in test_conversations.items():
    reset_session(user_id)  # start fresh for the demo
    print(f"\n{'='*60}")
    print(f"Conversation with user: {user_id}")
    print(f"{'='*60}")
    for msg in messages:
        print(f"\nUSER  : {msg}")
        reply = handle_message(user_id=user_id, message=msg, save_lead_callback=save_lead)
        print(f"BOT   : {reply}")

print(f"\n\n{'='*60}")
print("All leads currently stored in the database:")
print(f"{'='*60}")
for lead in get_all_leads():
    print(lead)
