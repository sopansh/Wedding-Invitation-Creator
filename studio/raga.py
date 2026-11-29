# Offline render of the same raga the invitation plays in the browser (Karplus-Strong plucks, drone + Yaman phrase, echo).
import numpy as np, wave, sys
SR=44100; DUR=float(sys.argv[1]) if len(sys.argv)>1 else 56
SA=138.59; hz=lambda s: SA*2**(s/12)
rng=np.random.default_rng(3)
cache={}
def pluck(f):
    f=round(f,2)
    if f in cache: return cache[f]
    n=int(SR*3.6); N=round(SR/f); y=np.zeros(n)
    y[:N]=(rng.random(N)*2-1)*.5
    for i in range(N,n): y[i]=.4985*(y[i-N]+y[i-N-1])
    y[-2000:]*=np.linspace(1,0,2000)
    cache[f]=y; return y
out=np.zeros(int(SR*(DUR+4)))
def play(f,at,g):
    s=pluck(f); i=int(at*SR); e=min(len(out),i+len(s)); out[i:e]+=s[:e-i]*g
t=.1;di=0
while t<DUR+2:
    play([hz(-5),hz(0),hz(0),hz(-12)][di%4],t,.85 if di%4==3 else .6); t+=1.5 if di%4==3 else .75; di+=1
phrase=[12,14,16,18,19,18,16,14,12,16,14,11,12,14,12,7,11,12,14,16,19,21,19,18,16,14,12]
dur=[1,1,1,1.5,1.5,1,1,1.5,2,1,1,1.5,2.5,1,1,2,1,1,1,1.5,1.5,1,1,1,1,1.5,3]
t=3;ni=0
while t<DUR+2:
    play(hz(phrase[ni%len(phrase)]),t,.5); t+=dur[ni%len(dur)]*.9; ni+=1
# simple lowpass (one-pole x2 ~2.8 kHz), then feedback echo
a=np.exp(-2*np.pi*2800/SR)
for _ in range(2):
    y=np.zeros_like(out); p=0
    # vectorised-ish: use lfilter-like loop in chunks
    for i in range(len(out)): p=(1-a)*out[i]+a*p; y[i]=p
    out=y
D=int(.31*SR); wet=np.zeros_like(out)
for i in range(D,len(out)): wet[i]=out[i-D]+.34*wet[i-D]
mix=(out+wet)*.24
mix=mix[:int(SR*DUR)]; fade=int(SR*2.5); mix[-fade:]*=np.linspace(1,0,fade)
mix=mix/np.max(np.abs(mix))*.8
w=wave.open('raga.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
print('ok',len(mix)/SR)
