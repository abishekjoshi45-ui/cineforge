---
name: cinematic-3d
description: >-
  Create a local cinematic 3D previsualization from an original story, scene layout or product shot with actual projected 3D geometry and animated cameras. Use for blocking, low-poly animated previews, camera direction and proof-of-motion before a full Blender production.
---

# Cinematic 3D preview

## Workflow

- Establish aspect ratio, runtime, intended character and environment references. Write a storyboard with continuity and timed camera changes. Preserve originals.
- For the bundled stylized 3D bridge preview, use `assets/bridge.json` and run `python scripts/render.py assets/bridge.json output.mp4`. Run inside this skill directory; install Python dependencies Pillow and NumPy and FFmpeg on the execution host. No model downloads or API keys are required.
- Set width, height, fps, duration, palette and camera path in the JSON. Read `references/scene-format.md` for options. This renderer projects shaded 3D polygons using a moving perspective camera; it is a limited original previsualization scene, not a general text-to-3D model or a physically based renderer.
- Render a short preview, inspect several frames and adjust lighting, framing or movement before delivery. Do not call a preview a photorealistic character animation. For arbitrary scene construction, rigging, cloth, dialogue or realistic facial animation, use a separate installed 3D tool and verify its output; those features are not implemented by this renderer.
- Verify duration and dimensions with ffprobe. Deliver the MP4, manifest and honest limitations. Do not overwrite inputs or add unrequested music.
