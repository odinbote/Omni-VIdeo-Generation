import json,base64,subprocess,os,sys
f,q=sys.argv[1],sys.argv[2]
b=base64.b64encode(open(f,"rb").read()).decode()
body={"model":"google/gemini-2.5-pro","messages":[{"role":"user","content":[{"type":"text","text":q},{"type":"input_audio","input_audio":{"data":b,"format":"mp3"}}]}]}
p=f+".json"; json.dump(body,open(p,"w"))
r=subprocess.run(["curl","-s","https://openrouter.ai/api/v1/chat/completions","-H","Authorization: Bearer "+os.environ["OPENROUTER_API_KEY"],"-H","Content-Type: application/json","--data-binary","@"+p],capture_output=True,text=True).stdout
print(f.split("/")[-1],"->",json.loads(r)["choices"][0]["message"]["content"].replace("\n"," | "))
