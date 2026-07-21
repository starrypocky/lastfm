# Mei's Last.fm Discord Widget

A Discord profile widget for Mei (`starbunmei`), based on
[pyxfluff/discord-lastfm-widget](https://github.com/pyxfluff/discord-lastfm-widget).
It shows her all-time and recent scrobbles, loved tracks, and library totals.

## Widget labels

Create these dynamic labels in the Discord Developer Portal:

- `profile_picture_url` — image
- `header_1` — text
- `header_2` — text
- `scrobbles_all_time` — text
- `loved_tracks` — number
- `scrobbles_recently` — text
- `tracks` — text
- `artists` — text
- `albums` — text

Suggested visible wording:

- Header: **Mei's listening garden**
- All-time scrobbles: **Scrobbles**
- Recent scrobbles: **Last 30 days**
- Loved tracks: **Loved**
- Library row: **Tracks · Artists · Albums**

Import `widget.json` as the preview data after replacing
`YOUR_DISCORD_APP_ID` with the application ID.

## GitHub setup

Add these repository secrets under **Settings → Secrets and variables →
Actions**:

| Secret | Value |
| --- | --- |
| `LASTFM_API_KEY` | Last.fm API key |
| `DISCORD_BOT_TOKEN` | Bot token belonging to the Discord application |
| `DISCORD_APP_ID` | Discord application ID |

The username (`starbunmei`) and Discord user ID (`631934296281841684`) are
already configured. The workflow updates hourly and can also be run manually
from **Actions → Update Mei's Last.fm widget → Run workflow**.

Never commit API keys or bot tokens to this repository.

## Run locally

Use Python 3.13 or newer:

```bash
pip install .
export LASTFM_API_KEY="..."
export DISCORD_BOT_TOKEN="..."
export DISCORD_APP_ID="..."
python refresh.py
```

## Credits

Original project by [@pyxfluff](https://pyxfluff.dev).
