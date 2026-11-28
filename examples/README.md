# Examples

Small recipes you can run from the repository root after `pip install -e .` and `playwright install chromium`.

| Recipe | What it does |
| --- | --- |
| [scrape_and_summarise.py](recipes/scrape_and_summarise.py) | Open example.com and print the title, first paragraph, and word count. |
| [form_fill.py](recipes/form_fill.py) | Fill the public httpbin form and check that the posted name and email come back. |
| [screenshot_page.py](recipes/screenshot_page.py) | Save a viewport screenshot of example.com. |
| [record_narrated_demo.py](recipes/record_narrated_demo.py) | Search Wikipedia for the Model Context Protocol, spotlight the opening paragraph (ring) and an infobox row (focus), zoom without moving the cursor, and mux the voice with `render_demo`. OpenAI `nova` when `OPENAI_API_KEY` is set; espeak-ng otherwise. This produced [the demo](../docs/demo/browser-director-demo.mp4). |

```bash
python examples/recipes/scrape_and_summarise.py
python examples/recipes/form_fill.py
python examples/recipes/screenshot_page.py
python examples/recipes/record_narrated_demo.py --out docs/demo
```

`record_narrated_demo.py` needs `ffmpeg` and `ffprobe`. The OpenAI voice also needs `pip install 'browser-director[video]'` because the script calls the Python method `get_audio_duration` (MCP clients use `media_duration`), plus `OPENAI_API_KEY` in the environment. If that key is unset, the script says so and uses espeak-ng. The committed mp4 was made with OpenAI tts-1-hd, voice `nova`. The gif is a 13.6 second highlight of that take.

Older, longer walkthroughs are still in this folder: `basic_test.py`, `cinematic_demo.py`, and `cinematic_full_demo.py`.
