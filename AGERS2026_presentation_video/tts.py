import re, sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
exec(open("script.py").read())
SPEED = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
k = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
SR = 24000
def sil(t): return np.zeros(int(SR * t), dtype=np.float32)
meta = []
for i, txt in enumerate(S, 1):
    parts, cues, t = [], [], 0.0
    for pi, para in enumerate(txt.split("\n")):
        sents = re.split(r"(?<=[.?!:])\s+(?=[A-Z])", para.strip())
        for s in sents:
            a, sr = k.create(s, voice="am_michael", speed=SPEED, lang="en-us")
            a = a.astype(np.float32)
            cues.append([t, t + len(a) / SR, s.replace("U-MAP", "UMAP").replace("U-T-M", "UTM").replace("D-L-R", "DLR")])
            parts += [a, sil(0.28)]; t += len(a) / SR + 0.28
        parts.append(sil(0.35)); t += 0.35
    audio = np.concatenate(parts)
    sf.write(f"a/{i:02d}.wav", audio, SR)
    meta.append({"slide": i, "dur": len(audio) / SR, "cues": cues})
    print(i, round(len(audio) / SR, 1), flush=True)
json.dump(meta, open("a/meta.json", "w"))
print("TOTAL", round(sum(m["dur"] for m in meta), 1))
