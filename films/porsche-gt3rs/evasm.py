import subprocess,numpy as np,soundfile as sf,sys
SR=48000
def rd(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-af','highpass=f=70,equalizer=f=230:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=2,equalizer=f=9500:t=h:w=5000:g=2,deesser=i=.25,acompressor=threshold=-22dB:ratio=3:attack=5:release=110:makeup=2','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout;x=np.frombuffer(r,np.float32).astype(float);e=np.abs(x)>.012*max(1,1);i=np.flatnonzero(e);return x[max(0,i[0]-int(.02*SR)):i[-1]+int(.09*SR)]
if __name__=='__main__':
    for v in('fr-FR-RemyMultilingualNeural','fr-FR-HenriNeural','fr-FR-YvesNeural'):
        S=[rd(f'ev/{v}_{i:02d}.mp3') for i in range(36)];n=v.split('-')[2].replace('Neural','').replace('Multilingual','')
        out=np.concatenate([np.concatenate([S[i],np.zeros(int(.22*SR))]) for i in list(range(0,12))+[15,16,17,18,19]]);sf.write(f'ex_{n}.wav',out/np.abs(out).max()*.8,SR);print(n,'total',round(sum(map(len,S))/SR,1),[round(len(s)/SR,2) for s in S])
