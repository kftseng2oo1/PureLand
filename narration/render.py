"""用 edge-tts 把 lines.json 的每一句旁白錄成 曉臻、曉雨 兩種台灣腔聲音（只重錄有變動的句子）。"""
import asyncio, hashlib, json, os
import edge_tts

VOICES = {"hsiaochen": "zh-TW-HsiaoChenNeural", "hsiaoyu": "zh-TW-HsiaoYuNeural"}
HERE = os.path.dirname(os.path.abspath(__file__))
lines = json.load(open(os.path.join(HERE, "lines.json"), encoding="utf-8"))
man_path = os.path.join(HERE, "manifest.json")
manifest = json.load(open(man_path, encoding="utf-8")) if os.path.exists(man_path) else {}

async def render(text, voice, path):
    for attempt in range(4):
        try:
            await edge_tts.Communicate(text, voice, rate="-6%").save(path)
            if os.path.getsize(path) > 1000:
                return
        except Exception as e:
            print("retry", path, e)
        await asyncio.sleep(2 + attempt * 3)
    raise SystemExit(f"failed: {path}")

async def main():
    for key, voice in VOICES.items():
        os.makedirs(os.path.join(HERE, key), exist_ok=True)
        for lid, text in lines.items():
            h = hashlib.sha1((voice + text).encode()).hexdigest()[:12]
            path = os.path.join(HERE, key, lid + ".mp3")
            if manifest.get(f"{key}/{lid}") == h and os.path.exists(path):
                continue
            print("render", key, lid)
            await render(text, voice, path)
            manifest[f"{key}/{lid}"] = h
    for key in VOICES:  # 移除已不存在的句子
        for f in os.listdir(os.path.join(HERE, key)):
            if f.endswith(".mp3") and f[:-4] not in lines:
                os.remove(os.path.join(HERE, key, f)); manifest.pop(f"{key}/{f[:-4]}", None)
    json.dump(manifest, open(man_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)

asyncio.run(main())
