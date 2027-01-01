import sys, json, subprocess, numpy as np, soundfile as sf
src_wav, src_json, out_wav, out_json = sys.argv[1:5]
SPEED, GAP = 1.15, 0.14
y, sr = sf.read(src_wav)
if y.ndim > 1: y = y.mean(1)
tm = json.load(open(src_json))
parts, times, t = [], [], 0.0
for a, b, spk, txt in tm:
    seg = y[int(a * sr):int(b * sr)]
    env = np.convolve(np.abs(seg), np.ones(int(sr * 0.02)) / int(sr * 0.02), "same")
    idx = np.nonzero(env > 0.02 * env.max())[0]
    if len(idx): seg = seg[max(0, idx[0] - int(0.03 * sr)): idx[-1] + int(0.08 * sr)]
    d = len(seg) / sr
    times.append([t / SPEED, (t + d) / SPEED, spk, txt]); t += d + GAP * SPEED
    parts += [seg, np.zeros(int(GAP * SPEED * sr))]
sf.write(out_wav + ".tmp.wav", np.concatenate(parts), sr)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out_wav + ".tmp.wav", "-filter:a", f"atempo={SPEED}", out_wav], check=True)
json.dump([[round(a, 3), round(b, 3), s, x] for a, b, s, x in times], open(out_json, "w"), indent=1)
print(round(times[-1][1], 2))
