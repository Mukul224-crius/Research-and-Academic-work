import json, subprocess, numpy as np, soundfile as sf
meta = json.load(open("a/meta.json"))
LEAD, TAIL, XF, SR = 0.45, 0.45, 0.4, 24000
L = [m["dur"] + LEAD + TAIL for m in meta]
T = [sum(L[j] - XF for j in range(i)) for i in range(len(L))]
total = T[-1] + L[-1]
# audio track
track = np.zeros(int(SR * (total + 1)), dtype=np.float32)
srt, n = [], 0
def ts(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return "%02d:%02d:%06.3f" % (h, m, s)
for i, m in enumerate(meta):
    a, _ = sf.read("a/%02d.wav" % m["slide"], dtype="float32")
    st = int(SR * (T[i] + LEAD)); track[st:st + len(a)] += a
    for c0, c1, txt in m["cues"]:
        n += 1
        srt.append(f"{n}\n{ts(T[i]+LEAD+c0).replace('.',',')} --> {ts(T[i]+LEAD+c1).replace('.',',')}\n{txt}\n")
peak = np.abs(track).max(); track = track / peak * 0.89
sf.write("narration.wav", track[: int(SR * total)], SR)
open("AGERS2026_1571358824_presentation.srt", "w").write("\n".join(srt))
# video
inp, fc = [], []
for i, m in enumerate(meta):
    inp += ["-loop", "1", "-framerate", "15", "-t", "%.3f" % L[i], "-i", "hd/s-%02d.png" % m["slide"]]
    fc.append(f"[{i}:v]scale=1920:1080,setsar=1,format=yuv420p[v{i}]")
prev = "v0"
for i in range(1, len(meta)):
    out = f"x{i}"
    fc.append(f"[{prev}][v{i}]xfade=transition=fade:duration={XF}:offset={T[i]:.3f}[{out}]"); prev = out
fc.append(f"[{prev}]fade=t=in:st=0:d=0.6,fade=t=out:st={total-0.8:.3f}:d=0.8[vout]")
cmd = ["ffmpeg", "-y", "-loglevel", "error"] + inp + ["-i", "narration.wav", "-i", "AGERS2026_1571358824_presentation.srt",
       "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", f"{len(meta)}:a", "-map", f"{len(meta)+1}:s",
       "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-tune", "stillimage", "-r", "15", "-g", "150", "-x264-params", "keyint=150:min-keyint=15",
       "-c:a", "aac", "-b:a", "96k", "-ac", "1", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng",
       "-movflags", "+faststart", "-t", "%.3f" % total, "AGERS2026_1571358824_presentation.mp4"]
subprocess.run(cmd, check=True)
print("total %.1f s" % total)
