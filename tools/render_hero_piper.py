"""Replace Microsoft hero voices with distinct English Piper VCTK profiles."""
import argparse
import hashlib
import json
import wave
from pathlib import Path

import numpy as np
import onnxruntime
from piper_tts import PiperVoice, SynthesisConfig
from piper_tts.config import PiperConfig

FEMALE_SPEAKERS = (
    'p225 p228 p229 p230 p231 p233 p234 p236 p238 p239 p240 p244 p248 p249 p250 '
    'p253 p257 p261 p262 p264 p265 p266 p267 p268 p269 p276 p277 p280 p282 p288 '
    'p293 p294 p295 p297 p299 p300 p301 p303 p305 p306 p307 p308 p310 p312 p313 '
    'p314 p317 p318 p323 p329 p330 p333 p335 p336 p339 p340 p341 p343 p351 p361 p362'
).split()


def encode_pcm(signal):
    peak = float(np.max(np.abs(signal)))
    active = np.flatnonzero(np.abs(signal) > max(.002, peak * .02))
    if not active.size:
        raise ValueError('Synthesis returned silence')
    signal = signal[max(0, active[0] - 180):active[-1] + 181]
    signal *= min(.14 / np.sqrt(np.mean(signal**2)), .92 / np.max(np.abs(signal)))
    return np.rint(np.pad(signal, (440, 650)) * 127 + 128).astype(np.uint8).tobytes()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', type=Path, required=True)
    parser.add_argument('--previous', type=Path, required=True, help='Prior hero voice manifest')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--threads', type=int, default=2)
    args = parser.parse_args()
    rows = json.loads(args.previous.read_text(encoding='utf-8'))
    microsoft = [row for row in rows if row['voice'].casefold().startswith('microsoft ')]
    characters = sorted({row['index'] for row in microsoft})
    assert len(characters) <= len(FEMALE_SPEAKERS)
    assert microsoft and all(row['voice_gender'] == 'female' for row in microsoft)
    config = json.loads(args.model.with_suffix('.onnx.json').read_bytes())
    assert config['audio']['sample_rate'] == 22050
    profiles = {}
    for number, index in enumerate(characters):
        speaker = FEMALE_SPEAKERS[(11 + number * 13) % len(FEMALE_SPEAKERS)]
        pace = .94 + (number * 7 % 15) / 100
        profiles[index] = speaker, pace, SynthesisConfig(
            speaker_id=config['speaker_id_map'][speaker], length_scale=pace, sentence_silence=.13,
            normalize_audio=False,
        )
    options = onnxruntime.SessionOptions()
    options.intra_op_num_threads = args.threads
    options.inter_op_num_threads = 1
    session = onnxruntime.InferenceSession(str(args.model), sess_options=options, providers=['CPUExecutionProvider'])
    voice = PiperVoice(session, PiperConfig.from_dict(config))
    args.output.mkdir(parents=True, exist_ok=True)
    for number, row in enumerate(microsoft, 1):
        speaker, pace, settings = profiles[row['index']]
        signal = np.concatenate([chunk.audio_float_array for chunk in voice.synthesize(row['text'], settings)])
        frames = encode_pcm(signal)
        path = args.output / row['file']
        with wave.open(str(path), 'wb') as clip:
            clip.setparams((1, 1, 22050, 0, 'NONE', 'not compressed'))
            clip.writeframes(frames)
        row.pop('pitch', None)
        row.update(voice=f'Piper VCTK {speaker}', pace=pace, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                   duration_ms=len(frames) * 1000 // 22050)
        if number % 10 == 0:
            print(f'{number}/{len(microsoft)}  {row["hero"]}', flush=True)
    (args.output / 'manifest.json').write_text(json.dumps(rows, indent=2) + '\n', encoding='utf-8')
    print(f'{len(microsoft)} lines across {len(profiles)} distinct cast profiles.', flush=True)


if __name__ == '__main__':
    main()
