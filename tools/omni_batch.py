"""Submit a batch of Omni image-to-video jobs. usage: omni_batch.py spec.json  (spec: {"frame":..., "outdir":..., "common":..., "clips":[{"name","line","dur","direction"}]})"""
import json,base64,subprocess,sys,os
from PIL import Image
spec=json.load(open(sys.argv[1])); key=os.environ["OPENROUTER_API_KEY"]
only=set(sys.argv[2].split(",")) if len(sys.argv)>2 else None
od=spec["outdir"]; os.makedirs(od,exist_ok=True)
Image.open(spec["frame"]).convert("RGB").save(f"{od}/first_frame.jpg",quality=97,subsampling=0)
b64=base64.b64encode(open(f"{od}/first_frame.jpg","rb").read()).decode()
jobs={}
for c in spec["clips"]:
    if only and c["name"] not in only: continue
    prompt=spec["common"].replace("{LINE}",c["line"]).replace("{DIRECTION}",c["direction"])
    body={"model":"google/gemini-omni-1.2-flash","prompt":prompt,"duration":c["dur"],"aspect_ratio":"9:16","resolution":"1080p","generate_audio":True,
          "frame_images":[{"type":"image_url","image_url":{"url":"data:image/jpeg;base64,"+b64},"frame_type":"first_frame"}]+([{"type":"image_url","image_url":{"url":"data:image/jpeg;base64,"+b64},"frame_type":"last_frame"}] if c.get("lastframe") else [])}
    p=f"{od}/{c['name']}_req.json"; json.dump(body,open(p,"w"))
    open(f"{od}/{c['name']}_prompt.txt","w").write(prompt)
    r=subprocess.run(["curl","-s","https://openrouter.ai/api/v1/videos","-H",f"Authorization: Bearer {key}","-H","Content-Type: application/json","--data-binary",f"@{p}"],capture_output=True,text=True).stdout
    try: jid=json.loads(r).get("id")
    except Exception: jid=None
    print(c["name"],c["dur"],"s ->",jid or r[:200]); jobs[c["name"]]=jid
old=json.load(open(f"{od}/jobs.json")) if os.path.exists(f"{od}/jobs.json") else {}
old.update(jobs); json.dump(old,open(f"{od}/jobs.json","w"),indent=1)
