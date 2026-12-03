import re,subprocess,sys,os
FF=os.environ.get("FFMPEG","ffmpeg")
O=sys.argv[1]; PAD_IN=0.12; PAD_OUT=0.22
def run(c): return subprocess.run(c,capture_output=True,text=True)
def dur(p): return float(re.search(r"Duration: (\d+):(\d+):([\d.]+)",run([FF,"-i",p]).stderr).group(3))
def bounds(p,th):
    s=run([FF,"-hide_banner","-i",p,"-af",f"silencedetect=n={th}dB:d=0.15","-f","null","-"]).stderr
    ev=[(k,float(v)) for k,v in re.findall(r"silence_(start|end): ([0-9.]+)",s)]
    D=dur(p); start=0.0; end=D
    if ev and ev[0][0]=="start" and ev[0][1]<0.3 and len(ev)>1 and ev[1][1]>0.3: start=ev[1][1]
    if ev and ev[-1][0]=="end" and abs(ev[-1][1]-D)<0.05:
        st=[v for k,v in ev if k=="start"]; end=st[-1]
    return start,end,D
lines=[]; total=0
names=sys.argv[2].split(",") if len(sys.argv)>2 else [f"clip_{i:02d}" for i in range(1,9)]
for i,nm in enumerate(names,1):
    p=f"{O}/{nm}.mp4"
    for th in (-30,-26,-22,-18):
        start,end,D=bounds(p,th)
        if start>0.0: break
    ov=dict(kv.split('=') for kv in os.environ.get('START_OVERRIDE','').split(',') if kv)
    if nm in ov: start=float(ov[nm])
    ev_=dict(kv.split('=') for kv in os.environ.get('END_OVERRIDE','').split(',') if kv)
    if nm in ev_: end=float(ev_[nm])
    a=max(0,start-PAD_IN); b=min(D,end+PAD_OUT)
    out=f"seg_{i:02d}.mp4"
    run([FF,"-v","error","-y","-ss",f"{a:.3f}","-to",f"{b:.3f}","-i",p,"-c:v","libx264","-preset","medium","-crf","16","-pix_fmt","yuv420p","-r","24",
         "-c:a","aac","-b:a","192k","-ar","48000","-ac","2","-af","afade=t=in:st=0:d=0.03,afade=t=out:st=%.3f:d=0.04"%(b-a-0.04),out])
    total+=b-a; lines.append(f"file '{os.path.abspath(out)}'")
    print(f"{nm}: speech {start:.2f}-{end:.2f} of {D:.2f}s (th {th}dB) -> keep {a:.2f}-{b:.2f} = {b-a:.2f}s")
open("concat.txt","w").write("\n".join(lines)+"\n")
r=run([FF,"-v","error","-y","-f","concat","-safe","0","-i","concat.txt","-c","copy",sys.argv[3] if len(sys.argv)>3 else f"{O}/senior_sauce_aroll_stitched.mp4"])
print(r.stderr or "stitched ok", f"expected {total:.2f}s")
