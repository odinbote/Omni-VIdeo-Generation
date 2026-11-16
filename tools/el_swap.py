"""Swap the voice on a clip with ElevenLabs speech-to-speech (same settings as the pipeline's sts()).
usage: ELEVENLABS_API_KEY=... python3 el_swap.py <in.mp4> <voice_id> <out.mp4>"""
import os, sys, json, subprocess, requests
FF = os.environ.get("FFMPEG","ffmpeg")
EL = "https://api.elevenlabs.io/v1"
src_mp4, voice, out_mp4 = sys.argv[1:4]
base = os.path.splitext(out_mp4)[0]
src = base + "_src.wav"; raw = base + "_voice.mp3"; outwav = base + "_voice.wav"
def sh(c): subprocess.run(c, check=True)
def dur(p):
    r = subprocess.run([FF, "-i", p], capture_output=True, text=True).stderr
    h, m, s = r.split("Duration: ")[1].split(",")[0].split(":"); return int(h)*3600 + int(m)*60 + float(s)
sh([FF, "-v", "error", "-y", "-i", src_mp4, "-vn", "-ac", "1", "-ar", "44100", src])
H = {"xi-api-key": os.environ["ELEVENLABS_API_KEY"]}
vs = json.dumps({"stability": 0.40, "similarity_boost": 0.80, "style": 0.15, "use_speaker_boost": False})
match = False
for attempt in range(3):
    with open(src, "rb") as f:
        r = requests.post(f"{EL}/speech-to-speech/{voice}", params={"output_format": "mp3_44100_192"}, headers=H,
                          files={"audio": (os.path.basename(src), f, "audio/wav")},
                          data={"model_id": "eleven_multilingual_sts_v2", "voice_settings": vs, "remove_background_noise": "false"}, timeout=300)
    if not r.ok: sys.exit(f"STS failed {r.status_code}: {r.text[:300]}")
    open(raw, "wb").write(r.content)
    sh([FF, "-v", "error", "-y", "-i", raw, "-ar", "44100", "-ac", "1", outwav])
    d_in, d_out = dur(src), dur(outwav); match = abs(d_in - d_out) <= 0.05
    print(f"attempt {attempt+1}: in {d_in:.3f}s out {d_out:.3f}s -> {'match' if match else 'MISMATCH'}")
    if match: break
sh([FF, "-v", "error", "-y", "-i", src_mp4, "-i", outwav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out_mp4])
print("wrote", out_mp4, "duration match:", match)
