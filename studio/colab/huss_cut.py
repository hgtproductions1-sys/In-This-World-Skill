"""Cut the CC BY 4.0 Free Sounds Library "Huss Huss Huss" recording into 3 clean bursts + a 3x sequence.
Download the source first (credit required): https://www.freesoundslibrary.com/huss-huss-huss-sound-effect/
    python huss_cut.py path/to/huss_source.wav      (run from the studio root; writes town-story-engine/assets/sfx/huss_cc_*.wav)
Burst windows below were measured on that specific recording; re-check them with the printed RMS table for other sources."""
import os
import sys
import numpy as np, soundfile as sf, scipy.signal as ss
x, sr = sf.read(sys.argv[1] if len(sys.argv) > 1 else "huss_fsl.wav"); x = x.astype(np.float32)
if x.ndim>1: x=x.mean(1)
# high-pass to strip drone fundamentals, keep breath noise
sos = ss.butter(4, 380, 'hp', fs=sr, output='sos'); y = ss.sosfiltfilt(sos, x).astype(np.float32)
env = np.sqrt(ss.lfilter(np.ones(480)/480,1,y**2))
def rms(a): return float(np.sqrt(np.mean(a**2)))
for a,b in [(0.40,0.66),(0.66,0.86),(0.85,1.05),(1.39,1.58),(1.60,1.80),(1.82,2.02)]:
    seg=y[int(a*sr):int(b*sr)]; print(a,b,"rms %.3f pk %.3f"%(rms(seg),np.abs(seg).max()))
# noise floor between bursts (tonal gap)
print("gap rms", rms(y[int(1.05*sr):int(1.35*sr)]))
SFX="town-story-engine/assets/sfx/"
outs=[]
for k,(a,b) in enumerate([(0.42,0.655),(0.665,0.855),(0.85,1.045)]):
    seg=y[int(a*sr):int(b*sr)].copy()
    # soft gate: attenuate samples below envelope threshold
    e=env[int(a*sr):int(b*sr)]; thr=np.percentile(e,35)
    g=np.clip((e-thr*0.6)/(thr*0.8+1e-9),0.15,1.0); g=ss.lfilter(np.ones(240)/240,1,g)
    seg*=g.astype(np.float32)
    f=int(0.006*sr); seg[:f]*=np.linspace(0,1,f); f2=int(0.03*sr); seg[-f2:]*=np.linspace(1,0,f2)
    seg=seg/np.abs(seg).max()*0.92
    sf.write(SFX+"huss_cc_%d.wav"%k, seg, sr, subtype="PCM_16"); outs.append(seg)
    print("burst",k,len(seg)/sr)
# 3x sequence at 0.21s spacing
buf=np.zeros(int(0.03*sr+0.42*sr+len(outs[2])+0.05*sr),np.float32)
for k,s in enumerate(outs):
    i=int((0.03+0.21*k)*sr); buf[i:i+len(s)]+=s*(0.92,0.96,1.04)[k]
buf=np.clip(buf,-0.97,0.97); sf.write(SFX+"huss_cc_3x.wav",buf,sr,subtype="PCM_16"); print("3x",len(buf)/sr)
