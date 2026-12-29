"""Original BA-041 mechanical sound design. No recordings, no music or samples.
Run: python foley.py path/to/BA041_foley.wav
"""
import numpy as np
from scipy import signal
from pathlib import Path
import sys,wave
SR=48000
def clock(a):return (a-1)/24
rng=np.random.default_rng(4104663)
N=18*SR
mix=np.zeros((N,2),np.float64)
def span(d):return np.arange(round(d*SR))/SR
def noise(t,lo,hi):
    z=rng.normal(0.,1.,len(t))
    z=signal.sosfilt(signal.butter(3,[lo,hi],btype='bandpass',fs=SR,output="sos"),z)
    return z/(z.std()+1e-9)
def window(t,a,b):
    x=np.clip((t-a)/(b-a),0,1)
    return x*x*(3-2*x)
def lay(t0,source,pan=0.):
    i=round(SR*t0)
    angle=np.broadcast_to((np.clip(pan,-1,1)+1)*np.pi/4,len(source))
    stereo=(source[:,None]*np.stack([np.cos(angle),np.sin(angle)],1))
    mix[max(i,0):min(N,i+len(source))]+=stereo[max(-i,0):min(len(source),N-i)]
def click(when,strength=1,pitch=1.,pan=0.12,soft=1.):
    t=span(.41);z=np.zeros(len(t))
    for h,g,rel in [(122,.45,.037),(271,.35,.027),(537,.24,.076),(1280,.14,.039),(2139,.12,.027),(4187,.17,.011),(6890,.056,.014)]:
        z+=np.cos(2*np.pi*h*pitch*t+rng.uniform(-1,1))*g*np.exp(-t/(soft*rel))
    z+=.43*noise(t,1170,8200)*np.exp(-t/.004)+.31*noise(t,115,1290)*np.exp(-t/.011)
    z*=window(t,0,.00044)*window(t,.41,.33)
    lay(when,strength*z,pan)
def brush(a,b,base=140,level=.06,side=0.):
    t=span(b-a);x=t/(b-a)
    envelope=np.sin(np.pi*x)**2.7
    source=noise(t,base,base*4.7)*.8+noise(t,base*3.1,base*12.6)*(.12+.25*envelope)
    lay(a,source*envelope*level,np.linspace(-side,side,len(t)))
def hinge(start,end,flip):
    t=span(end-start);x=t/(end-start)
    s=30*x*x*(1-x)**2/1.875
    theta=2*np.pi*np.cumsum(57+102*s)/SR
    z=.028*noise(t,223,1260)+.005*noise(t,2360,6030)
    z+=.023*np.sin(theta)+.016*np.sin(theta*3.06)
    z*=1-.22*np.sin(theta*.084)
    lay(start,z*s,flip*np.linspace(-.19,.20,len(t)))
    brush(start-.32,end+.28,70,.062,flip*.41)
    brush(start+.28,end-.02,710,.017,flip*.32)
    for off in [0,.068,.143]:
        click(start+off,.072,1.48,.12,.55)
# Very soft room texture, unrelated channels to give the close-ups depth.
t=span(18)
for side in [-1,1]:
    lay(0,(.0043*noise(t,56,450)+.0011*noise(t,545,3400)),side)
brush(.06,1.89,105,.054,.24)
click(clock(30),.54,1.54,.18,.56)
click(clock(31)+.013,.27,1.29,.12,.58)
brush(clock(32),clock(45),437,.031,.13)
click(clock(44),.47,.86,.22,.77);click(clock(44)+.026,.16,1.57,.13)
hinge(clock(49),clock(117),-1)
click(clock(113),.56,.62,-.24,1.24);click(clock(113)+.031,.18,1.03,-.23)
brush(4.60,5.49,85,.052,-.7)
brush(5.10,6.84,300,.017,.52)
click(clock(164),.26,1.16,-.21)
hinge(clock(165),clock(237),1)
click(clock(235),.79,.75,.1,1.19);click(clock(235)+.022,.22,1.75,0,.52)
brush(9.73,10.28,125,.051,.22)
click(clock(249),.28,1.02);brush(clock(247),clock(273),397,.045,.1)
click(clock(272),.53,1.32,.06,.78)
click(clock(276),.87,.87,.048,1.13)
click(clock(276)+.024,.38,1.38,.1,.63)
click(clock(279)+.009,.19,2.22,0,.41)
# Motor and tread. Angular velocity follows the same acceleration as the rendered wheel.
t=span(6);u=t/(143/24)
s=np.clip(u/.42,0.,1.);speed=3*s*s-2*s**3
vel=speed*6/(143/24)/.79
phase=2*np.pi*np.cumsum(vel/(2*np.pi*.1))/SR
tail=1-window(t,4.62,6.02)
dolly=.49+.51*np.exp(-((t-4.20)/1.46)**2)
roll=(.047*noise(t,73,640)+.018*noise(t,710,4100))*(1+.23*np.sin(56*phase))
fan=.022*noise(t,105,345)+.021*noise(t,1470,2500)
whir=.024*np.sin(56*phase)+.017*np.sin(112*phase+.14*np.sin(phase))+.009*np.sin(225*phase)
lay(12,(roll+fan+whir)*tail*dolly*speed**.76,-.07+.92*window(t,3.45,5.42))
brush(12,14.34,148,.035,.3)
brush(15.5,17.9,82,.112,.87)
brush(16.1,17.78,605,.029,.93)
# Short, quiet studio reflections
dry=mix.copy()
for d,g in [(.014,.092),(.021,.085),(.032,.058),(.041,.047),(.068,.031),(.092,.023),(.13,.015),(.156,.010)]:
    i=int(d*SR);mix[i:]+=dry[:-i,::-1]*g
mix=signal.sosfilt(signal.butter(2,37,'highpass',fs=SR,output='sos'),mix,axis=0)
mix*=np.minimum(window(span(18),0,.13),window(span(18),18,17.79))[:,None]
mix=np.tanh(1.47*mix)
mix*=.84/np.max(abs(mix))
path=Path(sys.argv[1]);path.parent.mkdir(parents=True,exist_ok=True)
pcm=(np.round(mix*(2**23-1))).astype("<i4")
with wave.open(str(path),'wb') as a:
    a.setparams((2,3,SR,N,'NONE','not compressed'))
    a.writeframes(pcm.reshape(-1).view(np.uint8).reshape(-1,4)[:,:3].tobytes())
print("BA-041: stereo PCM / 48000 Hz / 24 bits /",len(pcm),"samples per channel")
print("Peak dBFS %.3f; RMS dBFS %.3f"%(20*np.log10(np.max(abs(mix))),10*np.log10(np.mean(mix**2))))
