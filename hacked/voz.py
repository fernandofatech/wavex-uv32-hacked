#!/usr/bin/env python3
"""Portuguese (Brazil) voice pack of the Hacked Edition, for tools/wx.py voice.

The words come from a pluggable text-to-speech backend, one WAV per word in a folder, and `pack` turns the folder
into the image: every clip cut of its silence, made 6000 samples a second and IMA ADPCM (4 bits, low nibble first,
from 0), then indexed as the firmware reads it at VC_INDEX: "UVV1", count, rate, 0; count entries of
key[12] address(u32) samples(u32), sorted by key; the sounds after. Room: 0x1B8000 to 0x1F0000 (224 KB).
Keys: "D0".."D9" digits, "LA".."LZ" letters (NATO alphabet), lower-case words; the firmware spells what it does not find.

Backends (each writes DIR/<key>-s<seed>.wav takes; `check` keeps the best one as DIR/<key>.wav):

  omnivoice  OmniVoice voice cloning on a GPU machine reached over ssh. The published hacked/voz-ptbr.bin is
             Fernando Moretes' (PU2TQF) own voice made this way. Needs the omnivoice Python package, a reference
             recording (reference.wav + reference.txt) and, optionally, a gpu-lease wrapper to share the GPU.
  say        the macOS `say` voices. Opt-in and for PERSONAL USE ONLY: Apple's system voices may not be
             redistributed, so a pack made with them must never be shared or committed.
  (any)      record or synthesize the words yourself: put DIR/<key>.wav files in a folder and run `pack`.

    python3 hacked/voz.py words                               # the keys and what each one says
    python3 hacked/voz.py omnivoice DIR --ssh gpu-box [--ssh next-hop] [--seeds 7,11,23]
    python3 hacked/voz.py say DIR [--voice Luciana]           # personal use only, see above
    uv run --with mlx-whisper python3 hacked/voz.py check DIR # transcribe, keep the best take per key
    python3 hacked/voz.py pack DIR [hacked/voz-ptbr.bin]

Text goes through ptbr-tts' normalizar() first when PTBR_TTS_DIR points at it (numbers, abbreviations).
"""
import argparse, array, difflib, io, json, os, re, shlex, shutil, struct, subprocess, sys, tarfile, tempfile, \
    unicodedata, wave

BASE, TOP, RATE = 0x1B8000, 0x1F0000, 6000
WORDS = {
    **{f'D{d}': w for d, w in enumerate('zero um dois três quatro cinco seis sete oito nove'.split())},
    **dict(zip([f'L{c}' for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'],
               'Alfa Bravo Tchárli Délta Éco Fóquis-tróti Gólf Rotél Índia Júliet Quílo Líma Máique Novémber Óscar Papá '
               'Quebéc Romêo Siérra Tângo Iuniform Víctor Uísqui Écsrei Iênqui Zulu'.split())),
    'ponto': 'ponto', 'canal': 'canal', 'memoria': 'memória', 'zona': 'zona', 'todas': 'todas',
    'vfo': 'vê, éfe, ó', 'auto': 'automático', 'fm': 'éfe ême', 'nfm': 'éfe ême estreito', 'am': 'á ême',
    'usb': 'u ésse bê', 'radio': 'rádio éfe ême', 'varredura': 'varredura',
    'trava': 'teclado travado', 'destrava': 'teclado liberado', 'txno': 'transmissão bloqueada aqui',
    'ocupado': 'canal ocupado', 'msg': 'nova mensagem', 'gpsbusca': 'buscando gê pê ésse', 'tempo': 'tempo esgotado',
    'parado': 'parado', 'nada': 'nenhuma estação', 'pulado': 'canal será pulado', 'semoffset': 'sem deslocamento aqui',
    'satelite': 'Atenção: satélite em dois minutos.', 'bemvindo': 'Bem-vindo,',
    'sos': 'Emergência! Ésse ó ésse ativado. Enviando posição.', 'sosoff': 'Emergência cancelada.',
    'no': 'nenhuma', 'messages': 'mensagem',
    # BAND app, in the order of bands[] (bda = first)
    'bda': 'dois metros', 'bdb': 'setenta centímetros', 'bdc': 'satélite, dois metros',
    'bdd': 'satélite, setenta centímetros', 'bde': 'aviação', 'bdf': 'aviação militar', 'bdg': 'marítimo',
    'bdh': 'pê ême érre', 'bdi': 'éfe érre ésse', 'bdj': 'radiossondas', 'bdk': 'satélite meteorológico',
    'bdl': 'serviço, vê agá éfe', 'bdm': 'serviço, ú, agá, éfe',
}
# other ways a transcription may write a word spelled phonetically above, '|' between them (for `check`)
HEARD = {
    'LC': 'charlie', 'LD': 'delta', 'LE': 'echo|eco', 'LF': 'foxtrot|fox trot', 'LG': 'golf', 'LH': 'hotel', 'LJ': 'juliet',
    'LK': 'kilo|quilo', 'LM': 'mike', 'LN': 'november|novembro', 'LO': 'oscar', 'LP': 'papa', 'LQ': 'quebec',
    'LR': 'romeo|romeu', 'LS': 'sierra', 'LU': 'uniform', 'LV': 'victor', 'LW': 'whiskey|whisky', 'LX': 'xray',
    'LY': 'yankee', 'vfo': 'vfo', 'fm': 'fm', 'nfm': 'fm estreito', 'am': 'am', 'usb': 'usb', 'radio': 'radio fm',
    'gpsbusca': 'buscando gps', 'sos': 'emergencia sos ativado enviando posicao', 'bdb': '70 centimetros|setenta centimetros', 'bdd': 'satelite 70 centimetros', 'bdh': 'pmr', 'bdi': 'frs',
    'bdl': 'servico vhf', 'bdm': 'servico uhf',
}
NUM = 'zero um dois tres quatro cinco seis sete oito nove'.split()

STEP = [7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767]
IDX = [-1, -1, -1, -1, 2, 4, 6, 8]


def spoken(text):
    """The text as it goes to the TTS: ptbr-tts normalizar() if PTBR_TTS_DIR is set."""
    d = os.environ.get('PTBR_TTS_DIR')
    if d:
        sys.path.insert(0, os.path.expanduser(d))
        from normalizar import normalizar   # noqa: E402
        text = normalizar(text)
    return text


def pick_keys(arg):
    keys = arg.split(',') if arg else list(WORDS)
    bad = [k for k in keys if k not in WORDS]
    if bad:
        raise SystemExit(f'unknown keys: {bad}')
    return keys


# ---- backend: macOS say (personal use only) ----------------------------------------------------------------------
def gen_say(a):
    print('NOTE: macOS system voices may not be redistributed. A pack made with `say` is for your own radio only:\n'
          '      do not share it, publish it or commit it.', file=sys.stderr)
    os.makedirs(a.dir, exist_ok=True)
    for k in pick_keys(a.keys):
        aif = os.path.join(a.dir, f'{k}.aiff')
        subprocess.run(['say', '-v', a.voice, '-r', str(a.rate), '-o', aif, spoken(WORDS[k])], check=True)
        subprocess.run(['afconvert', '-f', 'WAVE', '-d', 'LEI16@22050', '-c', '1', aif,
                        os.path.join(a.dir, f'{k}.wav')], check=True)
        os.remove(aif)
    print(f'{a.dir}: personal-use clips written (pack them with `pack`)')


# ---- backend: OmniVoice over ssh -----------------------------------------------------------------------------------
WORKER = r'''
import json, numpy as np, soundfile as sf, torch
from pathlib import Path
from omnivoice.models.omnivoice import OmniVoice
job = json.load(open("job.json")); ref = Path(job["ref"]).expanduser(); out = Path("out"); out.mkdir(exist_ok=True)
m = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cuda", dtype=torch.float16)
ref_txt = (ref / "reference.txt").read_text(encoding="utf-8").strip()
for p in job["clips"]:
    torch.manual_seed(p["seed"])
    with torch.no_grad():
        o = m.generate(text=p["text"], language="pt", ref_audio=str(ref / "reference.wav"), ref_text=ref_txt,
                       num_step=job["steps"], speed=job["speed"])
    sf.write(out / p["file"], np.asarray(o[0], dtype=np.float32), m.sampling_rate, subtype="PCM_16")
    print("ok", p["file"], flush=True)
    torch.cuda.empty_cache()
'''


def remote(hops, cmd):
    """ssh through each hop in turn; the command is quoted once per hop after the first."""
    for h in reversed(hops[1:]):
        cmd = f'ssh {h} {shlex.quote(cmd)}'
    return ['ssh', *shlex.split(hops[0]), cmd]


def gen_omnivoice(a):
    if not a.ssh:
        raise SystemExit('omnivoice: give the GPU machine with --ssh (repeat it for each hop)')
    os.makedirs(a.dir, exist_ok=True)
    seeds = [int(s) for s in a.seeds.split(',')]
    clips = []
    for k in pick_keys(a.keys):
        t = spoken(WORDS[k])
        if t[-1] not in '.!?':
            t = t.rstrip(',') + '.'                 # a closed sentence: short words come out cleaner
        clips += [{'file': f'{k}-s{s}.wav', 'text': t, 'seed': s} for s in seeds
                  if not os.path.exists(os.path.join(a.dir, f'{k}-s{s}.wav'))]
    if not clips:
        print('nothing to generate')
        return
    job = {'ref': a.ref, 'steps': a.steps, 'speed': a.speed, 'clips': clips}
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w') as tf:
        for name, data in (('job.json', json.dumps(job, ensure_ascii=False).encode()), ('worker.py', WORKER.encode())):
            ti = tarfile.TarInfo(name)
            ti.size = len(data)
            tf.addfile(ti, io.BytesIO(data))
    w = a.workdir
    run = f'{a.python} worker.py'
    if a.lease:
        run = f'{a.lease} uv32-voz --timeout {a.wait} -- {run}'
    cmd = (f'rm -rf {w} && mkdir -p {w} && cd {w} && tar xf - && PATH=/usr/lib/wsl/lib:$PATH {run} > log.txt 2>&1;'
           f' r=$?; tail -3 log.txt >&2; mkdir -p out; tar cf - -C out . ; cd; rm -rf {w}; exit $r')
    print(f'{len(clips)} clips to generate on {a.ssh[-1]} (waits for the GPU lease if busy)', file=sys.stderr)
    p = subprocess.run(remote(a.ssh, cmd), input=buf.getvalue(), stdout=subprocess.PIPE)
    got = 0
    if p.stdout:
        with tarfile.open(fileobj=io.BytesIO(p.stdout)) as tf:
            for m in tf.getmembers():
                if m.isfile() and m.name.endswith('.wav'):
                    with open(os.path.join(a.dir, os.path.basename(m.name)), 'wb') as f:
                        f.write(tf.extractfile(m).read())
                    got += 1
    print(f'{got} clips received in {a.dir}')
    if p.returncode:
        raise SystemExit(f'remote run failed ({p.returncode}; 75 = GPU lease timed out)')


# ---- reading and checking clips ------------------------------------------------------------------------------------
def load(path, rate):
    """Any WAV, as mono 16-bit samples at `rate`, through ffmpeg (or afconvert on a Mac)."""
    if shutil.which('ffmpeg'):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(rate), '-f', 's16le', '-'],
                             check=True, stdout=subprocess.PIPE).stdout
        s = array.array('h')
        s.frombytes(raw[:len(raw) & ~1])
        return s
    with tempfile.TemporaryDirectory() as d:
        o = os.path.join(d, 'a.wav')
        subprocess.run(['afconvert', '-f', 'WAVE', '-d', f'LEI16@{rate}', '-c', '1', path, o], check=True)
        with wave.open(o) as w:
            return array.array('h', w.readframes(w.getnframes()))


def trim(s):
    """Cut the silence at both ends, keeping a short lead-in and tail."""
    gate = max(300, max(abs(x) for x in s) // 25)
    a = next((i for i, x in enumerate(s) if abs(x) > gate), 0)
    b = len(s) - next((i for i, x in enumerate(reversed(s)) if abs(x) > gate), 0)
    return s[max(0, a - RATE // 75):min(len(s), b + RATE // 25)]


def plain(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = re.sub(r'\d', lambda m: f' {NUM[int(m.group())]} ', s)
    return re.sub(r'[^a-z]', '', s)


def score(k, heard):
    h = plain(heard)
    forms = [WORDS[k]] + [f for f in HEARD.get(k, '').split('|') if f]
    return max(difflib.SequenceMatcher(None, plain(f), h).ratio() for f in forms)


def on_radio(s):
    """The samples as the radio plays them: trimmed, levelled, IMA ADPCM and back, at RATE."""
    s = trim(s)
    g = 29000 / max(1, max(abs(x) for x in s))
    b, n = ima([int(x * g) for x in s])
    pred, idx, out = 0, 0, array.array('h')
    for j in range(n):
        c = (b[j >> 1] >> (4 * (j & 1))) & 15
        st = STEP[idx]
        dq = st >> 3
        if c & 4: dq += st
        if c & 2: dq += st >> 1
        if c & 1: dq += st >> 2
        pred = max(-32768, min(32767, pred - dq if c & 8 else pred + dq))
        idx = max(0, min(88, idx + IDX[c & 7]))
        out.append(pred)
    return out


def check(a):
    """Transcribe every take with Whisper (mlx-whisper) as the radio will play it (6000 a second, ADPCM), keep the best
    per key as DIR/<key>.wav and list the weak ones. Short words alone at this rate are hard even for Whisper."""
    import mlx_whisper   # noqa: E402  (uv run --with mlx-whisper)
    notes_f = os.path.join(a.dir, 'notas.json')
    notes = json.load(open(notes_f)) if os.path.exists(notes_f) else {}
    weak = []
    for k in pick_keys(a.keys):
        takes = sorted(f for f in os.listdir(a.dir) if re.fullmatch(rf'{re.escape(k)}-s\d+\.wav', f))
        if not takes:
            print(f'{k:10} missing')
            weak.append(k)
            continue
        best = None
        for f in takes:
            if f not in notes:
                s = load(os.path.join(a.dir, f), RATE)
                with tempfile.TemporaryDirectory() as d:
                    w = wave.open(os.path.join(d, 'r.wav'), 'wb')
                    w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
                    w.writeframes(on_radio(s).tobytes())
                    w.close()
                    txt = mlx_whisper.transcribe(os.path.join(d, 'r.wav'), path_or_hf_repo=a.model, language='pt')['text']
                notes[f] = {'heard': txt.strip(), 'sec': round(len(trim(s)) / RATE, 2),
                            'peak': max(abs(x) for x in s)}
            n = notes[f]
            n['score'] = round(score(k, n['heard']), 2)
            letters = len(plain(WORDS[k]))          # sane length: 0.045-0.22 s a letter, 0.25 s at least
            n['len_ok'] = max(0.25, letters * 0.045) <= n['sec'] <= max(1.0, letters * 0.22) and n['peak'] > 2000
            r = (n['len_ok'], n['score'], -abs(n['sec'] - letters * 0.09), f)
            best = max(best, r) if best else r
        ok, sc, _, f = best
        shutil.copyfile(os.path.join(a.dir, f), os.path.join(a.dir, f'{k}.wav'))
        flag = '' if ok and sc >= a.limit else '  <-- weak'
        print(f'{k:10} {sc:.2f} {notes[f]["sec"]:5.2f}s {f:16} {notes[f]["heard"]!r}{flag}')
        if flag:
            weak.append(k)
    json.dump(notes, open(notes_f, 'w'), ensure_ascii=False, indent=1)
    print(f'weak: {",".join(weak) or "none"}')
    return 1 if weak else 0


# ---- the image -----------------------------------------------------------------------------------------------------
def ima(samples):
    pred, idx, out = 0, 0, []
    for x in samples:
        step, diff, code = STEP[idx], x - pred, 0
        if diff < 0:
            code, diff = 8, -diff
        dq = step >> 3
        if diff >= step: code |= 4; diff -= step; dq += step
        if diff >= step >> 1: code |= 2; diff -= step >> 1; dq += step >> 1
        if diff >= step >> 2: code |= 1; dq += step >> 2
        pred = max(-32768, min(32767, pred - dq if code & 8 else pred + dq))
        idx = max(0, min(88, idx + IDX[code & 7]))
        out.append(code)
    if len(out) & 1:
        out.append(0)
    return bytes(out[i] | out[i + 1] << 4 for i in range(0, len(out), 2)), len(samples)


def pack_samples(clips):
    """clips: {key: samples at RATE}. Returns the image and the seconds of speech in it."""
    keys = sorted(clips, key=lambda k: k.encode())
    head = 16 + 20 * len(keys)
    data, ents = bytearray(), []
    for k in keys:
        s = trim(clips[k])
        g = 29000 / max(1, max(abs(x) for x in s))
        b, n = ima([int(x * g) for x in s])
        ents.append((k, BASE + head + len(data), n))
        data += b
    img = bytearray(b'UVV1' + struct.pack('<III', len(keys), RATE, 0))
    for k, ad, n in ents:
        img += k.encode().ljust(12, b'\0') + struct.pack('<II', ad, n)
    img += data
    if BASE + len(img) > TOP:
        raise SystemExit(f'voice too big: {len(img)} bytes, room for {TOP - BASE}')
    return bytes(img), sum(n for _, _, n in ents) / RATE


def pack(a):
    missing = [k for k in WORDS if not os.path.exists(os.path.join(a.dir, f'{k}.wav'))]
    if missing:
        raise SystemExit(f'missing clips: {missing} (run check, or put DIR/<key>.wav files)')
    img, sec = pack_samples({k: load(os.path.join(a.dir, f'{k}.wav'), RATE) for k in WORDS})
    open(a.out, 'wb').write(img)
    print(f'{a.out}: {len(WORDS)} words, {sec:.1f} s of speech, {len(img)} bytes '
          f'({100 * len(img) / (TOP - BASE):.0f}% of the room)')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('words', help='list the keys and their text')
    s.set_defaults(fn=lambda a: [print(f'{k:10} {spoken(v)}') for k, v in WORDS.items()] and None)
    s = sub.add_parser('omnivoice', help='OmniVoice voice cloning on a GPU machine over ssh')
    s.add_argument('dir')
    s.add_argument('--ssh', action='append', help='ssh destination (with options); repeat for each hop')
    s.add_argument('--keys', help='only these keys, comma separated')
    s.add_argument('--seeds', default='7,11,23', help='one take per seed (default 7,11,23)')
    s.add_argument('--ref', default='~/podcasts/voice-presets/Fernando', help='folder with reference.wav/.txt')
    s.add_argument('--python', default='~/omni/venv/bin/python', help='Python with omnivoice installed')
    s.add_argument('--lease', default='~/wsl-gpu/gpu-lease', help="GPU lease wrapper ('' for none)")
    s.add_argument('--wait', type=int, default=7200, help='seconds to wait for the GPU lease')
    s.add_argument('--workdir', default='~/uv32-voz', help='scratch folder on the GPU machine')
    s.add_argument('--steps', type=int, default=24)
    s.add_argument('--speed', type=float, default=1.05)
    s.set_defaults(fn=gen_omnivoice)
    s = sub.add_parser('say', help='macOS say: PERSONAL USE ONLY, never share the result')
    s.add_argument('dir')
    s.add_argument('--voice', default='Luciana')
    s.add_argument('--rate', type=int, default=215)
    s.add_argument('--keys')
    s.set_defaults(fn=gen_say)
    s = sub.add_parser('check', help='transcribe the takes with mlx-whisper and keep the best per key')
    s.add_argument('dir')
    s.add_argument('--keys')
    s.add_argument('--limit', type=float, default=0.75)
    s.add_argument('--model', default='mlx-community/whisper-large-v3-turbo')
    s.set_defaults(fn=check)
    s = sub.add_parser('pack', help='DIR/<key>.wav -> voice pack image')
    s.add_argument('dir')
    s.add_argument('out', nargs='?', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voz-ptbr.bin'))
    s.set_defaults(fn=pack)
    a = ap.parse_args()
    sys.exit(a.fn(a) or 0)


if __name__ == '__main__':
    main()
