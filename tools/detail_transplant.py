"""Lighting from a relit image + fine texture from the original. usage: detail_transplant.py original relit out [sigma]"""
import cv2, numpy as np, sys
orig=cv2.imread(sys.argv[1], cv2.IMREAD_COLOR); relit=cv2.imread(sys.argv[2], cv2.IMREAD_COLOR)
sig=float(sys.argv[4]) if len(sys.argv)>4 else 3.0
H,W=orig.shape[:2]
relit=cv2.resize(relit,(W,H),interpolation=cv2.INTER_AREA)
# align relit to original (affine ECC on grey, coarse structure)
g1=cv2.GaussianBlur(cv2.cvtColor(orig,cv2.COLOR_BGR2GRAY),(0,0),2).astype(np.float32)/255
g2=cv2.GaussianBlur(cv2.cvtColor(relit,cv2.COLOR_BGR2GRAY),(0,0),2).astype(np.float32)/255
# normalise brightness so ECC compares structure not light
g1=(g1-cv2.GaussianBlur(g1,(0,0),25)); g2=(g2-cv2.GaussianBlur(g2,(0,0),25))
M=np.eye(2,3,dtype=np.float32)
try:
    cc,M=cv2.findTransformECC(g1,g2,M,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,200,1e-6),None,5)
    print("ECC",round(cc,4),"shift",M[:,2].round(2),"scale",M[0,0].round(4),M[1,1].round(4))
except cv2.error as e: print("ECC failed",e)
relit=cv2.warpAffine(relit,M,(W,H),flags=cv2.INTER_LINEAR+cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
# per-pixel refinement with dense optical flow (structure images, light-normalised)
def norm(img):
    g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY).astype(np.float32)
    g=g-cv2.GaussianBlur(g,(0,0),15); g=g/(cv2.GaussianBlur(np.abs(g),(0,0),15)+1e-3)
    return cv2.normalize(g,None,0,255,cv2.NORM_MINMAX).astype(np.uint8)
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_ULTRAFAST+2)
flow=dis.calc(norm(orig),norm(relit),None)
flow=cv2.GaussianBlur(flow,(0,0),2)
print("flow px: median",round(float(np.median(np.linalg.norm(flow,axis=2))),2),"p99",round(float(np.percentile(np.linalg.norm(flow,axis=2),99)),2))
gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
relit=cv2.remap(relit,gx+flow[...,0],gy+flow[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
o=orig.astype(np.float32); r=relit.astype(np.float32)
# texture = original high frequencies, in luminance ratio form so it scales with the new light
ol=cv2.cvtColor(orig,cv2.COLOR_BGR2LAB).astype(np.float32); rl=cv2.cvtColor(relit,cv2.COLOR_BGR2LAB).astype(np.float32)
L_o=ol[...,0]; L_r=rl[...,0]
detail=L_o-cv2.GaussianBlur(L_o,(0,0),sig)
L=cv2.GaussianBlur(L_r,(0,0),sig)+detail
out=rl.copy(); out[...,0]=np.clip(L,0,255)
# keep chroma from relit but smooth fine chroma to the relit's own
res=cv2.cvtColor(out.astype(np.uint8),cv2.COLOR_LAB2BGR)
cv2.imwrite(sys.argv[3],res,[cv2.IMWRITE_PNG_COMPRESSION,3])
# residual misalignment metric: detail correlation
d_r=L_r-cv2.GaussianBlur(L_r,(0,0),sig)
print("detail corr (orig vs aligned relit)",round(float(np.corrcoef(detail.ravel(),d_r.ravel())[0,1]),3))
