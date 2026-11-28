# Examples

Small recipes you can run from the repository root after `pip install -e .` and `playwright install chromium`.

| Recipe | What it does |
| --- | --- |
| [scrape_and_summarise.py](recipes/scrape_and_summarise.py) | Open example.com and print the title, first paragraph, and word count. |
| [form_fill.py](recipes/form_fill.py) | Fill the public httpbin form and check that the posted name and email come back. |
| [screenshot_page.py](recipes/screenshot_page.py) | Save a viewport screenshot of example.com. |
| [record_narrated_demo.py](recipes/record_narrated_demo.py) | Record example.com with spotlight, zoom, and cursor, then mux an offline espeak-ng voiceover with `render_demo`. This produced [the demo](../docs/demo/browser-director-demo.mp4). |

```bash
python examples/recipes/scrape_and_summarise.py
python examples/recipes/form_fill.py
python examples/recipes/screenshot_page.py
python examples/recipes/record_narrated_demo.py --out docs/demo
```

`record_narrated_demo.py` needs `ffmpeg`, `ffprobe`, and `espeak-ng` on PATH. It does not call OpenAI or ElevenLabs.

Older, longer walkthroughs are still in this folder: `basic_test.py`, `cinematic_demo.py`, and `cinematic_full_demo.py`.
