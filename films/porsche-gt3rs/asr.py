import sys,json,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',download_root='wh')
for f in sys.argv[1:]:
    seg,_=m.transcribe(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32),language='fr',word_timestamps=True,vad_filter=False,beam_size=3)
    W=[(round(w.start,2),round(w.end,2),w.word) for s in seg for w in s.words]
    json.dump(W,open(f+'.json','w'));print(f,' '.join(f'{a}|{w.strip()}' for a,b,w in W),flush=True)
