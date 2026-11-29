"""Make one reel for one creator with Chef's tuned pipeline (keyframes → Veo, or photo-motion,
or the creator's own clip), parameterised by their niche pack.

Chef keeps its settings in a module-level CONFIG, so the worker runs one job at a time and
configure() resets CONFIG for each job."""
import copy
import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Tuple

from . import chef_agent as chef
from .planner import plan_reel

HERE = Path(__file__).parent
BASE = copy.deepcopy(chef.CONFIG)
NICHES = {p.stem: json.loads(p.read_text()) for p in (HERE / "niches").glob("*.json")}


def configure(profile: dict, out_dir: Path, history: List[dict]) -> dict:
    pack = NICHES.get(profile.get("niche", "other"), NICHES["other"])
    cfg = copy.deepcopy(BASE)
    cfg.update({"series_name": profile.get("username") or "", "theme": pack["theme"],
                "end_card": f"Comment {pack['keyword_cta']} for more",
                "caption_language": profile.get("language", "Hinglish")})
    cfg["dm"]["recipe_keyword"] = pack["keyword_cta"]
    chef.CONFIG.clear()
    chef.CONFIG.update(cfg)
    out_dir.mkdir(parents=True, exist_ok=True)
    chef.OUTPUT = out_dir
    chef.HISTORY_FILE = out_dir / "history.json"  # for the duplicate check
    chef.HISTORY_FILE.write_text(json.dumps([{"dish": h.get("title", "")} for h in history]))
    return pack


def caption(plan: "chef.ReelPlan", pack: dict) -> str:
    tags = " ".join(f"#{t.lstrip('#')}" for t in plan.hashtags)
    steps = "\n".join(f"• {line}" for line in plan.mini_recipe)
    return (f"{plan.caption}\n\n💾 Save this:\n{steps}\n\n"
            f"📩 Comment \"{pack['keyword_cta']}\" and we'll DM you the details!\n\n"
            f"{chef.CONFIG['ai_disclosure']}\n\n{tags}")


def make_reel(profile: dict, history: List[dict], fmt: str, out_dir: Path,
              insights: str = "") -> Tuple[Path, "chef.ReelPlan", str, "chef.QCResult"]:
    """fmt: 'ai_video' or 'photo_motion'. Returns (video, plan, caption, quality check)."""
    pack = configure(profile, out_dir, history)
    stills = fmt == "photo_motion"
    if stills:
        chef.use_free_format()
    plan = plan_reel(profile, pack, history, insights, stills)
    stamp = f"{datetime.now():%Y%m%d-%H%M%S}"
    render = chef.render_stills if stills else chef.render_video
    raw = render(plan.video_prompts[:chef.CONFIG["shots"]], plan.hook_text, "",
                 out_dir / f"raw-{stamp}.mp4", "black", plan.shot_captions)
    voice_id = chef.voice_for(datetime.now(chef.IST))
    voice = (chef.render_free_voice if stills else chef.render_voice)(
        plan.hindi_voiceover, voice_id, out_dir / f"voice-{stamp}.wav")
    reel = chef.mix_voiceover(raw, voice, out_dir / f"reel-{stamp}.mp4")
    raw.unlink()
    voice.unlink()
    text = caption(plan, pack)
    return reel, plan, text, check(reel, plan, text)


def check(reel: Path, plan, text: str) -> "chef.QCResult":
    try:
        return chef.quality_check(reel, plan, text)
    except Exception as e:  # never post unseen
        return chef.QCResult(passed=False, problems=[f"Quality check couldn't run: {e}"], summary="Not checked.")


def edit_clip(profile: dict, history: List[dict], clip: Path, note: str, out_dir: Path
              ) -> Tuple[Path, "chef.ReelPlan", str, "chef.QCResult"]:
    """The creator's own footage → a finished reel (same steps as Chef's `edit` command)."""
    pack = configure(profile, out_dir, history)
    real = {"_format": "real"}
    chef.CONFIG.update(real)
    # Chef's cmd_edit does download → plan → crop → overlays → voice → QC → approval. Reuse its
    # pieces with a local file and our own caption and approval flow.
    info = chef.probe(clip)
    length = round(min(info["seconds"], chef.CONFIG["edit"]["max_seconds"]), 2)
    n = chef.CONFIG["edit"]["captions"]
    chef.CONFIG.update({"shots": n, "cut_trim_seconds": 0, "reel_seconds": length})
    chef.CONFIG["video_inputs"] = {**chef.CONFIG["video_inputs"], "duration": length / n}
    frames = []
    for i, x in enumerate((0.03, 0.2, 0.4, 0.6, 0.8, 0.97)):
        f = out_dir / f"frame-{i}.jpg"
        chef.ffmpeg("-ss", f"{length * x:.2f}", "-i", str(clip), "-frames:v", "1",
                    "-vf", "scale=540:-2", "-q:v", "3", str(f))
        frames.append(f)
    plan = chef.ask_claude(
        f"""These are frames (in order, across {length:.0f} seconds) from an Instagram creator's OWN
phone video. Niche: {pack['label']} ({pack['theme']}). Creator's note: {note or '(none)'}.
Language: {profile.get('language', 'Hinglish')}. Write the reel's text from what is really in
the frames (never invent). Fields as for a reel: series "Real footage"; dish = subject;
cuisine = place or style; hook_text (2-6 words, {profile.get('language', 'Hinglish')}, Latin
letters; e.g. {' | '.join(pack['hook_examples'])}); look; accent_color "#000000"; next_cuisine;
video_prompts []; shot_captions exactly {n} (one per quarter, max 40 chars); hindi_voiceover
about {int(length * 2.3)} words ending with a question and "send this to a friend";
caption (2-3 lines, emoji, share line, question, no hashtags); mini_recipe 4-6 lines;
first_comment (1-or-2 question); hashtags 14-20 ({pack['hashtag_strategy']}).
Rules: {' '.join(pack['rules'])} Claims: {pack['claims']}""", chef.ReelPlan, frames)
    for f in frames:
        f.unlink()
    stamp = f"{datetime.now():%Y%m%d-%H%M%S}"
    prepped = out_dir / f"prep-{stamp}.mp4"
    audio = [] if info["audio"] else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    chef.ffmpeg("-i", str(clip), *audio, "-t", f"{length}",
                "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-c:a", "aac", "-ar", "48000",
                "-ac", "2", *(["-shortest"] if audio else []), str(prepped))
    raw = chef.cut_reel([prepped], plan.hook_text, "", out_dir / f"raw-{stamp}.mp4", "black", plan.shot_captions)
    voice = chef.render_free_voice(plan.hindi_voiceover, chef.voice_for(datetime.now(chef.IST)),
                                   out_dir / f"voice-{stamp}.wav")
    reel = chef.mix_voiceover(raw, voice, out_dir / f"reel-{stamp}.mp4")
    raw.unlink()
    voice.unlink()
    text = caption(plan, pack)
    return reel, plan, text, check(reel, plan, text)
