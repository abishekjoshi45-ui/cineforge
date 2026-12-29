---
name: storyboard-planner
description: >-
  Plan and validate shot-by-shot cinematic 3D animation, vertical animated shorts, audio-led stories and product animation. Use when a script, narration or character reference needs a timecoded storyboard, consistent cast identifiers, camera motion and render-ready shot specifications.
---

# Storyboard planner

1. Read the script or actual audio transcript. Obtain measured audio duration and word timestamps if supplied; never fabricate alignment. If no audio is available, label timing estimates.
2. Lock character IDs, clothing colors, silhouettes, props, locations and scale. Keep a continuity sheet. Make one new shot only where action, information or emotion changes.
3. Specify the opening and ending camera composition, body poses, lighting, foreground and background. Reserve space for captions and avoid abrupt changes of screen direction.
4. Build a JSON manifest using `assets/storyboard.json`. Use integer seconds or decimals, adjacent shot ranges, and stable character IDs. Run `python scripts/validate.py path/to/storyboard.json` from this skill's directory.
5. Deliver the validated manifest plus shot descriptions. If narration exists, compare the planned end time against the audio. Do not claim lip sync from an estimated transcript.

The validator checks timing and character references, not acting quality or audio sync. The cinematic-3d skill's renderer has a separate scene specification.
