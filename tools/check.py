import json,base64,subprocess,sys,os
FF=os.environ.get("FFMPEG","ffmpeg"); key=os.environ["OPENROUTER_API_KEY"]
def run(c): return subprocess.run(c,capture_output=True,text=True)
for n in sys.argv[1:]:
    f=f"{n}.mp4"
    if not os.path.exists(f): print(n,"MISSING"); continue
    err=run([FF,"-hide_banner","-i",f]).stderr; dur=[l for l in err.splitlines() if "Duration" in l][0].split(",")[0].strip()
    sil=run([FF,"-hide_banner","-i",f,"-af","silencedetect=n=-38dB:d=0.25","-f","null","-"]).stderr
    import re; ev=re.findall(r"silence_(start|end): ([0-9.]+)",sil)
    head=next((float(v) for k,v in ev if k=="end"),None) if ev and ev[0][0]=="start" and float(ev[0][1])<0.05 else 0.0
    tail=None
    if ev and ev[-1][0]=="end":
        starts=[float(v) for k,v in ev if k=="start"]; tail=round(float(ev[-1][1])-starts[-1],2)
    run([FF,"-v","error","-y","-i",f,"-vn","-ac","1","-ar","16000","-b:a","48k",f"a_{n}.mp3"])
    b=base64.b64encode(open(f"a_{n}.mp3","rb").read()).decode()
    body={"model":"google/gemini-2.5-flash","messages":[{"role":"user","content":[
      {"type":"text","text":"Transcribe every spoken word in this audio verbatim, with punctuation. Then on a second line, under 15 words: pace (slow / medium / fast), any artifacts or garbled sound at the start."},
      {"type":"input_audio","input_audio":{"data":b,"format":"mp3"}}]}]}
    json.dump(body,open(f"tr_{n}.json","w"))
    r=run(["curl","-s","https://openrouter.ai/api/v1/chat/completions","-H",f"Authorization: Bearer {key}","-H","Content-Type: application/json","--data-binary",f"@tr_{n}.json"]).stdout
    try: txt=json.loads(r)["choices"][0]["message"]["content"].strip()
    except Exception: txt=r[:200]
    D=float(dur.split("Duration: ")[1].split(":")[2])
    ts=[0.2,D*0.25,D*0.5,D*0.75,D-0.3]
    for i,t in enumerate(ts): run([FF,"-v","error","-y","-ss",f"{t:.2f}","-i",f,"-frames:v","1","-vf","scale=300:-1",f"k_{n}_{i}.jpg"])
    run([FF,"-v","error","-y"]+sum([["-i",f"k_{n}_{i}.jpg"] for i in range(5)],[])+["-filter_complex","[0][1][2][3][4]hstack=5",f"contact_{n}.jpg"])
    print(f"== {n} | {dur} | head gap {head:.2f}s | tail gap {tail}s\n{txt}")
