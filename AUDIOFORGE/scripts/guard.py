"""PreToolUse hook: block shell commands that could spend money or publish.

Deterministic, no network. Exit code 2 blocks the command and shows the reason to Claude.
"""
import json
import re
import sys

BLOCK = [
    (r"api\.(openai|anthropic|elevenlabs|mistral|cohere|replicate|together)\.(com|io|ai|xyz)", "paid inference API host"),
    (r"(suno|udio|soundverse|mubert|stability)\.(com|ai|io)", "hosted music-generation service"),
    (r"youtube.*(upload|insert)|googleapis\.com/upload", "publishing to YouTube"),
    (r"(distrokid|routenote|once\.app|tunecore|cdbaby|amuse\.io)", "music distributor"),
    (r"omniroute\b.*\b(auto/|combo)", "OmniRoute automatic routing (may fall back to paid tiers)"),
    (r"\b(aws|gcloud|az)\b.*\b(run|create|deploy)\b", "cloud resource creation"),
]


def main():
    try:
        cmd = json.load(sys.stdin).get("tool_input", {}).get("command", "")
    except (json.JSONDecodeError, AttributeError):
        return 0
    for pat, why in BLOCK:
        if re.search(pat, cmd, re.IGNORECASE):
            print(f"AUDIOFORGE guard blocked this command ({why}). R0 rule: no paid services, "
                  f"no publishing without the user's explicit approval in chat.", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
