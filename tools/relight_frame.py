# usage: relight_frame.py <in> <out.png> <model e.g. google/gemini-3-pro-image-preview> <prompt.txt>   env: OPENROUTER_API_KEY, IMG_SIZE=4K
import json,base64,subprocess,sys,os
key=os.environ["OPENROUTER_API_KEY"]; src,out,model=sys.argv[1],sys.argv[2],sys.argv[3]
from PIL import Image; import io
im=Image.open(src).convert("RGB"); buf=io.BytesIO(); im.save(buf,"JPEG",quality=93)
b64=base64.b64encode(buf.getvalue()).decode()
prompt=open(sys.argv[4]).read().strip()
body={"model":model,"messages":[{"role":"user","content":[{"type":"text","text":prompt},{"type":"image_url","image_url":{"url":"data:image/jpeg;base64,"+b64}}]}],
 "modalities":["image","text"],"image_config":{"aspect_ratio":"9:16","image_size":os.environ.get("IMG_SIZE","1K")},"provider":{"order":["google-ai-studio"],"allow_fallbacks":False}}
p=out+".req.json"; json.dump(body,open(p,"w"))
r=subprocess.run(["curl","-s","https://openrouter.ai/api/v1/chat/completions","-H",f"Authorization: Bearer {key}","-H","Content-Type: application/json","--data-binary",f"@{p}"],capture_output=True,text=True).stdout
os.remove(p)
try:
    url=json.loads(r)["choices"][0]["message"]["images"][0]["image_url"]["url"]
    open(out,"wb").write(base64.b64decode(url.split(",",1)[1])); print("ok",out)
except Exception: print("fail",r[:300])
