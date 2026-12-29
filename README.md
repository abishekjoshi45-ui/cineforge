# CineForge — 3D Animation Skills for Claude Code & Codex

Open-source Agent Skills for cinematic 3D animation, storyboards, camera movement and local video preview rendering with Python and FFmpeg.

**v0.1.0 development preview** · MIT license · Local execution · No API key required for bundled demos

Turn a story or scene concept into a timecoded storyboard and a local 3D animation preview. The first release provides actual perspective-projected geometry, a moving camera, and media export checks.

## Real rendered example

[![Rendered low-poly 3D traveler crossing a wooden bridge with mountains in the background](examples/bridge-preview.png)](examples/bridge-preview.mp4)

[Watch or download the MP4 example](examples/bridge-preview.mp4). Generated from the included scripts and scene manifest; not an externally generated mockup. The example is silent and original.

## Included AI agent skills

| Skill | Current capability |
|---|---|
| [`cinematic-3d`](skills/cinematic-3d/SKILL.md) | Render an original low-poly bridge scene with a moving camera and geometric character. |
| [`storyboard-planner`](skills/storyboard-planner/SKILL.md) | Validate shot timing, cast identity and scene descriptions. |
| [`render-quality-check`](skills/render-quality-check/SKILL.md) | Inspect export duration, resolution, frame rate, codec and audio presence. |

## Install for Claude Code or Codex

Prerequisites: Python 3.10+ and FFmpeg with H.264 encoding. Use a local Python virtual environment. Install dependencies from `requirements.txt`.

After this repository is published:

```sh
git clone https://github.com/abishekjoshi45-ui/cineforge.git
cd cineforge
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

From the cloned repository, install the complete skills into an existing project (choose one or both commands):

```sh
python scripts/install.py --agent claude --project /path/to/your/project
python scripts/install.py --agent codex --project /path/to/your/project
```

Or use `--scope user` for user-level installation. Review [compatibility](docs/compatibility.md) before use. The installer refuses to overwrite skills already present. Start a new agent session and ask it to use the relevant skill by name.

## Run the local example

```sh
python skills/cinematic-3d/scripts/render.py skills/cinematic-3d/assets/bridge.json output/bridge.mp4
python skills/storyboard-planner/scripts/validate.py skills/storyboard-planner/assets/storyboard.json
python skills/render-quality-check/scripts/check.py output/bridge.mp4 --width 360 --height 640 --fps 24 --duration 5
```

These are executable tools; the JSON inputs can be edited directly. See each skill for input format, prerequisites and limitations. Always choose new output paths.

## Tests

```sh
python -m unittest discover -s tests -v
```

See [benchmark notes](benchmarks/README.md) for locally tested cases and the scope of validation. GitHub Actions is configured for regression tests after the repository is published.

## What is not included yet?

The included renderer is a fixed low-poly scene, not a general AI text-to-3D model. Blender integration, realistic characters, automatic lip sync and arbitrary scene generation are not implemented. No live Claude Code or Codex agent test was performed here. Output quality depends on the execution environment and inputs.

## FAQ

**Can I use CineForge without Blender?**

Yes. The included preview renders with Python, Pillow, NumPy and FFmpeg. A full-featured 3D animation production requires additional tools.

**Does CineForge generate a realistic character from audio?**

Not in v0.1. It helps plan audio-led stories, validates storyboards and renders a predefined 3D scene; speech recognition, rigging and lip sync require separate tools.

**Does CineForge work with Claude Code and Codex?**

The repository contains standard SKILL.md directories and local installers for both. Live agent invocation has not been tested in this environment.

## Documentation and contributions

- [Installation and compatibility](docs/compatibility.md)
- [Contribution guide](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Changelog](CHANGELOG.md)
- [License](LICENSE)

Bug reports and reproducible examples are welcome. Please do not commit private media, personal data, credentials or assets you cannot redistribute. This is an independent project, not affiliated with Anthropic or OpenAI.
