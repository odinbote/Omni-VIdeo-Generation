import json,os,subprocess,sys,time
key=os.environ["OPENROUTER_API_KEY"]; od=sys.argv[1]
jobs=json.load(open(sys.argv[2] if len(sys.argv)>2 else f"{od}/jobs.json")); pending={n for n,j in jobs.items() if j}
def curl(url,out=None):
    c=["curl","-s",url,"-H",f"Authorization: Bearer {key}"]+(["-o",out] if out else [])
    return subprocess.run(c,capture_output=True,text=True).stdout
for i in range(120):
    for n in sorted(pending):
        try: st=json.loads(curl(f"https://openrouter.ai/api/v1/videos/{jobs[n]}")).get("status")
        except Exception as e: st=f"err"
        if st=="completed":
            curl(f"https://openrouter.ai/api/v1/videos/{jobs[n]}/content?index=0",f"{od}/{n}.mp4"); pending.discard(n); print(n,"downloaded",os.path.getsize(f"{od}/{n}.mp4"),flush=True)
        elif st in ("failed","cancelled","expired"): print(n,st,flush=True); pending.discard(n)
    if not pending: break
    time.sleep(8)
print("remaining:",sorted(pending))
