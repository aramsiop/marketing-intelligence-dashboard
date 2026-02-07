"""
Brand Vibe Analyzer
Analyzes a brand's aesthetic identity and classifies it into archetypes.
Uses web scraping + NLP to extract brand signals from public content.
"""

import re
from collections import Counter
from textblob import TextBlob
from bs4 import BeautifulSoup
import requests

# ── Vibe Taxonomy ────────────────────────────────────────────────────────────

VIBE_PROFILES = {
    "Minimalist": {
        "keywords": [
            "clean", "simple", "minimal", "understated", "refined", "essential",
            "pure", "streamlined", "quiet", "curated", "less", "sleek", "calm",
            "neutral", "timeless", "monochrome", "whitespace", "zen", "sparse",
            "functional", "restrained", "elegant", "stripped", "muted", "bare"
        ],
        "sentiment_range": (0.0, 0.3),
        "description": "Clean lines, muted palettes, 'less is more' philosophy. Think Celine, The Row, Aesop.",
        "color_palette": ["#FFFFFF", "#F5F5F5", "#2C2C2C", "#A0A0A0", "#E8E4DE"],
        "tone": "Understated confidence. Whispered luxury.",
    },
    "Avant-Garde": {
        "keywords": [
            "experimental", "bold", "disruptive", "unconventional", "artistic",
            "provocative", "visionary", "deconstructed", "abstract", "radical",
            "boundary", "innovation", "edgy", "progressive", "surreal", "daring",
            "fearless", "cutting-edge", "reimagine", "challenge", "transform",
            "conceptual", "groundbreaking", "futuristic", "raw"
        ],
        "sentiment_range": (-0.2, 0.5),
        "description": "Boundary-pushing, conceptual, fashion-as-art. Think Comme des Garcons, Rick Owens, Maison Margiela.",
        "color_palette": ["#000000", "#1A1A2E", "#E94560", "#0F3460", "#533483"],
        "tone": "Provocative intellect. Controlled chaos.",
    },
    "Heritage Luxe": {
        "keywords": [
            "heritage", "tradition", "craftsmanship", "legacy", "timeless",
            "iconic", "classic", "artisan", "bespoke", "handcrafted", "storied",
            "prestige", "excellence", "maison", "atelier", "savoir-faire",
            "provenance", "authentic", "refined", "established", "signature",
            "distinguished", "ancestral", "renowned", "quality"
        ],
        "sentiment_range": (0.1, 0.6),
        "description": "Rich history, old-money codes, institutional prestige. Think Hermes, Brunello Cucinelli, Rolls-Royce.",
        "color_palette": ["#2E1503", "#C4A35A", "#F7F3E9", "#8B4513", "#1B3A2D"],
        "tone": "Quiet authority. Generational wealth whisper.",
    },
    "Streetwear Hype": {
        "keywords": [
            "drop", "exclusive", "limited", "collab", "hype", "culture", "street",
            "community", "authentic", "underground", "fire", "flex", "drip",
            "sold out", "resale", "sneaker", "grail", "cop", "deadstock",
            "supreme", "rare", "heat", "vibes", "lit", "iconic"
        ],
        "sentiment_range": (0.2, 0.8),
        "description": "Drop culture, scarcity marketing, community-driven. Think Supreme, Off-White, Palace.",
        "color_palette": ["#FF0000", "#000000", "#FFFFFF", "#FF6B35", "#004E89"],
        "tone": "Urgent exclusivity. If you know, you know.",
    },
    "Quiet Luxury": {
        "keywords": [
            "understated", "discreet", "quality", "investment", "subtle",
            "sophisticated", "elevated", "effortless", "logoless", "tasteful",
            "refined", "premium", "curated", "polished", "discerning", "stealth",
            "wealth", "cashmere", "muted", "impeccable", "graceful", "unbranded",
            "insider", "old money", "quiet"
        ],
        "sentiment_range": (0.1, 0.4),
        "description": "Stealth wealth, no visible logos, material quality over branding. Think Loro Piana, Bottega Veneta, Zegna.",
        "color_palette": ["#F5F0EB", "#C9B99A", "#6B5B4E", "#2C2C2C", "#E8DDD3"],
        "tone": "Money talks, wealth whispers.",
    },
    "Eco-Conscious": {
        "keywords": [
            "sustainable", "ethical", "organic", "eco", "green", "responsible",
            "conscious", "recycle", "upcycle", "biodegradable", "carbon",
            "planet", "earth", "natural", "regenerative", "circular", "fair",
            "transparent", "impact", "vegan", "plant-based", "renewable",
            "zero-waste", "compostable", "mindful"
        ],
        "sentiment_range": (0.2, 0.7),
        "description": "Sustainability-first, transparent supply chain, purpose-driven. Think Stella McCartney, Patagonia, Pangaia.",
        "color_palette": ["#4A7C59", "#F4E9CD", "#8FBC8F", "#2E4600", "#E8D5B7"],
        "tone": "Purposeful warmth. Future-forward responsibility.",
    },
    "Maximalist Glam": {
        "keywords": [
            "bold", "glamorous", "opulent", "lavish", "extravagant", "vibrant",
            "colorful", "statement", "dramatic", "luxurious", "ornate", "rich",
            "embellished", "baroque", "dazzling", "magnificent", "flamboyant",
            "excessive", "decadent", "theatrical", "show-stopping", "gold",
            "glitter", "sparkle", "over-the-top"
        ],
        "sentiment_range": (0.3, 0.9),
        "description": "More is more. Bold colors, heavy embellishment, unapologetic excess. Think Versace, Dolce & Gabbana, Gucci.",
        "color_palette": ["#FFD700", "#FF1493", "#8B008B", "#FF4500", "#000000"],
        "tone": "Unapologetic extravagance. Main character energy.",
    },
    "Tech-Forward": {
        "keywords": [
            "innovation", "digital", "smart", "tech", "future", "AI",
            "algorithm", "data", "virtual", "meta", "cyber", "wearable",
            "connected", "platform", "disrupt", "scale", "optimize", "seamless",
            "interface", "experience", "immersive", "augmented", "blockchain",
            "web3", "next-gen"
        ],
        "sentiment_range": (0.1, 0.6),
        "description": "Technology-integrated, digital-native, innovation-led. Think Coperni, RTFKT, Balenciaga (digital era).",
        "color_palette": ["#0D0D0D", "#00FF41", "#7B2FBE", "#00D4FF", "#1A1A2E"],
        "tone": "Silicon meets silk. The future is wearable.",
    },
}


def scrape_brand_text(url: str) -> str:
    """
    Scrape brand-relevant text from a URL.

    Priority order:
      1. Open Graph meta tags (og:title, og:description, og:site_name)
      2. Standard meta tags (description, keywords, title)
      3. Structured product selectors (.product-description, [itemprop], etc.)
      4. Main content areas (main, article, [role=main])
      5. Full visible body text (fallback)
    """
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }
    try:
        resp = requests.get(url, headers=headers, timeout=15, allow_redirects=True)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        parts = []

        # ── 1. Open Graph meta tags ──
        og_fields = ["og:title", "og:description", "og:site_name"]
        for prop in og_fields:
            tag = soup.find("meta", property=prop)
            if tag and tag.get("content"):
                parts.append(tag["content"].strip())

        # ── 2. Standard meta tags ──
        for name in ["description", "keywords"]:
            tag = soup.find("meta", attrs={"name": name})
            if tag and tag.get("content"):
                parts.append(tag["content"].strip())

        title_tag = soup.find("title")
        if title_tag and title_tag.string:
            parts.append(title_tag.string.strip())

        # Twitter card fallback
        for prop in ["twitter:title", "twitter:description"]:
            tag = soup.find("meta", attrs={"name": prop}) or soup.find("meta", property=prop)
            if tag and tag.get("content"):
                parts.append(tag["content"].strip())

        # ── 3. Product / structured content selectors ──
        product_selectors = [
            ".product-description", ".product-detail", ".product-info",
            ".pdp-description", ".product__description", ".product-copy",
            "[itemprop='description']", "[itemprop='name']", "[itemprop='brand']",
            ".brand-story", ".about-brand", ".brand-description",
            ".hero-text", ".hero__text", ".banner-text",
            ".collection-description", ".category-description",
        ]
        for sel in product_selectors:
            for el in soup.select(sel):
                text = el.get_text(separator=" ", strip=True)
                if len(text) > 15:
                    parts.append(text)

        # ── 4. Main content areas ──
        content_tags = soup.select("main, article, [role='main'], .main-content, .page-content")
        for tag in content_tags:
            for junk in tag(["script", "style", "nav", "footer", "noscript", "iframe"]):
                junk.decompose()
            text = tag.get_text(separator=" ", strip=True)
            if len(text) > 50:
                parts.append(text[:5000])

        # ── 5. Full body fallback (only if we got very little above) ──
        if sum(len(p) for p in parts) < 200:
            for junk in soup(["script", "style", "nav", "footer", "header", "noscript", "iframe"]):
                junk.decompose()
            body_text = soup.get_text(separator=" ", strip=True)
            if body_text:
                parts.append(body_text)

        combined = " ".join(parts)
        combined = re.sub(r"\s+", " ", combined).strip()
        return combined[:12000]

    except Exception:
        return ""


def analyze_text_vibes(text: str) -> dict:
    """Score text against each vibe profile."""
    text_lower = text.lower()
    words = re.findall(r"\b[a-z]+\b", text_lower)
    word_freq = Counter(words)

    blob = TextBlob(text)
    sentiment = blob.sentiment.polarity
    subjectivity = blob.sentiment.subjectivity

    scores = {}
    keyword_matches = {}

    for vibe, profile in VIBE_PROFILES.items():
        matched = []
        raw_score = 0

        for kw in profile["keywords"]:
            kw_lower = kw.lower()
            if " " in kw_lower:
                count = text_lower.count(kw_lower)
            else:
                count = word_freq.get(kw_lower, 0)
            if count > 0:
                matched.append(kw)
                raw_score += min(count, 5)  # cap per-keyword to avoid skew

        # Sentiment alignment bonus
        s_min, s_max = profile["sentiment_range"]
        if s_min <= sentiment <= s_max:
            raw_score *= 1.25

        scores[vibe] = round(raw_score, 2)
        keyword_matches[vibe] = matched

    # Normalize to percentages
    total = sum(scores.values()) or 1
    percentages = {v: round((s / total) * 100, 1) for v, s in scores.items()}

    return {
        "scores": scores,
        "percentages": percentages,
        "keyword_matches": keyword_matches,
        "sentiment": round(sentiment, 3),
        "subjectivity": round(subjectivity, 3),
        "word_count": len(words),
    }


def analyze_brand(brand_name: str, url: str = None, custom_text: str = None) -> dict:
    """
    Full brand vibe analysis pipeline.

    Args:
        brand_name: Name of the brand
        url: Optional website URL to scrape
        custom_text: Optional manual text (brand copy, mission statement, etc.)

    Returns:
        Complete vibe analysis dict
    """
    text_sources = []

    if url:
        scraped = scrape_brand_text(url)
        if scraped:
            text_sources.append(scraped)

    if custom_text:
        text_sources.append(custom_text)

    if not text_sources:
        text_sources.append(brand_name)

    combined_text = " ".join(text_sources)
    analysis = analyze_text_vibes(combined_text)

    # Rank vibes
    ranked = sorted(analysis["percentages"].items(), key=lambda x: x[1], reverse=True)
    primary_vibe = ranked[0][0] if ranked else "Minimalist"
    secondary_vibe = ranked[1][0] if len(ranked) > 1 else None

    return {
        "brand_name": brand_name,
        "primary_vibe": primary_vibe,
        "secondary_vibe": secondary_vibe,
        "vibe_profile": VIBE_PROFILES[primary_vibe],
        "rankings": ranked,
        "analysis": analysis,
        "source_text_length": len(combined_text),
    }


if __name__ == "__main__":
    result = analyze_brand(
        "Aesop",
        custom_text=(
            "We pursue the finest plant-based and laboratory-made ingredients. "
            "Our formulations are designed with meticulous attention to detail. "
            "We seek the elegant in the ordinary and deliver simple, pure products."
        ),
    )
    print(f"\nBrand: {result['brand_name']}")
    print(f"Primary Vibe: {result['primary_vibe']}")
    print(f"Secondary Vibe: {result['secondary_vibe']}")
    print(f"\nVibe Rankings:")
    for vibe, score in result["rankings"]:
        bar = "█" * int(score / 2)
        print(f"  {vibe:<20} {score:>5.1f}% {bar}")
