"""
Competitor Content Generator
Generates high-end TikTok scripts based on brand vibe analysis.
Works with OpenAI API or falls back to a sophisticated template engine.
"""

import random
import textwrap
from typing import Optional

try:
    from openai import OpenAI

    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from vibe_analyzer import VIBE_PROFILES


# ── TikTok Script Templates (offline fallback) ──────────────────────────────

SCRIPT_TEMPLATES = {
    "Minimalist": [
        {
            "hook": "No logo. No label. Just *this*.",
            "body": "Close-up of hands touching fabric. Slow pan across a single product on marble. "
            "Text overlay fades in: 'The details speak.' Cut to model walking — back to camera, "
            "neutral tones, natural light. No music, just ambient sound.",
            "cta": "Less noise. More substance. Link in bio.",
            "style_notes": "Muted color grade. 4:5 aspect ratio preferred. Use negative space. "
            "Font: thin sans-serif. Tempo: slow, deliberate.",
        },
        {
            "hook": "You don't need more. You need *better*.",
            "body": "Open on an empty room with one perfect object. Camera slowly orbits it. "
            "Cut to a curated wardrobe — 10 items, all perfectly hung. Voiceover whispers "
            "the product story. Close on texture detail — thread count visible.",
            "cta": "Curated, not collected. Shop the edit.",
            "style_notes": "Desaturated tones. Lots of white. Minimal text. "
            "Sound: ASMR-quality ambient. No trending audio.",
        },
        {
            "hook": "The most expensive thing in this video costs nothing.",
            "body": "Show a morning routine — steam rising from a cup, light through linen curtains. "
            "Product appears naturally, not staged. Text: 'Intention > Impulse.' "
            "End on a perfectly organized space.",
            "cta": "Intentional living starts here.",
            "style_notes": "Film grain filter. Earth tones only. 15-second format for maximum replay.",
        },
        {
            "hook": "Everything you see here was chosen. Nothing was settled for.",
            "body": "Open on a flat lay — 3 items, geometric arrangement, shadow play. "
            "Transition to each item in use. No face shown, just hands and silhouettes. "
            "Text fades: 'Edit ruthlessly. Live beautifully.'",
            "cta": "The art of less. Discover.",
            "style_notes": "Black and white option works. Silence between cuts. "
            "Typography: Helvetica Neue Light.",
        },
        {
            "hook": "POV: You stopped buying things and started choosing them.",
            "body": "Montage of 'before' cluttered spaces vs. 'after' curated spaces. "
            "Product appears as the hero piece. Soft piano underneath. "
            "End card: the brand mark, nothing else.",
            "cta": "Choose well. Choose once.",
            "style_notes": "Split screen transitions. Warm minimal palette. 30-second format.",
        },
    ],
    "Avant-Garde": [
        {
            "hook": "Fashion is dead. This is what comes after.",
            "body": "Glitch transition into deconstructed garment on a moving body. "
            "Camera angles: Dutch tilt, extreme close-ups of seams and raw edges. "
            "Industrial soundscape. Text appears backwards, then corrects. "
            "Model moves through brutalist architecture.",
            "cta": "The future isn't pretty. It's necessary.",
            "style_notes": "High contrast. Chromatic aberration. Font: distorted monospace. "
            "Pacing: erratic cuts synced to beat.",
        },
        {
            "hook": "This wasn't designed. It was confronted.",
            "body": "Open on a garment being destroyed — then reverse the footage. "
            "Creation from destruction. Show the design process: sketches, fabric tests, "
            "3AM studio footage. Raw, unpolished. End on the final piece — "
            "it makes sense now.",
            "cta": "Art doesn't explain itself. Neither do we.",
            "style_notes": "Mix film stocks. Include process footage. Sound: "
            "experimental electronic. 45-second narrative format.",
        },
        {
            "hook": "You weren't supposed to understand this. That's the point.",
            "body": "Abstract visuals — ink in water, fabric billowing in wind machine. "
            "Cut to model wearing the piece in an unexpected setting — a parking garage, "
            "a construction site. The juxtaposition IS the message. "
            "Text: 'Context is a cage.'",
            "cta": "Break the frame. Collection live now.",
            "style_notes": "Anamorphic lens. Sound design over music. "
            "Color: push one hue to extreme saturation against monochrome.",
        },
        {
            "hook": "When the algorithm can't categorize you, you've won.",
            "body": "Rapid-fire cuts: 1 second each. A hand. A texture. An eye. Architecture. "
            "The product. A word. A shadow. Then slow — 10 seconds of stillness. "
            "Model stares directly at camera. No smile. Power.",
            "cta": "Undefined. Unfiltered. Ours.",
            "style_notes": "Rhythmic editing. High BPM to sudden silence. "
            "Shoot on film if possible. Grain is your friend.",
        },
        {
            "hook": "This is not content. This is a transmission.",
            "body": "Open on static/noise. Signal emerges — the product, shot like a museum piece. "
            "Voiceover reads a manifesto fragment. Models walk in formation through an empty gallery. "
            "Final shot: garment alone on a plinth, gallery lights.",
            "cta": "Receive the signal. Link in bio.",
            "style_notes": "Art direction > production value. Can be shot on phone if intentional. "
            "Sound: spoken word + drone. Aspect ratio: 1:1 for disruption.",
        },
    ],
    "Heritage Luxe": [
        {
            "hook": "This took 47 years to make. Let me show you why.",
            "body": "Open on artisan hands — aged, skilled, deliberate. Workshop footage: "
            "leather being hand-stitched, metal being polished. Archive photos fade in and out. "
            "Voiceover: the founding story, told in 20 seconds. Close on the finished product "
            "catching light.",
            "cta": "Some things are worth the wait. Discover the Maison.",
            "style_notes": "Warm film grade. 16mm aesthetic. Sound: workshop ambient + "
            "gentle orchestral. Pacing: patient, respectful.",
        },
        {
            "hook": "Your grandfather would recognize this. Your grandchildren will too.",
            "body": "Generational montage: same product across decades. Vintage photos to modern day. "
            "Emphasis on materials that age beautifully — patina, wear patterns that tell stories. "
            "End on current collection with heritage callback.",
            "cta": "Built to outlast trends. Built to outlast everything.",
            "style_notes": "Sepia transitions. Mix archival and contemporary footage. "
            "Typography: classic serif. Sound: timeless, no trending audio.",
        },
        {
            "hook": "In a world of fast, we chose forever.",
            "body": "Side-by-side: mass production vs. hand crafting. Show the difference — "
            "stitching quality, material weight, finishing details. Not preachy, just factual. "
            "Let the craft speak. Close on the maker's mark.",
            "cta": "The difference is in the details you'll never see.",
            "style_notes": "Macro lens for detail shots. Natural lighting. "
            "Sound: ASMR crafting sounds. 30-second format.",
        },
        {
            "hook": "Three generations. One standard. Zero compromise.",
            "body": "Open on a door — the atelier entrance. Walk through: raw materials, "
            "work in progress, finished pieces. Each room is a chapter. "
            "Voiceover from the current creative director — personal, passionate. "
            "End on the flagship interior.",
            "cta": "Enter the Maison. By appointment or by link.",
            "style_notes": "Steadicam one-take feel. Rich, warm tones. "
            "Sound: ambient + subtle strings. Premium production value.",
        },
        {
            "hook": "The stitch count on this is classified. Almost.",
            "body": "Extreme macro: needle piercing leather. Thread tension. The sound of craft. "
            "Pull back slowly to reveal the product. Show it in context — "
            "a boardroom, a first-class cabin, a private study. "
            "Text: 'Handmade. Hand-delivered.'",
            "cta": "Request your consultation. Link in bio.",
            "style_notes": "Cinematic ratio 2.39:1. Shallow depth of field throughout. "
            "Color: deep mahogany and gold. Sound: intimate, luxurious.",
        },
    ],
    "Streetwear Hype": [
        {
            "hook": "This drops in 24 hours and it's NOT restocking.",
            "body": "Fast cuts: the product from every angle. Behind-the-scenes of the design process. "
            "Celebrity/influencer candid wearing it. Countdown timer overlay. "
            "Community shots — real people, real fits. Energy is URGENT.",
            "cta": "Set your alarms. Link in bio. Don't sleep.",
            "style_notes": "Handheld camera. Flash photography aesthetic. "
            "Sound: unreleased track or hard-hitting beat. Fast pacing throughout.",
        },
        {
            "hook": "They said it couldn't be done. So we did it twice.",
            "body": "Open on a sketch — the impossible design. Show the prototype rejections. "
            "The breakthrough moment. First wear test. Crowd reaction at reveal. "
            "The frenzy. Real screenshots of sold-out pages.",
            "cta": "Round two. This Saturday. You know what to do.",
            "style_notes": "Documentary-style. Mix phone footage and professional. "
            "Sound: build-up track. Text: bold, all-caps, animated.",
        },
        {
            "hook": "Fit check but make it a history lesson.",
            "body": "Model puts on each piece — explain the reference, the collab story, "
            "the cultural moment behind it. Quick-cut outfit breakdown. "
            "End with the full fit from three angles. Comments section bait: "
            "'What would you swap?'",
            "cta": "The culture is in the details. Cop or drop?",
            "style_notes": "Vertical full-screen. Good lighting, casual setting. "
            "Sound: trending audio or lo-fi beat. Engagement-optimized.",
        },
        {
            "hook": "POV: You just got early access and nobody knows yet.",
            "body": "Unboxing sequence — tissue paper, stickers, the product reveal moment. "
            "Try-on with genuine reaction. Show details others will miss. "
            "Side-by-side with the inspiration piece. Build the FOMO.",
            "cta": "Early access list is open. 48 hours only.",
            "style_notes": "Authentic, not overproduced. Natural reactions. "
            "Sound: satisfying unboxing ASMR + beat drop on reveal.",
        },
        {
            "hook": "The resale on this is already insane and it hasn't even dropped.",
            "body": "Show market data — real resale predictions, historical collab performance. "
            "The design details that make it a grail. Interview snippet with the designer. "
            "Community hype compilation. End on the drop date, bold.",
            "cta": "Retail or resale. Your call. Saturday 11AM.",
            "style_notes": "Data overlays + street footage. Mix formats. "
            "Sound: trap beat with bass. High energy throughout.",
        },
    ],
    "Quiet Luxury": [
        {
            "hook": "No logo on this. The fabric IS the flex.",
            "body": "Extreme close-up: cashmere fibers, leather grain, silk weave. "
            "Pull back to reveal the piece — simple, perfect. Styled on a person "
            "who looks wealthy but you can't point to why. "
            "Text: 'The label is on the inside. Where it belongs.'",
            "cta": "For those who know. Link in bio.",
            "style_notes": "Soft focus. Muted tones. Natural light only. "
            "Sound: silence or ambient luxury (espresso machine, car door closing). "
            "No trending audio ever.",
        },
        {
            "hook": "The richest person in every room wears this. You just don't notice.",
            "body": "Montage of seemingly ordinary moments — coffee shop, gallery, airport lounge. "
            "The common thread: one perfectly made piece. No flashy styling. "
            "The product elevates without announcing. Close on material detail.",
            "cta": "Invisible quality. Undeniable presence.",
            "style_notes": "Observational camera style. Earth and cream tones. "
            "Sound: ambient, atmospheric. 20-second format for rewatch value.",
        },
        {
            "hook": "I replaced 30 items with 5. Here's the math.",
            "body": "Show the decluttered wardrobe — quality over quantity. "
            "Cost per wear breakdown on screen. Touch and drape demonstrations. "
            "The 5 pieces styled 15 ways. End on satisfaction, not selling.",
            "cta": "Invest in the wardrobe. Not the trend cycle.",
            "style_notes": "Clean, editorial. Soft color grade. "
            "Sound: lo-fi or classical. Text: elegant, informative.",
        },
        {
            "hook": "Price per wear on this is actually $0.43. Let me explain.",
            "body": "Start with the price tag — yes, it's high. Then the math: "
            "durability tests, style longevity analysis, versatility demos. "
            "Show the same piece across 4 seasons. The punchline: cheap is expensive.",
            "cta": "Smart money buys once. Link in bio.",
            "style_notes": "Data visualization on screen. Clean typography. "
            "Sound: calm, confident voiceover. Educational tone.",
        },
        {
            "hook": "Spot the $4,000 outfit in this video. You can't.",
            "body": "Three people in a café. Challenge the viewer. Reveal: it's the one "
            "who looks the most 'normal.' Zoom into details — the stitching, the fit, "
            "the way it falls. Quiet flex decoded. Text: 'Luxury isn't loud.'",
            "cta": "If you know, you know. New collection now live.",
            "style_notes": "Candid, almost documentary. Natural imperfection. "
            "Sound: café ambient. Shot on location, not studio.",
        },
    ],
    "Eco-Conscious": [
        {
            "hook": "This jacket was a plastic bottle 6 months ago.",
            "body": "Transformation journey: ocean plastic to thread to fabric to garment. "
            "Show each stage with satisfying transitions. Real factory footage. "
            "End on the product — beautiful and functional. Text: 'Full circle.'",
            "cta": "Wear the change. Shop regenerative.",
            "style_notes": "Bright, natural color grade. Mix macro and landscape. "
            "Sound: nature ambient + uplifting indie. Hopeful tone, not guilt-driven.",
        },
        {
            "hook": "Fast fashion costs $0. Here's what you're actually paying.",
            "body": "Split screen: fast fashion garment vs. this one. Overlay the true costs — "
            "water usage, carbon, labor conditions. Not preachy — factual with clean graphics. "
            "Show the alternative: transparent pricing, living wages, low impact.",
            "cta": "Know the real price. Choose accordingly.",
            "style_notes": "Infographic style with fashion editorial. "
            "Sound: ambient electronic. Balanced — informative, not judgmental.",
        },
        {
            "hook": "I tracked my shirt from seed to closet. Here's the 9-month journey.",
            "body": "Time-lapse concept: cotton growing, harvesting, spinning, weaving, "
            "cutting, sewing, shipping, unboxing. Each stage in a real location. "
            "Show the people involved — faces, names. Humanize the supply chain.",
            "cta": "Every piece has a story. Read yours on our site.",
            "style_notes": "Documentary warmth. Golden hour lighting. "
            "Sound: world music fusion. Long-form OK — 60 seconds for the story.",
        },
        {
            "hook": "This brand will buy this back from you in 5 years. Here's why.",
            "body": "Explain the circular model — buy, wear, return, recycle. "
            "Show returned items being reborn. Customer testimonials. "
            "The closed loop visualized with clean animation. "
            "End on new product made from old.",
            "cta": "Join the loop. Trade in, level up.",
            "style_notes": "Circular motion in editing. Green and earth tones. "
            "Sound: feel-good, community-driven. Animation for concept explanation.",
        },
        {
            "hook": "My entire outfit is biodegradable. Bury it and watch.",
            "body": "Start with the outfit — looks premium, feels premium. "
            "Then the experiment: time-lapse decomposition vs. synthetic. "
            "Science-backed, visually compelling. The product returns to earth. "
            "Synthetic competitor sits unchanged. Point made.",
            "cta": "Fashion that disappears responsibly. Unlike the other kind.",
            "style_notes": "Science experiment aesthetic. Split screen time-lapse. "
            "Sound: nature ASMR + subtle beat. Shareable, educational.",
        },
    ],
    "Maximalist Glam": [
        {
            "hook": "Too much? Baby, this isn't ENOUGH.",
            "body": "Explosion of color — quick cuts of embellished pieces, jewel-toned fabrics, "
            "gold hardware. Model doing a dramatic reveal sequence. Each piece more extra "
            "than the last. End with the full look — a MOMENT.",
            "cta": "More is more is more. Shop the spectacle.",
            "style_notes": "Saturated, vivid color grade. Flash and sparkle effects. "
            "Sound: dramatic, bass-heavy, or operatic. Fast cuts, high energy.",
        },
        {
            "hook": "I spent 4 hours getting ready and I'd do it again.",
            "body": "Getting-ready montage on steroids: skincare, makeup, hair, outfit selection "
            "(a PROCESS), accessories layered on. Each step more dramatic. "
            "The final mirror moment. Walk out the door like a runway. "
            "Text: 'The preparation IS the destination.'",
            "cta": "Life's too short for boring outfits. New drop.",
            "style_notes": "Glamour lighting. Lots of reflections and mirrors. "
            "Sound: diva anthem or orchestral build. Aspirational and fun.",
        },
        {
            "hook": "POV: You actually dressed for the occasion.",
            "body": "Contrast: everyone in basics, you in THE look. Slow-motion entrance. "
            "Reactions (real or staged). Detail shots: the print, the drape, the shimmer. "
            "Own every room. Text: 'Overdressed is a myth invented by the under-styled.'",
            "cta": "Be the moment. Collection available now.",
            "style_notes": "Cinematic slow-motion. Rich, warm grade. "
            "Sound: orchestral hit on reveal, then upbeat. Confident energy.",
        },
        {
            "hook": "This outfit has more personality than most people I've met.",
            "body": "Outfit breakdown: each piece and its story. The clashing that works. "
            "The pattern mixing. The unexpected accessories. Style it wrong to style it right. "
            "End with three alternative ways to wear the hero piece.",
            "cta": "Personality is the best accessory. Get yours.",
            "style_notes": "Playful editing. Pop of text animations. "
            "Sound: fun, personality-driven track. Conversational tone.",
        },
        {
            "hook": "Quiet luxury could never.",
            "body": "Direct response format: show 'quiet luxury' outfit, then the maximalist answer. "
            "Side by side. Which one turns heads? Which one sparks conversation? "
            "Which one do people remember? Make the case for being SEEN. "
            "End on a group shot — all maximalist, all iconic.",
            "cta": "Be remembered. Never blend in. Shop the collection.",
            "style_notes": "Split screen transitions. Bold text overlays. "
            "Sound: confident, dramatic. Unapologetic tone throughout.",
        },
    ],
    "Tech-Forward": [
        {
            "hook": "This garment has more tech in it than your phone.",
            "body": "X-ray style breakdown: show the technology layers — temperature regulation, "
            "moisture management, embedded sensors. Futuristic visualization overlays. "
            "Transition to real-world use: gym, commute, office — one piece, all contexts. "
            "End on specs overlay like a product launch.",
            "cta": "Wear the future. Pre-order now.",
            "style_notes": "Dark UI aesthetic. Neon accents on dark backgrounds. "
            "Sound: electronic/synth. Tech product launch energy.",
        },
        {
            "hook": "We scanned 10,000 bodies to make this fit you perfectly.",
            "body": "Show the data: body scans, AI pattern generation, custom fit algorithms. "
            "Visualization of how traditional sizing fails. The solution: adaptive design. "
            "Customer try-ons with genuine surprise at the fit. Data-backed satisfaction.",
            "cta": "Your body. Your fit. Algorithmically perfect.",
            "style_notes": "Clean data visualization. Futuristic typography. "
            "Sound: minimal electronic. Mix of tech and human moments.",
        },
        {
            "hook": "This fabric doesn't exist in nature. We built it.",
            "body": "Lab footage: material science in action. Microscope views of engineered fibers. "
            "Stress tests, weather tests, comfort tests. The material doing impossible things. "
            "Then the product — sleek, wearable, everyday. Science meets style.",
            "cta": "Engineered. Not manufactured. Explore the lab.",
            "style_notes": "Lab/clinical aesthetic. Blue-white lighting. "
            "Sound: ambient electronic + lab sounds. Educational but aspirational.",
        },
        {
            "hook": "POV: Your jacket just told your thermostat you're coming home.",
            "body": "Connected lifestyle showcase: the garment as part of the ecosystem. "
            "Tap to pay, climate adapt, health monitor. A day in the life of wearing the future. "
            "Seamless transitions between contexts. The garment is the quiet hero.",
            "cta": "Connected clothing. Disconnected from the ordinary.",
            "style_notes": "Smooth, seamless transitions. UI overlays on real footage. "
            "Sound: lo-fi electronic. Lifestyle-focused, tech-ambient.",
        },
        {
            "hook": "We trained an AI on 100 years of fashion. It designed this.",
            "body": "Show the AI process: input archive images, pattern generation, "
            "human designer curation. The collaboration between human taste and machine precision. "
            "The output: something no human or machine would make alone. "
            "Model wears it — the future looks good.",
            "cta": "Human + Machine. The new creative. Shop AI Collection.",
            "style_notes": "Generative art aesthetic. Blend digital and physical footage. "
            "Sound: Blade Runner-esque synth. Cerebral and cool.",
        },
    ],
}


def generate_scripts_offline(
    primary_vibe: str,
    secondary_vibe: str = None,
    brand_name: str = "the brand",
    num_scripts: int = 5,
) -> list[dict]:
    """Generate TikTok scripts using the template engine (no API needed)."""
    primary_templates = SCRIPT_TEMPLATES.get(primary_vibe, SCRIPT_TEMPLATES["Minimalist"])
    scripts = list(primary_templates)  # copy

    # If we have a secondary vibe, blend in one script from it
    if secondary_vibe and secondary_vibe in SCRIPT_TEMPLATES:
        secondary_templates = SCRIPT_TEMPLATES[secondary_vibe]
        if secondary_templates:
            blend_script = random.choice(secondary_templates).copy()
            blend_script["style_notes"] += f" | BLEND: Infuse {primary_vibe} sensibility into {secondary_vibe} format."
            if len(scripts) > 4:
                scripts[4] = blend_script
            else:
                scripts.append(blend_script)

    # Add metadata
    for i, script in enumerate(scripts[:num_scripts]):
        script["script_number"] = i + 1
        script["target_vibe"] = primary_vibe
        script["brand"] = brand_name
        profile = VIBE_PROFILES.get(primary_vibe, {})
        script["color_palette"] = profile.get("color_palette", [])
        script["brand_tone"] = profile.get("tone", "")

    return scripts[:num_scripts]


def generate_scripts_ai(
    primary_vibe: str,
    secondary_vibe: str = None,
    brand_name: str = "the brand",
    api_key: str = "",
    num_scripts: int = 5,
    custom_direction: str = "",
) -> list[dict]:
    """Generate TikTok scripts using OpenAI API for truly custom content."""
    if not OPENAI_AVAILABLE or not api_key:
        return generate_scripts_offline(primary_vibe, secondary_vibe, brand_name, num_scripts)

    client = OpenAI(api_key=api_key)
    profile = VIBE_PROFILES.get(primary_vibe, VIBE_PROFILES["Minimalist"])

    system_prompt = textwrap.dedent(f"""\
        You are an elite creative director at a top-tier fashion/luxury marketing agency.
        You specialize in TikTok content that goes viral in high-end markets.

        Brand: {brand_name}
        Primary Vibe: {primary_vibe} — {profile['description']}
        Brand Tone: {profile['tone']}
        {"Secondary Influence: " + secondary_vibe if secondary_vibe else ""}
        {"Creative Direction: " + custom_direction if custom_direction else ""}

        Generate exactly {num_scripts} TikTok scripts. Each script must include:
        1. hook — The first 2 seconds. Must stop the scroll. Punchy, provocative, or intriguing.
        2. body — The visual and narrative breakdown. 15-45 seconds of content described shot by shot.
        3. cta — Call to action. On-brand, compelling, not generic.
        4. style_notes — Production direction: color grade, sound design, pacing, camera work.

        Rules:
        - Never be generic. Every script should feel like it could only come from THIS brand.
        - Mix formats: some educational, some emotional, some trend-jacking, some pure aesthetic.
        - Include at least one script that could work as a series.
        - Sound strategy matters — specify trending audio vs original score vs ASMR vs silence.
        - Think about the comment section — what will people say? Engineer engagement.

        Return as a JSON array of objects with keys: hook, body, cta, style_notes
    """)

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": f"Generate {num_scripts} premium TikTok scripts for {brand_name} with a {primary_vibe} vibe.",
                },
            ],
            temperature=0.9,
            response_format={"type": "json_object"},
        )

        import json

        content = response.choices[0].message.content
        parsed = json.loads(content)

        # Handle various response shapes
        if isinstance(parsed, list):
            scripts = parsed
        elif "scripts" in parsed:
            scripts = parsed["scripts"]
        else:
            scripts = [parsed]

        # Enrich with metadata
        for i, script in enumerate(scripts[:num_scripts]):
            script["script_number"] = i + 1
            script["target_vibe"] = primary_vibe
            script["brand"] = brand_name
            script["color_palette"] = profile.get("color_palette", [])
            script["brand_tone"] = profile.get("tone", "")
            script["ai_generated"] = True

        return scripts[:num_scripts]

    except Exception as e:
        print(f"AI generation failed ({e}), falling back to templates.")
        return generate_scripts_offline(primary_vibe, secondary_vibe, brand_name, num_scripts)


def format_script_display(script: dict) -> str:
    """Format a single script for clean display."""
    divider = "─" * 60
    return textwrap.dedent(f"""\
        {divider}
        SCRIPT #{script.get('script_number', '?')}  |  Vibe: {script.get('target_vibe', 'N/A')}  |  Brand: {script.get('brand', 'N/A')}
        {divider}

        🎣 HOOK (First 2 seconds):
        {script.get('hook', '')}

        🎬 BODY (Main content):
        {script.get('body', '')}

        📢 CTA (Call to Action):
        {script.get('cta', '')}

        🎨 STYLE & PRODUCTION NOTES:
        {script.get('style_notes', '')}

        🎨 Color Palette: {' '.join(script.get('color_palette', []))}
        💬 Brand Tone: {script.get('brand_tone', '')}
    """)


if __name__ == "__main__":
    scripts = generate_scripts_offline("Quiet Luxury", "Minimalist", "Loro Piana")
    for s in scripts:
        print(format_script_display(s))
