#!/usr/bin/env python3
"""Generate the 6-section Leo Carlsson offer-sheet article narration (Gemini-TTS).

Key resolution: argv[1] -> GOOGLE_TTS_KEY env -> .google-tts-key file.
Writes audio/01-the-deal.wav ... audio/06-if-anaheim-declines.wav.
"""
import base64
import json
import os
import struct
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = "Charon"

SECTIONS = [
    ("01-the-deal", """
Everything you need to know about Philadelphia's stunning Leo Carlsson offer sheet —
by Mike from PuckPedia. The hockey world is buzzing after the Philadelphia Flyers
signed Anaheim Ducks restricted free agent forward Leo Carlsson to a five-year,
ninety million dollar offer sheet. The eighteen million dollar average annual value
guarantees Carlsson will become the league's highest-paid player — for the moment.
What's up in the air is who will be on the hook for the ninety million: Philadelphia,
or Anaheim. Here's a primer on offer sheets, and what it means now for Carlsson,
the Flyers, and the Ducks.
"""),
    ("02-what-is-an-offer-sheet", """
First — what is an offer sheet? An offer sheet is a contract offered to a restricted
free agent by a team other than the player's current team. If the player signs it,
his original team — in this case Anaheim — has the right to match the terms, or
receive compensation in the form of draft picks.
"""),
    ("03-compensation", """
Now, the compensation. If Anaheim does not match, the draft pick compensation is
based on the annual average value of the new contract — higher-value deals mean
greater compensation. Carlsson's eighteen million dollar A-A-V is well north of the
top bracket, which starts at roughly eleven point nine million. As a result, if
Anaheim declines, the price is four Philadelphia first-round picks in the next five
drafts. Philadelphia owns its first-rounders in each of the next four drafts, so
those picks would go to Anaheim — and teams have no discretion over which years'
picks are used. One more rule: teams must use their own original draft picks as
compensation — picks acquired from other teams don't count. And if multiple picks
from the same round are owed, extra years are granted to deliver them.
"""),
    ("04-matching-period", """
The matching period. After an offer sheet is signed, the player's current team has
seven days to decide whether to match the offer, or accept the draft pick
compensation. The clock is ticking in Anaheim.
"""),
    ("05-if-anaheim-matches", """
So what if Anaheim matches? Adding Carlsson's eighteen million dollar cap hit for
twenty twenty-six, twenty-seven would leave the Ducks with seventeen million in
projected cap space and twenty players signed to their twenty-three-player active
roster. At face value that looks like plenty of cash for three players — but one of
them, fellow restricted free agent Cutter Gauthier, is still without a contract for
next season. Worth noting: as a ten point two C player, Gauthier is not offer-sheet
eligible. Meanwhile, several teams have approached the agent for the Ducks'
twenty-two-year-old defenseman Pavel Mintyukov about an offer sheet of his own. As
for Philadelphia — without Carlsson on the books next season, they'd be sitting on
a whopping twenty-nine million in projected space, all those first-round picks, and
perhaps a hole still burning in ownership's pocket.
"""),
    ("06-if-anaheim-declines", """
And if Anaheim declines? The Ducks would be left with thirty-five million dollars in
cap space, four Philadelphia first-round picks — and a six-foot-three,
two-hundred-and-ten-pound hole at their number one center position. With Carlsson's
eighteen million dollar cap hit on Philadelphia's cap sheet, the Flyers would still
have eleven million in projected cap space this season, with just one open roster
spot. That's everything you need to know about the Carlsson offer sheet — full
details at PuckPedia dot com.
"""),
]

STYLE = ("Read this as a polished, energetic sports-radio host narrating an NHL news "
         "story. Brisk broadcast pace, slight emphasis on dollar figures and team "
         "names, a touch of drama on the stakes: ")

def wav_from_pcm(pcm, rate=24000, channels=1, width=2):
    header = struct.pack("<4sI4s4sIHHIIHH4sI", b"RIFF", 36 + len(pcm), b"WAVE",
                         b"fmt ", 16, 1, channels, rate, rate * channels * width,
                         channels * width, width * 8, b"data", len(pcm))
    return header + pcm

def tts(key, text, out):
    url = ("https://generativelanguage.googleapis.com/v1beta/models/"
           "gemini-2.5-flash-preview-tts:generateContent")
    payload = {
        "contents": [{"parts": [{"text": STYLE + " ".join(text.split())}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}},
        },
    }
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json",
                                          "x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.loads(resp.read())
    pcm = base64.b64decode(data["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
    with open(out, "wb") as f:
        f.write(wav_from_pcm(pcm))
    print(f"wrote {out} ({os.path.getsize(out)} bytes)")

def main():
    key = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get("GOOGLE_TTS_KEY", "")).strip()
    if not key:
        kf = os.path.join(HERE, ".google-tts-key")
        if os.path.exists(kf):
            key = open(kf).read().strip()
    if not key:
        sys.exit("No Google TTS key (argv, GOOGLE_TTS_KEY, or .google-tts-key)")
    outdir = os.path.join(HERE, "audio")
    os.makedirs(outdir, exist_ok=True)
    for name, text in SECTIONS:
        out = os.path.join(outdir, f"{name}.wav")
        if os.path.exists(out) and os.path.getsize(out) > 100_000:
            print(f"skip {out} (exists)")
            continue
        for attempt in range(5):
            try:
                tts(key, text, out)
                break
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < 4:
                    wait = 30 * (attempt + 1)
                    print(f"429 rate-limited; retrying in {wait}s")
                    time.sleep(wait)
                else:
                    raise

if __name__ == "__main__":
    main()
