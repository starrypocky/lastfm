# Last.fm Discord Widget

<p align="center">
  <a href="https://github.com/starrypocky/lastfm/commit/7e6ee8553fcd0f91023fe521685d12d73dbdae87">
    <img src="https://raw.githubusercontent.com/starrypocky/lastfm/last-commit-badge/last-commit.svg" alt="Last commit">
  </a>
</p>

Display your Last.fm listening activity and statistics in a Discord profile
widget. The Python updater retrieves your Last.fm data and sends it to your
Discord application using GitHub Actions. On Windows, Task Scheduler can trigger
updates automatically approximately every five minutes.

This guide explains how to configure the project for your own accounts.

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
| <img width="669" height="582" alt="Before" src="https://github.com/user-attachments/assets/c32d14b1-7383-4a4e-a31a-b76841d9bba9" /> | <img width="692" height="577" alt="image" src="https://github.com/user-attachments/assets/ca6e15a0-6224-43de-9088-1290ab1238fe" />|

## Getting started

### Requirements

- A Last.fm account and a music player or scrobbler that reports your listening activity.
- A Last.fm API key.
- A Discord application and bot token, with access to the profile widget and User Data features used by this project.
- A GitHub account and your own copy or fork of this repository with GitHub Actions enabled.
- A Windows PC with GitHub CLI if you want to use automatic five-minute updates.

This project updates an existing, configured Discord profile widget. It does not
create a widget or grant access to Discord features that are unavailable to your
account or application.

### Configure your accounts

The example defaults in the repository are for the original deployment. Before
running your own copy, replace the account-specific settings near the top of
`refresh.py` with your own values:

| Setting | Your value |
| --- | --- |
| `LASTFM_USERNAME` | Your Last.fm username (without `@`) |
| `DISCORD_USER_ID` | Your own Discord user ID |
| `DISCORD_APP_ID` | Your Discord application's ID; also configure the GitHub secret below |
| `HELSINKI` | Your preferred IANA timezone; the default is `Europe/Helsinki` |

For example, set the two account defaults as follows (replace the placeholders):

```python
LASTFM_USERNAME = os.getenv("LASTFM_USERNAME", "YOUR_LASTFM_USERNAME")
DISCORD_USER_ID = os.getenv("DISCORD_USER_ID", "YOUR_DISCORD_USER_ID")
```

You can also configure these through environment variables. For GitHub Actions,
make sure any environment variables you choose to use are explicitly passed to
the updater in `.github/workflows/main.yml`; the current workflow passes the
application ID and the two API credentials as secrets. Never hard-code API keys
or bot tokens. For local runs, set the relevant environment variables as well.

If you prefer a different fallback display name, replace the original fallback
name in `get_lastfm_data()` with your own name or username. To change the date
format or timezone, adjust `format_date()` and `ZoneInfo("Europe/Helsinki")`
in the script.

## Discord User Data fields

Create a matching User Data field in the Discord Developer Portal for every
value that you want to place on the widget. Field names are case-sensitive and
must match the names below exactly.

| Data field | Value type | Example output | Description |
| --- | --- | --- | --- |
| `header_1` | Text | `Alex` | Last.fm real name, or the configured fallback display name |
| `header_2` | Text | `@yourusername` | Last.fm username with `@` added |
| `scrobbles_all_time` | Text | `10696` | Total completed scrobbles |
| `scrobbles_recently` | Text | `487` | Scrobbles completed during the last 30 days |
| `tracks` | Text | `3031` | Number of unique tracks in the library |
| `albums` | Text | `932` | Number of unique albums in the library |
| `artists` | Text | `533` | Number of unique artists in the library |
| `loved_tracks` | Number | `61` | Number of loved tracks |
| `latest_scrobble` | Text | `Scared of the Dark - Em Beihold` | Latest completed scrobble, formatted as track and artist |
| `latest_scrobble_time` | Text | `21.July.2026 at 04:15` | Time of the latest completed scrobble in the configured timezone |
| `listening_status` | Text | `Listening now` | `Listening now` while actively playing, otherwise `Last scrobbled` |
| `now_playing` | Text | `Scared of the Dark - Em Beihold` | Current track and artist, or `Nothing playing ♥` |
| `now_playing_artist` | Text | `Em Beihold` | Current artist, or `No artist` |
| `now_playing_album` | Text | `Egg in the Backseat` | Current album, or `No album` |
| `top_track_all_time` | Text | `Scared of the Dark - Em Beihold` | Most-scrobbled track overall |
| `top_album_all_time` | Text | `Egg in the Backseat - Em Beihold` | Most-scrobbled album overall |
| `top_artist_all_time` | Text | `Em Beihold` | Most-scrobbled artist overall |
| `member_since` | Text | `21.July.2026` | Date the Last.fm account was created |
| `scrobbling_since` | Text | `scrobbling since 21 July 2026` | Ready-made account-age sentence |
| `average_scrobbles_daily` | Text | `17.0 per day` | Total scrobbles divided by account age in days (minimum one day) |
| `profile_picture_url` | Image | Last.fm avatar URL | Last.fm profile image, when the API provides one |

`latest_scrobble` and `now_playing` are formatted as `Track - Artist` when a
track is available. The all-time track and album fields are formatted as
`Track/Album - Artist` to match the profile-card layout.

The script exports 21 User Data fields (including the optional profile image).
Only place the fields you want to display on the widget layout. Keep the
field names and value types consistent with the script.

The current track and latest completed scrobble are separate: a song is only
considered currently playing when Last.fm explicitly marks it as such.

## Suggested profile-card layout

### Header

- Name: `header_2`
- Description: `scrobbling_since`
- Image: a custom image or `profile_picture_url`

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

The Developer Portal preview may not reliably load your live User Data.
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
| `DISCORD_APP_ID` | Yes, for the current GitHub Actions workflow | Your Discord application ID |

Never add an API key, bot token, or other secret directly to a repository file.

## Automatic updates

The current setup uses Windows Task Scheduler and the official GitHub CLI to
trigger GitHub Actions approximately every five minutes. The GitHub workflow
has no built-in cron schedule, so it only runs when explicitly triggered.
You can also run it manually without setting up a Windows task.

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

On the Windows PC you want to use for automatic updates, install the official
GitHub CLI:

```powershell
winget install --id GitHub.cli --source winget
```

Close PowerShell and open a new window. Sign in to the GitHub account that
has permission to run workflows in your repository using the browser
authentication flow. Select HTTPS and follow the recommended credential-helper
setup if prompted.

```powershell
gh auth login --hostname github.com --web
gh auth status
```

Test the workflow trigger. Replace `YOUR_GITHUB_USERNAME/YOUR_REPOSITORY`
with your repository's owner and name. The examples below assume the default
branch is `main`.

```powershell
gh workflow run main.yml --repo YOUR_GITHUB_USERNAME/YOUR_REPOSITORY --ref main
```

Verify a new run appears under your repository's **Actions** tab.
Then register the automatic task from PowerShell (only necessary once):

```powershell
$repo = "YOUR_GITHUB_USERNAME/YOUR_REPOSITORY"
$ghPath = (Get-Command gh.exe -ErrorAction Stop).Source

$action = New-ScheduledTaskAction `
    -Execute $ghPath `
    -Argument "workflow run main.yml --repo $repo --ref main"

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
    -TaskName "Last.fm Discord Widget" `
    -Action $action `
    -Trigger $trigger `
    -Principal $principal `
    -Settings $settings `
    -Description "Updates the Discord music widget every 5 minutes."
```

If the task already exists, do not register a duplicate. To apply the battery
and missed-run settings to the existing task, use:

```powershell
$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -MultipleInstances IgnoreNew

Set-ScheduledTask -TaskName "Last.fm Discord Widget" -Settings $settings
```

### Checking and running updates

Open Task Scheduler (`taskschd.msc`) and look for **Last.fm Discord Widget** under
Task Scheduler Library. A state of **Ready** means it is enabled and waiting
for its next run. Alternatively, check it from PowerShell:

```powershell
Get-ScheduledTask -TaskName "Last.fm Discord Widget" |
    Select-Object TaskName, State

Get-ScheduledTaskInfo -TaskName "Last.fm Discord Widget" |
    Format-List LastRunTime, LastTaskResult, NextRunTime, NumberOfMissedRuns
```

A last task result of `0` indicates that the local command completed
successfully. Check GitHub Actions separately to confirm the widget update
completed. Windows-triggered runs are labelled **Manually run** in GitHub
because they use `workflow_dispatch`.

To update immediately, right-click the task and select **Run**, or use
**Actions → select the widget workflow → Run workflow** on GitHub.

PowerShell does not need to remain open. The scheduled task requires the PC
to be awake, the configured Windows user to be logged in and an internet
connection for the GitHub request to succeed. It does not update while the PC
is shut down or asleep. Updates should resume after the PC wakes or restarts
and the user logs in; the interval is approximate rather than guaranteed.

Once a change to `refresh.py` is committed to `main`, the next successful
workflow run uses the updated code. No local script replacement is needed.

## Setup checklist

1. Fork or copy the project into your own repository.
2. Configure your own Last.fm username, Discord user ID and preferred timezone in the script.
3. Ensure `main.yml` is inside `.github/workflows`, retains `workflow_dispatch:` and passes the required secrets. Add those secrets in repository settings.
4. Create the desired User Data fields in the Discord Developer Portal.
5. Add those fields to the widget layout and publish the changes.
6. Run the workflow manually once and confirm it finishes successfully.
7. Optionally, set up Windows Task Scheduler and verify repeated dispatches.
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

- Confirm that **Last.fm Discord Widget** is enabled in Task Scheduler.
- Check the last result, next run time and missed runs using the commands above.
- Make sure your PC is awake, logged in and connected to the internet.
- Verify `gh auth status` and test the CLI trigger if necessary.
- Keep `workflow_dispatch:` in `main.yml` and do not disable the GitHub workflow.
- Do not re-add the cron schedule while Windows handles the automatic triggers.

### The top artist or track does not change

All-time favourites are fetched afresh on each successful run. They only change
when another artist, track or album becomes the most-scrobbled item in its
respective chart. Compare against the **All Time** rankings on Last.fm, not the
weekly chart or the currently playing track:

Open your own Last.fm profile and select **Library → Artists** or
**Library → Tracks**, then choose **All Time** to compare.

## Running locally

Use Python 3.13 or newer:

```bash
python -m pip install .
export LASTFM_USERNAME="YOUR_LASTFM_USERNAME"
export DISCORD_USER_ID="YOUR_DISCORD_USER_ID"
export DISCORD_APP_ID="YOUR_DISCORD_APP_ID"
export LASTFM_API_KEY="YOUR_LASTFM_API_KEY"
export DISCORD_BOT_TOKEN="YOUR_DISCORD_BOT_TOKEN"
python refresh.py
```

On Windows, set the corresponding environment variables in the current
PowerShell session, for example `$env:LASTFM_USERNAME = "YOUR_LASTFM_USERNAME"`.
Set the other four variables shown above the same way. Avoid sharing commands
containing real secret values or committing credentials. If timezone data is
unavailable on Windows, install `tzdata` with `python -m pip install tzdata`.

The local Python process performs one update and exits. This is separate from
Task Scheduler, which only needs GitHub CLI and does not need the Python script
or Last.fm and Discord secrets on the PC.

## Credits

Original project by [@pyxfluff](https://pyxfluff.dev). This repository provides a custom Last.fm implementation and Windows scheduling setup.
