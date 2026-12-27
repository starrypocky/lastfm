import os
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import httpx


LASTFM_USERNAME = os.getenv("LASTFM_USERNAME", "starbunmei")
DISCORD_USER_ID = os.getenv("DISCORD_USER_ID", "631934296281841684")
LASTFM_API_KEY = os.environ["LASTFM_API_KEY"]
DISCORD_BOT_TOKEN = os.environ["DISCORD_BOT_TOKEN"]
DISCORD_APP_ID = os.getenv("DISCORD_APP_ID", "1528913610007646248")

LASTFM_API = "https://ws.audioscrobbler.com/2.0/"
HELSINKI = ZoneInfo("Europe/Helsinki")


def lastfm_request(client: httpx.Client, method: str, **params):
    try:
        response = client.get(
            LASTFM_API,
            params={
                "method": method,
                "user": LASTFM_USERNAME,
                "api_key": LASTFM_API_KEY,
                "format": "json",
                **params,
            },
        )
    except httpx.RequestError as exc:
        # Never include the request URL, which contains the API key.
        raise RuntimeError(
            f"Last.fm {method}: {type(exc).__name__}"
        ) from None

    try:
        data = response.json()
    except ValueError:
        raise RuntimeError(
            f"Last.fm {method}: HTTP {response.status_code}, non-JSON response"
        ) from None

    if isinstance(data, dict) and "error" in data:
        code = str(data["error"])
        code = code if code.isdecimal() else "unknown"
        raise RuntimeError(
            f"Last.fm {method}: API error {code} (HTTP {response.status_code})"
        )

    if not response.is_success:
        raise RuntimeError(f"Last.fm {method}: HTTP {response.status_code}")

    if not isinstance(data, dict):
        raise RuntimeError(f"Last.fm {method}: unexpected response format")

    return data


def items(value):
    """Normalise an empty, singleton, or list response."""
    if isinstance(value, dict):
        return [value] if value else []
    if isinstance(value, list):
        return [item for item in value if isinstance(item, dict)]
    return []


def text_value(value, default=""):
    """Read recent-track #text or chart artist name, as appropriate."""
    if isinstance(value, dict):
        value = value.get("name") or value.get("#text")
    return value.strip() if isinstance(value, str) and value.strip() else default


def is_now_playing(track):
    flag = (track.get("@attr") or {}).get("nowplaying")
    return flag is True or (
        isinstance(flag, str) and flag.strip().lower() == "true"
    )


def scrobble_timestamp(track):
    if is_now_playing(track):
        return None
    try:
        return int(track["date"]["uts"])
    except (KeyError, TypeError, ValueError):
        return None


def format_date(stamp, include_time=False):
    dt = datetime.fromtimestamp(stamp, tz=HELSINKI)
    return dt.strftime(
        "%d.%B.%Y at %H:%M" if include_time else "%d.%B.%Y"
    )


def get_top_item(client, method, root, key):
    # Explicitly request all-time results, not just the past week/month.
    data = lastfm_request(client, method, period="overall", limit=1)
    entries = items(data[root].get(key))
    return entries[0] if entries else {}


def format_chart_item(item, fallback):
    name = text_value(item.get("name"))
    artist = text_value(item.get("artist"))
    if not name:
        return fallback
    return f"{name} - {artist}" if artist else name


def get_lastfm_data(client: httpx.Client):
    profile = lastfm_request(client, "user.getinfo")["user"]
    current_time = datetime.now(timezone.utc)
    cutoff = int((current_time - timedelta(days=30)).timestamp())
    recent_plays = 0
    page = 1
    total_plays = profile["playcount"]
    now_track = None
    latest_track = None
    latest_stamp = None

    while True:
        recent = lastfm_request(
            client, "user.getrecenttracks", limit=200, page=page, extended=0
        )["recenttracks"]
        tracks = items(recent.get("track"))
        reached_cutoff = False

        if page == 1:
            # Only an explicit Last.fm flag identifies live playback.
            now_track = next(
                (track for track in tracks if is_now_playing(track)), None
            )

        for track in tracks:
            stamp = scrobble_timestamp(track)
            if stamp is None:
                continue

            # The first dated, completed track is the latest scrobble.
            if latest_track is None:
                latest_track = track
                latest_stamp = stamp

            if stamp < cutoff:
                reached_cutoff = True
                break

            recent_plays += 1

        total_pages = int(recent["@attr"]["totalPages"])
        if reached_cutoff or not tracks or page >= total_pages:
            break
        page += 1

    latest_scrobble = "Nothing scrobbled yet"
    latest_scrobble_time = "No scrobble yet"
    if latest_track is not None:
        artist = text_value(latest_track.get("artist"), "Unknown artist")
        title = text_value(latest_track.get("name"), "Unknown track")
        latest_scrobble = f"{title} - {artist}"
        latest_scrobble_time = format_date(latest_stamp, include_time=True)

    now_playing = "Nothing playing ♥"
    now_playing_artist = "No artist"
    now_playing_album = "No album"
    if now_track is not None:
        now_playing_artist = text_value(now_track.get("artist"), "Unknown artist")
        now_playing_title = text_value(now_track.get("name"), "Unknown track")
        now_playing = f"{now_playing_title} - {now_playing_artist}"
        now_playing_album = text_value(now_track.get("album"), "No album")

    loved = lastfm_request(client, "user.getlovedtracks", limit=1)
    top_artist = get_top_item(
        client, "user.gettopartists", "topartists", "artist"
    )
    top_track = get_top_item(
        client, "user.gettoptracks", "toptracks", "track"
    )
    top_album = get_top_item(
        client, "user.gettopalbums", "topalbums", "album"
    )

    registration = profile.get("registered") or {}
    member_since = "Unknown"
    scrobbling_since = "Registration date unavailable"
    average_scrobbles_daily = "Unavailable"
    try:
        registered_stamp = int(registration["unixtime"])
        registered_date = datetime.fromtimestamp(registered_stamp, tz=HELSINKI)
        if registered_stamp > 0 and registered_stamp <= current_time.timestamp():
            member_since = format_date(registered_stamp)
            scrobbling_since = (
                f"scrobbling since {registered_date.day} "
                f"{registered_date:%B %Y}"
            )
            age_days = max(
                1.0, (current_time.timestamp() - registered_stamp) / 86400
            )
            average_scrobbles_daily = f"{int(total_plays) / age_days:.1f} per day"
    except (KeyError, TypeError, ValueError, OverflowError, OSError):
        pass

    images = items(profile.get("image"))
    profile_image = next(
        (image["#text"] for image in reversed(images) if image.get("#text")), ""
    )

    return {
        "name": profile.get("realname") or "Mei",
        "username": profile["name"],
        "profile_image": profile_image,
        "scrobbles_all_time": total_plays,
        "scrobbles_recently": recent_plays,
        "loved_tracks": loved["lovedtracks"]["@attr"]["total"],
        "tracks": profile.get("track_count", "Unavailable"),
        "albums": profile.get("album_count", "Unavailable"),
        "artists": profile.get("artist_count", "Unavailable"),
        "latest_scrobble": latest_scrobble,
        "latest_scrobble_time": latest_scrobble_time,
        "listening_status": "Listening now" if now_track is not None else "Last scrobbled",
        "now_playing": now_playing,
        "now_playing_artist": now_playing_artist,
        "now_playing_album": now_playing_album,
        "top_track_all_time": format_chart_item(top_track, "No track yet"),
        "top_album_all_time": format_chart_item(top_album, "No album yet"),
        "top_artist_all_time": text_value(top_artist.get("name"), "No artist yet"),
        "member_since": member_since,
        "scrobbling_since": scrobbling_since,
        "average_scrobbles_daily": average_scrobbles_daily,
    }


def push_to_discord(client: httpx.Client, data):
    dynamic = [
        {"type": 1, "name": "header_1", "value": data["name"]},
        {"type": 1, "name": "header_2", "value": f"@{data['username']}"},
        {"type": 2, "name": "loved_tracks", "value": int(data["loved_tracks"])},
    ]

    text_fields = (
        "scrobbles_all_time",
        "scrobbles_recently",
        "tracks",
        "albums",
        "artists",
        "latest_scrobble",
        "latest_scrobble_time",
        "listening_status",
        "now_playing",
        "now_playing_artist",
        "now_playing_album",
        "top_track_all_time",
        "top_album_all_time",
        "top_artist_all_time",
        "member_since",
        "scrobbling_since",
        "average_scrobbles_daily",
    )

    dynamic.extend(
        {"type": 1, "name": key, "value": str(data[key])}
        for key in text_fields
    )

    if data["profile_image"]:
        dynamic.insert(
            0,
            {
                "type": 3,
                "name": "profile_picture_url",
                "value": {"url": data["profile_image"]},
            },
        )

    try:
        response = client.patch(
            f"https://discord.com/api/v9/applications/{DISCORD_APP_ID}"
            f"/users/{DISCORD_USER_ID}/identities/0/profile",
            headers={
                "Authorization": f"Bot {DISCORD_BOT_TOKEN}",
                "User-Agent": "DiscordBot (https://github.com/discord/discord-api-docs, 1.0.0)",
            },
            json={"data": {"dynamic": dynamic}},
        )
    except httpx.RequestError as exc:
        raise RuntimeError(f"Discord update: {type(exc).__name__}") from None

    if not response.is_success:
        raise RuntimeError(f"Discord update: HTTP {response.status_code}")


def main():
    with httpx.Client(
        timeout=30.0,
        headers={"User-Agent": "MeiLastfmWidget/1.0"},
    ) as client:
        data = get_lastfm_data(client)
        print(f"Last.fm playback: {data['listening_status']}")
        print(
            "All-time charts: "
            f"artist={'available' if data['top_artist_all_time'] != 'No artist yet' else 'empty'}, "
            f"track={'available' if data['top_track_all_time'] != 'No track yet' else 'empty'}, "
            f"album={'available' if data['top_album_all_time'] != 'No album yet' else 'empty'}"
        )
        push_to_discord(client, data)
    print(f"Updated Mei's widget from @{data['username']} successfully.")


if __name__ == "__main__":
    main()
