# Mei's Last.fm Discord Widget

A custom Discord profile widget that displays Mei's live Last.fm activity and
listening statistics. It is configured for the Last.fm account
[`starbunmei`](https://www.last.fm/user/starbunmei) and updates automatically
approximately every five minutes via Windows Task Scheduler and GitHub Actions.

Based on
[`pyxfluff/discord-lastfm-widget`](https://github.com/pyxfluff/discord-lastfm-widget).

## What it can display

- The song currently playing, including its artist and album
- Listening status, with a heart when nothing is playing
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
| `latest_scrobble` | Text | `Scared of the Dark — Em Beihold` | Latest completed scrobble, formatted as track and artist |
| `latest_scrobble_time` | Text | `21.July.2026 at 04:15` | Time of the latest completed scrobble in Helsinki time |
| `listening_status` | Text | `Listening now` | `Listening now` while actively playing, otherwise `Last scrobbled` |
| `now_playing` | Text | `Scared of the Dark` | Current track, or `Nothing playing ♥` |
| `now_playing_artist` | Text | `Em Beihold` | Current artist, or `No artist` |
| `now_playing_album` | Text | `Egg in the Backseat` | Current album, or `No album` |
| `top_track_all_time` | Text | `Em Beihold - Scared of the Dark` | Most-scrobbled track overall |
| `top_album_all_time` | Text | `Em Beihold - Egg in the Backseat` | Most-scrobbled album overall |
| `top_artist_all_time` | Text | `Em Beihold` | Most-scrobbled artist overall |
| `member_since` | Text | `21.July.2026` | Date the Last.fm account was created |
| `scrobbling_since` | Text | `scrobbling since 21 July 2026` | Ready-made account-age sentence |
| `average_scrobbles_daily` | Text | `17.0 per day` | Total scrobbles divided by account age in days |
| `profile_picture_url` | Image | Last.fm avatar URL | Last.fm profile image, when the API provides one |

`latest_scrobble` is formatted as `Track — Artist` by the current script. The
all-time track and album fields are formatted as `Artist - Track/Album` to
match the profile-card layout.

The script exports 21 User Data fields (including the optional profile image).
Only place the fields you want to display on the widget layout. Keep the
field names and value types consistent with the script.

The current track and latest completed scrobble are separate: a song is only
considered currently playing when Last.fm explicitly marks it as such.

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
| `DISCORD_APP_ID` | Yes, for the current GitHub Actions workflow | Discord application ID `xxxxxxxxxxxxxxxxxx` |

Never add an API key, bot token, or other secret directly to a repository file.

## Automatic updates

Mei's PC triggers the existing GitHub Actions workflow approximately every
five minutes through Windows Task Scheduler and the official GitHub CLI.
The built-in GitHub cron schedule was removed to prevent duplicate runs.

The current workflow is located at:

```text
.github/workflows/main.yml
```

Its trigger is:

```yaml
on:
  workflow_dispatch:
```

Keep `workflow_dispatch:` enabled. It is intentionally empty because the
workflow does not need any inputs. GitHub Actions still checks out the latest
version of `main`, installs the dependencies, runs the updater and sends the
results to Discord using the repository secrets.

### Windows Task Scheduler setup

On Mei's Windows PC, install the official GitHub CLI:

```powershell
winget install --id GitHub.cli --source winget
```

Close PowerShell and open a new window. Sign in to GitHub as `starrypocky`
using the browser authentication flow. Select HTTPS and follow the recommended
credential-helper setup if prompted.

```powershell
gh auth login --hostname github.com --web
gh auth status
```

Test the workflow trigger:

```powershell
gh workflow run main.yml --repo starrypocky/lastfm --ref main
```

Verify a new run appears in the [Actions history](https://github.com/starrypocky/lastfm/actions).
Then register the automatic task from PowerShell (only necessary once):

```powershell
$ghPath = (Get-Command gh.exe -ErrorAction Stop).Source

$action = New-ScheduledTaskAction `
    -Execute $ghPath `
    -Argument "workflow run main.yml --repo starrypocky/lastfm --ref main"

$trigger = New-ScheduledTaskTrigger `
    -Once `
    -At (Get-Date).AddMinutes(5) `
    -RepetitionInterval (New-TimeSpan -Minutes 5)

$principal = New-ScheduledTaskPrincipal `
    -UserId ([System.Security.Principal.WindowsIdentity]::GetCurrent().Name) `
    -LogonType Interactive

$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -MultipleInstances IgnoreNew

Register-ScheduledTask `
    -TaskName "Mei Last.fm Widget" `
    -Action $action `
    -Trigger $trigger `
    -Principal $principal `
    -Settings $settings `
    -Description "Updates Mei's Discord music widget every 5 minutes."
```

If the task already exists, do not register a duplicate. To apply the battery
and missed-run settings to the existing task, use:

```powershell
$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -MultipleInstances IgnoreNew

Set-ScheduledTask -TaskName "Mei Last.fm Widget" -Settings $settings
```

### Checking and running updates

Open Task Scheduler (`taskschd.msc`) and look for **Mei Last.fm Widget** under
Task Scheduler Library. A state of **Ready** means it is enabled and waiting
for its next run. Alternatively, check it from PowerShell:

```powershell
Get-ScheduledTask -TaskName "Mei Last.fm Widget" |
    Select-Object TaskName, State

Get-ScheduledTaskInfo -TaskName "Mei Last.fm Widget" |
    Format-List LastRunTime, LastTaskResult, NextRunTime, NumberOfMissedRuns
```

A last task result of `0` indicates that the local command completed
successfully. Check GitHub Actions separately to confirm the widget update
completed. Windows-triggered runs are labelled **Manually run** in GitHub
because they use `workflow_dispatch`.

To update immediately, right-click the task and select **Run**, or use
**Actions → Update Mei's Last.fm widget → Run workflow** on GitHub.

PowerShell does not need to remain open. The scheduled task requires the PC
to be awake, the configured Windows user to be logged in and an internet
connection for the GitHub request to succeed. It does not update while the PC
is shut down or asleep. Updates should resume after the PC wakes or restarts
and the user logs in; the interval is approximate rather than guaranteed.

Once a change to `refresh.py` is committed to `main`, the next successful
workflow run uses the updated code. No local script replacement is needed.

## Setup checklist

1. Upload the project files to the repository.
2. Ensure `main.yml` is inside `.github/workflows` and retains `workflow_dispatch:`.
3. Add the required GitHub secrets.
4. Create the desired User Data fields in the Discord Developer Portal.
5. Add those fields to the widget layout and publish the changes.
6. Run the workflow manually once and confirm it finishes successfully.
7. Set up Windows Task Scheduler and verify repeated dispatches.
8. View the widget from another Discord account to check the live result.

## New Last.fm accounts

Recent scrobbles and the total play count may appear before the all-time
charts contain results. On a new account, the all-time top
track, album, and artist may temporarily display `No track yet`, `No album
yet`, or `No artist yet`.

Wait until the charts appear on the Last.fm website, then run the workflow
again. Empty fields in the Developer Portal alone do not prove that the live
data is missing; check the actual Discord profile as well.

## Troubleshooting

### The Action ends with exit code 1

Open the failed run and expand **Update Discord widget**. The useful error is
shown above the final `Process completed with exit code 1` line.

### Discord update fails because the application ID is empty

Make sure the `DISCORD_APP_ID` repository secret is configured. The current
workflow explicitly passes this secret as an environment variable, so an empty
secret overrides the default application ID in the Python script.

### A field is blank

- Check that the Action completed successfully.
- Check spelling and capitalisation of the Discord Data Field.
- Confirm that its Value Type matches the table above.
- Remember that the Developer Portal preview may require a fallback.
- Close and reopen the Discord profile to refresh cached widget data.

### The current song or widget data is old

The updater polls Last.fm approximately every five minutes; it is not triggered
by each song. Discord may also show cached widget information. Close and reopen
the profile, or refresh Discord with `Ctrl + R`, then check again.

### No automatic workflow runs appear

- Confirm that **Mei Last.fm Widget** is enabled in Task Scheduler.
- Check the last result, next run time and missed runs using the commands above.
- Make sure Mei's PC is awake, logged in and connected to the internet.
- Verify `gh auth status` and test the CLI trigger if necessary.
- Keep `workflow_dispatch:` in `main.yml` and do not disable the GitHub workflow.
- Do not re-add the cron schedule while Windows handles the automatic triggers.

### The top artist or track does not change

All-time favourites are fetched afresh on each successful run. They only change
when another artist, track or album becomes the most-scrobbled item in its
respective chart. Compare against the **All Time** rankings on Last.fm, not the
weekly chart or the currently playing track:

- [Top artists](https://www.last.fm/user/starbunmei/library/artists)
- [Top tracks](https://www.last.fm/user/starbunmei/library/tracks)

## Running locally

Use Python 3.13 or newer:

```bash
python -m pip install .
export LASTFM_API_KEY="your-key"
export DISCORD_BOT_TOKEN="your-token"
python refresh.py
```

On Windows, the corresponding environment variables can be set for the current
PowerShell session using `$env:LASTFM_API_KEY` and `$env:DISCORD_BOT_TOKEN`.
If Helsinki timezone data is unavailable on Windows, install `tzdata` with
`python -m pip install tzdata`.

The local Python process performs one update and exits. This is separate from
Task Scheduler, which only needs GitHub CLI and does not need the Python script
or Last.fm and Discord secrets on the PC.

## Credits

Original project by [@pyxfluff](https://pyxfluff.dev). Customised for Mei.
