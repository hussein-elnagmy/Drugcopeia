#!/usr/bin/env python3
"""Translates the monograph bundles into Arabic, per sentence, with the
offline Argos en->ar model. Drug INN names and doses stay in Latin script
(placeholders are swapped back after translation) so scientific terms keep
their English form, per the owner's rule: Arabic for everything, English
embedded for terms with no Arabic translation.

Every output monograph keeps its source block untouched and gains
"translation": {"engine": "argos-en_ar", "reviewed": false} - the owner is
the pharmacist reviewer of record and flips reviewed per batch.

Cache: tools/monographs/ar-cache/<sha1>.txt maps a source sentence to its
translation, so interrupted runs resume for free.

Usage: translate_bundle.py [--file monographs.json|monographs-emc.json] [--max-items N]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parents[1] / "webapp" / "assets"
CACHE = HERE / "ar-cache"
CACHE.mkdir(parents=True, exist_ok=True)

LATIN_KEEP = re.compile(
    r"(\b\d+(?:\.\d+)?\s?(?:mg|mcg|g|ml|mmol|iu|%|units?|micrograms?|nanograms?)\b"
    r"|\b[A-Z][a-z]+(?:in|ol|ide|ine|ate|one|pam|zole|statin|mab|xaban|gliptin)\b)"
)
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")


def protect(text: str):
    slots: list[str] = []

    def repl(m):
        slots.append(m.group(0))
        return f" ZXQ{len(slots)-1}QXZ "

    return LATIN_KEEP.sub(repl, text), slots


def unprotect(text: str, slots: list[str]) -> str:
    for i, s in enumerate(slots):
        text = text.replace(f"ZXQ{i}QXZ", s).replace(f"zxq{i}qxz", s)
    return re.sub(r"\s+([,.;:!?])", r"\1", text).strip()


_translator = None


def translator():
    global _translator
    if _translator is None:
        import argostranslate.translate as tr

        _translator = tr
    return _translator


def translate_sentence(sentence: str) -> str:
    key = hashlib.sha1(sentence.encode("utf-8")).hexdigest()
    path = CACHE / f"{key}.txt"
    if path.exists():
        return path.read_text("utf-8")
    protected, slots = protect(sentence)
    try:
        out = translator().translate(protected, "en", "ar")
    except Exception as e:
        print(f"  translate failed: {e}", file=sys.stderr)
        return sentence
    out = unprotect(out, slots)
    if not re.search(r"[؀-ۿ]", out):  # no Arabic at all -> keep English
        out = sentence
    path.write_text(out, "utf-8")
    return out


def translate_text(text: str) -> str:
    parts = [p.strip() for p in SENT_SPLIT.split(text) if p.strip()]
    return "\n".join(translate_sentence(p) for p in parts)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default="monographs.json")
    ap.add_argument("--max-items", type=int, default=0)
    ap.add_argument("--src-path", default="", help="explicit input bundle path")
    ap.add_argument("--out-path", default="", help="explicit output path")
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--of", type=int, default=1, help="total shards; item i belongs to shard i %% of")
    ap.add_argument("--save-every", type=int, default=1)
    args = ap.parse_args()

    src = Path(args.src_path) if args.src_path else ASSETS / args.file
    out = Path(args.out_path) if args.out_path else ASSETS / args.file.replace(".json", "-ar.json")
    bundle = json.loads(src.read_text("utf-8"))
    done = {}
    if out.exists():
        prev = json.loads(out.read_text("utf-8"))
        done = {it["ingredient" if "ingredient" in it else "names"][0] if isinstance(it.get("names"), list) else str(i): it for i, it in enumerate(prev["items"])}
        # simpler key: names[0] for fda bundle, ingredient for emc
        done = {}
        for it in prev["items"]:
            key = it.get("ingredient") or (it.get("names") or [""])[0]
            done[key] = it

    items = []
    total = len(bundle["items"])
    t0 = time.monotonic()
    for i, it in enumerate(bundle["items"]):
        key = it.get("ingredient") or (it.get("names") or [""])[0]
        if i % args.of != args.shard:
            continue
        if key in done:
            items.append(done[key])
            continue
        new = dict(it)
        new["sections"] = {k: translate_text(v) for k, v in it.get("sections", {}).items()}
        new["translation"] = {
            "engine": "argos-translate en_ar (offline, free)",
            "of": "official source text in this monograph's source block",
            "reviewed": False,
            "reviewer": "pending pharmacist review",
        }
        items.append(new)
        if len(items) % args.save_every == 0:
            rate = (i + 1) / max(time.monotonic() - t0, 1)
            print(f"  …{i+1}/{total} ({rate:.2f} items/s)")
            _write(out, args.file, items)
        if args.max_items and len(items) >= args.max_items:
            break

    _write(out, args.file, items)
    print(f"wrote {len(items)} items -> {out}")


def _write(out: Path, src_name: str, items: list) -> None:
    out.write_text(
        json.dumps(
            {
                "meta": {
                    "language": "ar",
                    "translated_from": src_name,
                    "note": "ترجمة آلية للنص الرسمي الموثق في كل مونوجراف، قيد مراجعة صيدلي. المصدر الرسمي مذكور مع كل دواء. المصطلحات العلمية التي لا ترجمة لها تُترك بالإنجليزية.",
                },
                "items": items,
            },
            ensure_ascii=False,
        ),
        "utf-8",
    )


if __name__ == "__main__":
    main()
