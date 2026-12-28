import sys, json, glob
from faster_whisper import WhisperModel
m = WhisperModel('small.en', device='cpu', compute_type='int8')
for f in sorted(glob.glob('au_*.wav')):
    import librosa; a,_=librosa.load(f,sr=16000); segs, _ = m.transcribe(a, word_timestamps=True, vad_filter=False)
    words = [dict(w=w.word.strip(), s=round(w.start, 2), e=round(w.end, 2)) for s in segs for w in s.words]
    json.dump(words, open(f.replace('au_', 'words_').replace('.wav', '.json'), 'w'))
    print(f, len(words), ' '.join(x['w'] for x in words[:12]), flush=True)
