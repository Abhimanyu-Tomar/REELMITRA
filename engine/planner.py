"""Plan a reel for any creator: the prompt Chef learned on a real food page, generalised by a
niche pack (engine/niches/*.json) and the creator's own settings and insights."""
from typing import List

from . import chef_agent as chef


def plan_reel(profile: dict, pack: dict, history: List[dict], insights: str = "",
              stills: bool = False) -> "chef.ReelPlan":
    shots = chef.CONFIG["shots"]
    seconds = chef.CONFIG["video_inputs"]["duration"]
    medium = ("an AI image model (each becomes one still photo that we animate with slow zooms "
              "and pans)" if stills else "an AI text-to-video model")
    style = ("one candid, vertical (9:16) phone photo of the moment, natural light, real textures"
             if stills else
             "real, unedited handheld phone footage (vertical 9:16, full frame): natural uneven light, "
             "true-to-life colours, real textures and mess, real-time speed, slight hand shake, the "
             "real ambient sound of the place; hands may appear, no faces")
    done = ", ".join(h.get("title", "") for h in history[-30:]) or "none yet"
    language = profile.get("language", "Hinglish")
    shot_plan = "; ".join(f"shot {i + 1}: {s}" for i, s in enumerate(pack["shot_plan"][:shots]))
    rules = "\n".join(f"- {r}" for r in pack["rules"])
    prompt = f"""You are the content agent for an Instagram creator.
Niche: {pack['label']} ({pack['theme']}). In the creator's words: {profile.get('topic') or '(none)'}.
Language for hooks, captions and voice-over: {language} (Hinglish = Hindi in Latin letters for
text; Devanagari for the voice-over). Audience: Indian Instagram users.

Repeatable series for this niche (pick one that hasn't run in the last two reels):
{chr(10).join('- ' + s for s in pack['series'])}
Already posted (never repeat): {done}

What the analytics say (follow it where it doesn't break the rules):
{insights or '(no data yet: pick broad, highly shareable topics)'}

Rules:
{rules}
- Claims: {pack['claims']}

Fields:
- series: one of the series above.
- dish: the reel's subject in a few words (the dish, look, workout, place, pet moment...).
- cuisine: where it's from or which style it is, as a short name.
- hook_text: 2-6 word on-screen hook for the first 2.5 seconds, in {language} (Latin letters),
  leading with a craving, a problem or a challenge. Examples: {' | '.join(pack['hook_examples'])}.
- look: one line describing the one real, ordinary place where this is filmed, as it really
  looks to someone standing there with a phone. Examples: {' | '.join(pack['look_examples'])}.
  Never use bokeh, fairy lights, Edison bulbs or ad-style lighting.
- accent_color: "#000000".
- next_cuisine: what the next reel will be about, to tease.
- video_prompts: exactly {shots} prompts for {medium}, 60-90 words each, one per
  {seconds}-second shot, all in the same place and light ({shot_plan}). The last shot ends on
  the same framing as the first. Each prompt describes {style}. No text, logos, signs or
  labels anywhere in the frame.
- shot_captions: exactly {shots} on-screen captions (max 40 characters, Latin letters, no
  emoji), one per shot, so viewers can follow along.
- hindi_voiceover: the voice-over in {'English' if language == 'English' else 'Hindi (Devanagari)'},
  energetic and warm like the creator talking to a friend, about {chef.CONFIG['voiceover']['max_words']}
  words, timed to the shots; end with one specific question and "send this to a friend".
  Never ask people to like or follow.
- caption: 2-3 lines with 1-2 emoji in {language}: what it is, one line on why people love it,
  a share line and a specific question. No hashtags.
- mini_recipe: 4-6 short lines viewers can save (steps, products, sets, route, tips...).
- first_comment: an easy either/or question people answer with 1 or 2.
- hashtags: 14-20 without # ({pack['hashtag_strategy']})."""
    return chef.ask_claude(prompt, chef.ReelPlan)
