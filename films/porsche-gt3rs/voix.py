# narration: slices of the studio take, and where each one lands in the film
import numpy as np,subprocess,soundfile as sf
SRC='cast/user.mp3';SR=48000
A=[ # start, end in the take, film time, tempo
(.04,.91,.40,1),(1.19,3.18,1.85,1),(3.50,6.30,6.55,1),(6.54,7.46,10.55,1),(7.69,8.56,11.75,1),
(8.99,9.59,13.75,1),(9.71,11.74,14.80,1),(11.98,12.58,17.25,1),(12.83,13.83,18.25,1),(13.99,15.58,19.38,1.05),
(15.78,16.69,20.98,1.05),(16.80,17.57,21.90,1.05),(17.75,18.79,22.76,1.05),(18.94,21.23,23.84,1.06),(21.42,22.88,26.06,1.03),
(23.12,23.85,27.56,1),(24.00,24.84,28.38,1),(25.03,25.88,29.42,1),(25.98,26.98,30.36,1),(27.14,29.35,31.46,1.05),
(29.66,30.30,33.68,1),(30.45,31.17,34.40,1),(31.39,32.05,35.24,1),(32.27,33.07,36.05,1),(33.23,34.29,37.10,1),(34.42,35.86,38.36,1),
(36.12,37.14,40.60,1),(37.40,38.38,42.45,1),(38.63,40.02,46.50,1),(40.22,40.95,48.75,1),(41.13,42.35,49.60,1),(42.57,43.82,50.98,1),
(44.04,45.33,52.55,1),(45.47,46.52,54.20,1),(46.81,47.66,56.10,1),(47.79,49.82,57.05,1),(49.91,51.88,59.18,1),
(52.12,53.24,62.75,1),(53.45,56.01,64.35,1),(56.33,57.36,72.35,1),(57.46,58.59,74.35,1)]
def takes():
    pcm=subprocess.run(['ffmpeg','-v','error','-i',SRC,'-af','highpass=f=65,acompressor=threshold=-22dB:ratio=2:attack=8:release=100:makeup=1','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout
    x=np.frombuffer(pcm,np.float32).astype(np.float64);S=sorted(a[0] for a in A);out=[]
    for a,b,t,k in A:
        nx=min([s for s in S if s>a+.01],default=99);nx=max(nx,b+.04);pv=max([c[1] for c in A if c[1]<=a],default=0);p=min(.06,max(.02,(a-pv)/2));e=min(b+.22,(b+nx)/2 if nx<90 else 99);s=x[int((a-p)*SR):int(e*SR)].copy()
        if k!=1:
            s=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'rubberband=tempo={k}:pitchq=quality:formant=preserved','-f','f32le','-'],input=s.astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).astype(np.float64)
        n=int(.02*SR);s[:n]*=np.linspace(0,1,n);n=int(min(.10,max(.02,(e-b)*.9))*SR);s[-n:]*=np.linspace(1,0,n)**1.5;out.append((s,t-p/k))
    return out
if __name__=='__main__':
    T=takes();print('gaps',[(i,round(T[i+1][1]-T[i][1]-len(T[i][0])/SR,2)) for i in range(len(T)-1)])
    v=np.zeros(int(79*SR))
    for s,t in T: i=int(t*SR);g=s*np.clip(.125/np.sqrt((s**2).mean()),.4,6);v[i:i+len(g)]+=g
    print('peak',np.abs(v).max());sf.write('voix_film.wav',v/np.abs(v).max()*.9,SR)
