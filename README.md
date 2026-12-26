# Mei's Last.fm Discord Widget

A custom Discord profile widget that displays Mei's live Last.fm activity and
listening statistics. It is configured for the Last.fm account
[`starbunmei`](https://www.last.fm/user/starbunmei) and updates automatically
with GitHub Actions.

Based on
[`pyxfluff/discord-lastfm-widget`](https://github.com/pyxfluff/discord-lastfm-widget).

## What it can display

- The song currently playing, including its artist and album
- The latest completed scrobble and its timestamp
- Total and recent scrobbles
- Unique tracks, albums, and artists
- Loved tracks
- All-time top track, album, and artist
- Account creation date and average daily scrobbles
- Last.fm username, display name, and profile image


| Nothing playing | Song playing |
|:------:|:-----:|
| <img width="669" height="582" alt="Before" src="https://github.com/user-attachments/assets/c32d14b1-7383-4a4e-a31a-b76841d9bba9" /> | <img width="675" height="578" alt="After" src="https://github.com/user-attachments/assets/670dee52-b845-42ba-b1e5-266d0c0b472c" /> |

## Configured accounts

| Setting | Value |
| --- | --- |
| Last.fm username | `starbunmei` |
| Discord user ID | `631934296281841684` |
| Discord application ID | `xxxxxxxxxxxxxxxxxx` |
| Timezone used for dates | `Europe/Helsinki` |

These values are set near the top of `refresh.py`. They may also be overridden
with the optional environment variables `LASTFM_USERNAME`, `DISCORD_USER_ID`,
and `DISCORD_APP_ID`.

## Discord User Data fields

Create a matching User Data field in the Discord Developer Portal for every
value that you want to place on the widget. Field names are case-sensitive and
must match the names below exactly.

| Data field | Value type | Example output | Description |
| --- | --- | --- | --- |
| `header_1` | Text | `Mei` | Last.fm real name, or `Mei` when none is set |
| `header_2` | Text | `@starbunmei` | Last.fm username with `@` added |
| `scrobbles_all_time` | Text | `10696` | Total completed scrobbles |
| `scrobbles_recently` | Text | `487` | Scrobbles completed during the last 30 days |
| `tracks` | Text | `3031` | Number of unique tracks in the library |
| `albums` | Text | `932` | Number of unique albums in the library |
| `artists` | Text | `533` | Number of unique artists in the library |
| `loved_tracks` | Number | `61` | Number of loved tracks |
| `latest_scrobble` | Text | `Scared of the Dark - Em Beihold` | Latest completed scrobble, formatted as track and artist |
| `latest_scrobble_time` | Text | `21.July.2026 at 04:15` | Time of the latest completed scrobble in Helsinki time |
| `now_playing` | Text | `Scared of the Dark` | Current track, or `Nothing playing` |
| `now_playing_artist` | Text | `Em Beihold` | Current artist, or `No artist` |
| `now_playing_album` | Text | `Egg in the Backseat` | Current album, or `No album` |
| `top_track_all_time` | Text | `Em Beihold - Scared of the Dark` | Most-scrobbled track overall |
| `top_album_all_time` | Text | `Em Beihold - Egg in the Backseat` | Most-scrobbled album overall |
| `top_artist_all_time` | Text | `Em Beihold` | Most-scrobbled artist overall |
| `member_since` | Text | `21.July.2026` | Date the Last.fm account was created |
| `scrobbling_since` | Text | `scrobbling since 21 July 2026` | Ready-made account-age sentence |
| `average_scrobbles_daily` | Text | `17.0 per day` | Total scrobbles divided by account age in days |
| `profile_picture_url` | Image | Last.fm avatar URL | Last.fm profile image, when the API provides one |

`latest_scrobble` is formatted as `Track - Artist` by the current script. The
all-time track and album fields are formatted as `Artist - Track/Album` to
match the profile-card layout.

You only need to create the fields that the widget actually uses. Unused
values can remain available in the script for future layouts.

## Suggested profile-card layout

### Header

- Name: `header_2`
- Description: `scrobbling_since`
- Image: a custom Mei image or `profile_picture_url`

### Statistics

| Main value | Static description |
| --- | --- |
| `scrobbles_all_time` | Scrobbles |
| `artists` | Artists |
| `loved_tracks` | Loved Tracks |

### All-time favourites

| Main value | Static description |
| --- | --- |
| `top_track_all_time` | Top Track |
| `top_album_all_time` | Top Album |
| `top_artist_all_time` | Top Artist |

### Listening activity

| Main value | Static description |
| --- | --- |
| `now_playing` | Listening now |
| `latest_scrobble` | Latest scrobble |
| `latest_scrobble_time` | Last played |

## Discord preview and fallbacks

The Developer Portal preview does not reliably load Mei's live User Data.
Without a fallback, a correctly configured field may appear as an empty purple
pill in the editor.

Fallbacks are optional. They provide example text in the editor and prevent a
blank element when live data is temporarily unavailable. The real widget on
Discord uses the values sent by `refresh.py`.

## GitHub secrets

Open **Repository → Settings → Secrets and variables → Actions** and create:

| Secret | Required | Description |
| --- | --- | --- |
| `LASTFM_API_KEY` | Yes | API key created at <https://www.last.fm/api/account/create> |
| `DISCORD_BOT_TOKEN` | Yes | Bot token belonging to the Discord application |
| `DISCORD_APP_ID` | Only for older workflow versions | Application ID `xxxxxxxxxxxxxxxxxx` |

Never add an API key, bot token, or other secret directly to a repository file.

## Automatic updates

The workflow must be located at:

```text
.github/workflows/update-widget.yml
```

For updates approximately every five minutes, its trigger should contain:

```yaml
on:
  schedule:
    - cron: "*/5 * * * *"
  workflow_dispatch:
```

GitHub's schedule is not exact, so an update may occasionally start several
minutes late. Discord may also briefly cache an older widget value. Five
minutes is GitHub Actions' shortest supported scheduled interval.

To update immediately, open **Actions → Update Mei's Last.fm widget → Run
workflow**.

## Setup checklist

1. Upload the project files to the repository.
2. Ensure `update-widget.yml` is inside `.github/workflows`.
3. Add the required GitHub secrets.
4. Create the desired User Data fields in the Discord Developer Portal.
5. Add those fields to the widget layout and publish the changes.
6. Run the workflow manually once.
7. Confirm that the run finishes with a green tick.
8. View the widget from another Discord account to check the live result.

## New Last.fm accounts

Recent scrobbles and the total play count usually appear before Last.fm has
generated the account's overall charts. On a new account, the all-time top
track, album, and artist may temporarily display `No track yet`, `No album
yet`, or `No artist yet`.

Wait until the charts appear on the Last.fm website, then run the workflow
again. Empty fields in the Developer Portal alone do not prove that the live
data is missing; check the actual Discord profile as well.

## Troubleshooting

### The Action ends with exit code 1

Open the failed run and expand **Update Discord widget**. The useful error is
shown above the final `Process completed with exit code 1` line.

### The Discord URL contains `applications//`

The application ID is empty. Add the `DISCORD_APP_ID` repository secret with
the value `xxxxxxxxxxxxxxxxxx`, or use the current `refresh.py`, which includes
that ID as its default.

### A field is blank

- Check that the Action completed successfully.
- Check spelling and capitalisation of the Discord Data Field.
- Confirm that its Value Type matches the table above.
- Remember that the Developer Portal preview may require a fallback.
- Close and reopen the Discord profile to refresh cached widget data.

### The current song is old

The updater polls Last.fm; Last.fm does not trigger the workflow after every
song. GitHub may also delay scheduled runs, so `now_playing` is approximate
rather than instant.

## Running locally

Use Python 3.13 or newer:

```bash
pip install .
export LASTFM_API_KEY="your-key"
export DISCORD_BOT_TOKEN="your-token"
python refresh.py
```

The local process performs one update and then exits.

## Credits

Original project by [@pyxfluff](https://pyxfluff.dev). Customised for Mei.
