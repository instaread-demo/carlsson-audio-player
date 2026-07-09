# PuckPedia Article Audio Player — Leo Carlsson Offer Sheet

Live demo of a PuckPedia-style "Listen to this story" article player.
Narration: Google Gemini-TTS (voice Charon), six sections — The Deal, What Is an
Offer Sheet, Compensation, Matching Period, If Anaheim Matches, If Anaheim
Declines (~3:00). Content from the PuckPedia article by Mike from PuckPedia.

Regenerate audio: `python3 generate_audio.py` (Gemini API key via argv,
`GOOGLE_TTS_KEY`, or `.google-tts-key` — never committed). Retries on 429s.

Serve locally: `python3 -m http.server` (the player fetches WAVs, so no `file://`).
