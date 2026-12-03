# RallyHub

Find tennis, padel and pickleball courts in Austin, compare real prices, see deals, find coaches,
and ask Rally, the AI assistant. RallyHub is a third-party guide: every court links to the club's
own website or booking page.

## Run it on your computer
```
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your-key   # only needed for the Rally assistant
python app.py                        # then open http://localhost:8080
```

## Hosting
`render.yaml` sets the site up on Render. Add `ANTHROPIC_API_KEY` in Render's Environment settings.
