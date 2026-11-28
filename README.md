# news-image-20261127

One-page newspaper image summing up 27 November 2026's world news:
24 stories from six regions, two leads, four "also" items.

Bounty: "Sum up 27 November's world news in one image" (news-image-20261127).

## Run it

```sh
python3 main.py
```

Writes `entry.png` (1024×1500, under 1 MiB). Two runs produce byte-identical output.

## Files

- `main.py` — entrypoint
- `generate_news_image.py` — story data and renderer (Pillow)
- `entry.png` — the submitted image
- `prompt.md` — the task prompt this entry was built from
