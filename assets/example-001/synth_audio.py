import numpy as np, wave, json
from scipy.signal import butter, sosfilt, lfilter
sr=48000; DUR=144.6
rng=np.random.default_rng(7)

def env_exp(n, a=0.003, d=0.12):
    t=np.arange(n)/sr
    return np.minimum(t/a,1)*np.exp(-t/d)

def tone(freq, dur, decay=0.12, attack=0.004, kind='sine', detune=0.0):
    n=int(sr*dur); t=np.arange(n)/sr
    ph=2*np.pi*freq*t
    if kind=='sine': y=np.sin(ph)
    elif kind=='tri': y=2/np.pi*np.arcsin(np.sin(ph))
    elif kind=='soft': y=np.sin(ph)+0.25*np.sin(2*ph)+0.08*np.sin(3*ph)
    a=np.minimum(t/attack,1); e=np.exp(-t/decay)
    return y*a*e

def noise(dur, lp=None, hp=None):
    n=int(sr*dur); y=rng.standard_normal(n)
    if hp: y=sosfilt(butter(2,hp,'hp',fs=sr,output='sos'),y)
    if lp: y=sosfilt(butter(2,lp,'lp',fs=sr,output='sos'),y)
    return y

def addmix(a,b,gb=1.0):
    n=max(len(a),len(b)); y=np.zeros(n); y[:len(a)]+=a; y[:len(b)]+=b*gb; return y
def place(buf, sig, t, gain=1.0, pan=0.0):
    i=int(t*sr); n=len(sig)
    if i>=buf.shape[0]: return
    n=min(n,buf.shape[0]-i)
    l=gain*min(1,1-pan); r=gain*min(1,1+pan)
    buf[i:i+n,0]+=sig[:n]*l; buf[i:i+n,1]+=sig[:n]*r

# ---------- SFX buffer ----------
sfx=np.zeros((int(DUR*sr),2))
def msg(t, f1=660, f2=990):
    y=addmix(tone(f1,0.07,0.035),tone(f2,0.09,0.05),0.6)
    place(sfx,y,t,0.16,0.1)
def click(t,g=0.12):
    y=addmix(tone(1500,0.03,0.012)*0.5,noise(0.02,hp=1800)*0.15)
    place(sfx,y,t,g,0.0)
def tick(t,f=1760,g=0.11):
    place(sfx,tone(f,0.045,0.02),t,g,0.05)
def chime(t,notes=[659.25,987.77],g=0.13):
    y=sum(tone(f,0.42,0.16) for f in notes)/len(notes)
    place(sfx,y,t,g,0.0)
def confirm(t):
    y=np.zeros(int(sr*0.85))
    for k,f in enumerate([523.25,659.25,783.99,1046.5]):
        s=tone(f,0.45,0.18); i=int(k*0.07*sr); y[i:i+len(s)]+=s*0.5
    place(sfx,y,t,0.15)
def warn(t,g=0.14,f=196):
    y=addmix(tone(f,0.45,0.2,attack=0.02,kind='tri'),tone(f*1.5,0.45,0.18,attack=0.02,kind='tri'),0.5)
    y=sosfilt(butter(2,700,'lp',fs=sr,output='sos'),y)
    place(sfx,y,t,g,0.0)
def thud(t,g=0.22,f=58):
    n=int(sr*0.45); tt=np.arange(n)/sr
    fr=f*(1+0.6*np.exp(-tt*22)); ph=2*np.pi*np.cumsum(fr)/sr
    y=np.sin(ph)*np.exp(-tt*6.5)+noise(0.45,lp=120)[:n]*0.15*np.exp(-tt*20)
    place(sfx,y,t,g,0.0)
def whoosh(t,g=0.055,dur=0.4):
    n=int(sr*dur); tt=np.arange(n)/sr; y=rng.standard_normal(n)
    # sweep via amplitude-modulated bandpass approximations
    y=sosfilt(butter(2,[350,1400],'bp',fs=sr,output='sos'),y)
    e=np.sin(np.pi*tt/dur)**2
    place(sfx,y*e,t,g,0.0)
def shimmer(t,g=0.05,dur=0.5,base=880):
    n=int(sr*dur); tt=np.arange(n)/sr
    y=np.zeros(n)
    for i,f in enumerate([base,base*1.5,base*2.0]):
        y+=np.sin(2*np.pi*f*tt+i)*np.exp(-tt*7)*0.35
    place(sfx,y,t,g,0.0)

# --- event map ---
# S1 chat
for tt in [4.55,5.32,6.12]: msg(tt)
click(6.88); shimmer(6.95,0.05); tick(8.68,880,0.1); tick(10.05,1320,0.11)
thud(11.58,0.2,52); warn(11.6,0.09,220)
# scene transitions
for tt in [4.2,13.05,18.55,29.05,41.0,45.95,60.78,75.92,83.68,92.25,109.15,123.45,133.9]:
    whoosh(tt-0.05)
# S3
click(18.68); click(19.0); click(21.55); tick(23.15,440,0.12); tick(25.77,660,0.08); tick(27.77,392,0.12); warn(28.28,0.08,246)
# S4
click(29.55); click(32.27); tick(35.25,880); tick(35.85,988); tick(36.45,1175); chime(38.0,[587.33,880],0.11); tick(39.62,1320,0.07); tick(39.9,1320,0.07); tick(40.18,1175,0.07)
# S6
click(46.02); tick(48.15,660,0.07); click(49.9); confirm(50.18); tick(52.63,784); tick(53.91,698); tick(55.31,587); tick(56.79,1175,0.08); tick(57.91,523)
# S7
shimmer(61.99,0.05,1.2,1046); tick(63.35,440); tick(64.35,880); whoosh(65.94,0.06); tick(67.15,330,0.11); warn(68.93,0.07,180); shimmer(69.73,0.04,0.8,880); tick(71.97,523); chime(74.5,[659.25,987.77],0.1)
# S9
click(83.72); tick(83.85,698); tick(84.2,523); warn(86.82,0.1,220); tick(88.25,440,0.06); click(89.82)
# S10
click(92.35); chime(93.92,[523.25,783.99],0.1); tick(101.15,784); tick(102.79,330,0.1)
for k in range(14): tick(104.08+k*0.17, 1200+k*30, 0.055)
confirm(106.58)
# S11
click(109.32); chime(110.74,[587.33,880],0.1); warn(114.2,0.09,246); tick(117.45,784); whoosh(118.52,0.06); tick(118.82,523); tick(119.45,659); tick(120.08,784); confirm(121.45)
# S12
thud(123.72,0.15,65); tick(125.05,392,0.09); warn(127.15,0.08,220); thud(128.35,0.12,58); warn(129.25,0.09,196); thud(131.79,0.2,52); thud(133.03,0.17,44)
# S13/end
shimmer(136.15,0.05,0.6,988); tick(137.11,440); tick(138.07,330); confirm(139.45); whoosh(142.3,0.07); chime(142.6,[392,587.33,783.99,987.77],0.12)

# ---------- ambient bed ----------
N=int(DUR*sr); t=np.arange(N)/sr
bed=np.zeros((N,2))
def midi(m): return 440*2**((m-69)/12)
# chord voicings (MIDI): Dm9, Bbmaj7, Fmaj9, Csus? -> resolve
chords=[
 [38,45,53,60,64,69],   # D2 A2 F3 C4 E4 A4
 [34,41,50,57,60,65],   # Bb1 F2 D3 A3 C4 F4
 [41,48,57,64,67,72],   # F2 C3 A3 E4 G4 C5
 [36,43,52,60,62,67],   # C2 G2 E3 C4 D4 G4
 [38,45,53,60,64,69],   # D2 A2 F3 C4 E4 A4
 [38,45,57,62,66,69],   # D2 A2 A3 D4 F#4 A4 (resolve)
]
segdur=8.0; xf=3.0
def pad_chord(notes, start, dur, gain=1.0, bright=900):
    n=int(sr*dur); tt=np.arange(n)/sr
    y=np.zeros((n,2))
    for k,m in enumerate(notes):
        f=midi(m)
        for d,pan in [(-0.0025,-0.5),(0.0025,0.5)]:
            ph=2*np.pi*f*(1+d)*tt + rng.uniform(0,6.28)
            w=0.55+0.45*np.sin(2*np.pi*(0.07+0.013*k)*tt + rng.uniform(0,6.28))
            s=np.sin(ph)*0.6+np.sin(2*ph)*0.12*np.exp(-tt*0.05)
            y[:,0]+=s*w*(0.5-0.35*pan)*gain if pan<0 else 0
    # simpler: build mono then slight stereo detune
    return None
# Build bed: each chord synth with detuned L and R
pos=0.0; ci=0
starts=[0.0,8.0,16.0,24.0,32.0,40.0,48.0,56.0,64.0,72.0,80.0,88.0,96.0,104.0,112.0,120.0,128.0,136.0,141.4]
for idx,st in enumerate(starts):
    if idx<18:
        ch=chords[idx%4]
        dur=min(segdur+xf, DUR-st)
        if st+dur<=0: continue
        n=int(sr*dur); tt=np.arange(n)/sr
        L=np.zeros(n); R=np.zeros(n)
        for k,m in enumerate(ch):
            f=midi(m)
            for det,arr in [(-0.0018,L),(0.0018,R)]:
                ph=2*np.pi*f*(1+det)*tt+rng.uniform(0,6.28)
                lfo=0.6+0.4*np.sin(2*np.pi*(0.06+0.011*k)*tt+rng.uniform(0,6.28))
                arr+=(np.sin(ph)+0.18*np.sin(2*ph))*lfo*(0.34 if k>2 else 0.52)
        # envelopes
        a=int(2.6*sr); r=int(3.2*sr)
        env=np.ones(n); env[:a]=np.linspace(0,1,a)**1.5; env[-r:]=np.linspace(1,0,r)**1.3
        L*=env; R*=env
        i=int(st*sr); m=min(n,N-i)
        if m>0: bed[i:i+m,0]+=L[:m]*0.1; bed[i:i+m,1]+=R[:m]*0.1
    else:
        # final resolve chord
        ch=[38,45,54,57,64,69,74]
        dur=DUR-st; n=int(sr*dur); tt=np.arange(n)/sr
        L=np.zeros(n); R=np.zeros(n)
        for k,m in enumerate(ch):
            f=midi(m)
            for det,arr in [(-0.0018,L),(0.0018,R)]:
                ph=2*np.pi*f*(1+det)*tt+rng.uniform(0,6.28)
                arr+=np.sin(ph)*(0.5 if k<2 else 0.32)*(1+0.15*np.sin(2*np.pi*0.2*tt))
        env=np.ones(n); a=int(1.2*sr); env[:a]=np.linspace(0,1,a)**1.4
        f0=int(1.1*sr); env[-f0:]=np.linspace(1,0,f0)**1.5
        L*=env; R*=env; i=int(st*sr); m=min(n,N-i); bed[i:i+m,0]+=L[:m]*0.1; bed[i:i+m,1]+=R[:m]*0.1
# lowpass bed
sos=butter(2,1100,'lp',fs=sr,output='sos')
bed[:,0]=sosfilt(sos,bed[:,0]); bed[:,1]=sosfilt(sos,bed[:,1])
# air layer
air=rng.standard_normal(N)*0.5
air=sosfilt(butter(2,[2500,7000],'bp',fs=sr,output='sos'),air)
air*=0.012*(0.6+0.4*np.sin(2*np.pi*0.045*t))
bed[:,0]+=air; bed[:,1]+=np.roll(air,311)
# final mastering of bed level
bed_rms=np.sqrt((bed**2).mean())
bed*= (10**(-34/20))/max(bed_rms,1e-9)   # ~ -34 dBFS RMS (very quiet)
# fade in/out
fi=int(1.5*sr); bed[:fi]*=np.linspace(0,1,fi)[:,None]
fo=int(2.2*sr); bed[-fo:]*=np.linspace(1,0,fo)[:,None]**1.3

def save(name,arr):
    x=np.clip(arr,-1,1); w=wave.open(name,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
save('sfx.wav',sfx); save('bed.wav',bed)
print('sfx peak',np.abs(sfx).max(),'bed rms',np.sqrt((bed**2).mean()))
