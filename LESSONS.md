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
