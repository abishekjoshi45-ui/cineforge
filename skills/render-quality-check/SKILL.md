---
name: render-quality-check
description: >-
  Inspect rendered MP4 animation and short film exports for dimensions, duration, frame rate, codecs and obvious delivery mismatches. Use after rendering or when checking a video export against an agreed production brief.
---

# Render quality check

1. Use `python scripts/check.py video.mp4 --width 1080 --height 1920 --duration 30 --fps 30` with expected values from the brief, not guesses. Omit unknown expectations. Requires ffprobe.
2. Read the JSON result; address any mismatches. The duration tolerance is max(0.1 second, two frames) and frame-rate tolerance 0.05 fps.
3. Decode the video with `ffmpeg -v error -i video.mp4 -f null -` to detect decode errors. Inspect opening, mid, closing and cut frames. Check wardrobe continuity, faces, actions, contrast, caption safe zones and actual audio sync manually.
4. Report technical checks separately from artistic checks. No audio or face verification is implied by metadata inspection.
