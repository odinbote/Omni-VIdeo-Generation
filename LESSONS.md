# Lessons: what Gemini Omni gets wrong and what fixed it

Every item below cost at least one retake. The fixes are prompt wording; the exact paragraphs are in the specs.

## Words
- **Dropped last word** ("…has seen the word." instead of "…the word LoRA."). Fix: add a second to the clip, and append "(the final word 'X' must be spoken clearly, then a quiet half-second)".
- **Dropped small words** ("a copy, popular photos" for "a copy of the popular photos"). Fix: "(every word, including 'a copy of the popular photos')".
- **Substituted word** ("That's a deal" for "That's attention"; "pay" for "paper"). Fix: pin the pronunciation: "(said clearly as at-TEN-shun)", "(two clear syllables, PAY-per, meaning a research paper)". Gemini 2.5 Flash transcription missed "pay"; Gemini 2.5 Pro on the first two seconds caught it. Use the stronger model for single-word doubts.
- **Doubled first word** ("Five, five…", "here, here's…"). Fix: give the model a lead-in: "And five," instead of "Five." Or "(start cleanly on 'Here's', said once)".
- **Stray filler** ("Okay." / "Look." before the line). Fix: "(start directly on the word 'Try', no filler word before it)".
- **Slurred first word when rushed** ("Egg", "Ar-ag", "Bragg" for "Rag"). Fix: "the first word is 'rag' exactly like in 'rag doll', crisp R".
- **Acronyms**: write "M-C-P" for letters, "LoRA (pronounced LOR-ah, two syllables)". "fanout" is often said as two words; it did not matter for these.

## Timing
- Ask for "a silent half-second pause before the first word and a quiet half-second after the last word" in every prompt. The stitcher relies on the gaps. Clips that speak to the last frame get retaken.
- Pace: Omni tops out around "medium" by transcription judgement whatever you ask. "Fast, no pauses inside a sentence" helps a little; whispering does not really happen, it becomes a hushed manner.

## Hands and the mic
- **Mic handover** (mic moves to the other hand). Fix: a HAND MAP paragraph that says which hand holds the mic in the first frame, that it never lets go, and that the other hand "does all the gesturing on its own and never touches the mic or the mic hand".
- **Two hands on the mic at the end of a clip** (this presenter's habit). Fix: "At the end the free hand settles back down to her lap, well away from the mic."
- **Mic changes shape or floats** (handle disappears, mic held by the body, mic standing in mid-air during a big gesture). Fix: a THE MIC OBJECT paragraph describing the prop physically, plus calmer gestures: "small, low open-palm beats near her waist" instead of "three quick beats in the air".
- **Handle thickness drifts between clips** (every clip is a fresh generation). Fix: a HANDLE GEOMETRY paragraph. "About as thick as a marker pen" still produced fat tubes; "slim, pencil-thick, never a fat tube" plus "as thin as a pen, never thicker than her finger" held. Check consistency with a 3 fps scan of the stitched file, not sampled frames.
- **Finger counting** appears whenever a number is in the line. Fix: "No counting on fingers and no number gestures at any point: the free hand gestures with open palms and small natural movements only." Repeat "No finger counting." at the end of any cue that mentions a number.

## On-screen text and graphics
- **Burned-in captions** appear on roughly one take in ten, more on retakes. Fix: put "NO CAPTIONS. NO SUBTITLES. NO WORDS ON SCREEN. Plain footage only…" as the FIRST sentence of the prompt. At the end of the prompt it was ignored.
- **Literal drawings**: "sketches a grid in the air" produced a white grid overlay on the picture. Describe hand shapes only ("opens wide, palm out"), never an object to draw, and add "Nothing is drawn or overlaid in the frame".

## Infrastructure
- OpenRouter jobs sometimes fail with "Video generation failed" and no detail. Just resubmit; it is not charged.
- The OpenRouter workspace guardrail can be switched off for Omni by the workspace owner; when it is, every job returns a 404 "model-ignored-by-guardrail". Veo 3.1 on the same key is a fallback that will not match Omni's look.
- Passing the first frame also as the last frame locks the pose but makes the model drop words to get back to it. Not used.
- ElevenLabs speech-to-speech keeps word timing within ~20 ms, so lip sync survives; the key needs the Speech to Speech scope.

# Lessons from sets 14-29

## Accent
- **Omni can take the accent from the presenter's face.** The ginger office man (set 28) came out Australian or British in most takes, even with a long General American lock in the prompt. Removing the Australian-style exit sign from the first frame did not help. Check the accent on the first batch. The untested next step for set 28 is an ElevenLabs speech-to-speech swap.

## Free hand
- **First frame with the free hand reaching at the lens** (red cardigan): the hand tends to come back and close around the mic stick. What held: "The free hand drops straight down out of the bottom of the frame at the very start and stays out of frame, resting in her lap, for the entire clip". The cost is fewer hand gestures.
- **A raised index finger on "one", "once" or "a few"** appears even when the prompt forbids it. Dropping the hand out of frame fixes it most of the time, not always.
- **Spread five-finger palms** read as "five". Ask for a palm-up offer "with all fingers pressed together", low in the frame.
- **Both hands on a prop** (robot arm, set 24) removes finger counting altogether.

## Picture
- **Hard golden sun in the first frame looks like AI in the video.** Relight to soft window light at 4K (`tools/relight_frame.py`), then put the photo's fine detail back (`tools/detail_transplant.py`), because the relight smooths skin.
- **The camera can reframe mid-clip** and change the room and the mic. Fix: a CAMERA AND FRAMING paragraph, "no zoom in, no crop, no reframing, no tilt down, no cut".

## Checking
- Gemini 2.5 Pro (`tools/tailcheck.py`) hears dropped word endings that 2.5 Flash misses, but its answers vary between runs for "is this word cut off" and for accents. Ask more than once, and listen before publishing.
- Background sound (a fireplace, a workshop) can make the stitcher think speech is still going. Use `END_OVERRIDE="clip_06=2.9"` to set the end of a clip by hand.
- "User location is not supported" (HTTP 400) came up on single jobs. Resubmitting worked.
