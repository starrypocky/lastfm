import os
from datetime import datetime, timedelta, timezone

import httpx


LASTFM_USERNAME = os.getenv("LASTFM_USERNAME", "starbunmei")
DISCORD_USER_ID = os.getenv("DISCORD_USER_ID", "631934296281841684")
LASTFM_API_KEY = os.environ["LASTFM_API_KEY"]
DISCORD_BOT_TOKEN = os.environ["DISCORD_BOT_TOKEN"]
DISCORD_APP_ID = os.getenv("DISCORD_APP_ID", "1528913610007646248")

LASTFM_API = "https://ws.audioscrobbler.com/2.0/"


def lastfm_request(client: httpx.Client, method: str, **params):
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
    response.raise_for_status()
    data = response.json()
    if "error" in data:
        raise RuntimeError(f"Last.fm error {data['error']}: {data['message']}")
    return data


def get_lastfm_data(client: httpx.Client):
    profile = lastfm_request(client, "user.getinfo")["user"]
    cutoff = int((datetime.now(timezone.utc) - timedelta(days=30)).timestamp())
    recent_plays = 0
    page = 1
    total_plays = profile["playcount"]
    latest_scrobble = "Nothing scrobbled yet"
    is_now_playing = False

    while True:
        recent = lastfm_request(
            client, "user.getrecenttracks", limit=200, page=page, extended=0
        )["recenttracks"]
        tracks = recent["track"]
        reached_cutoff = False

        if page == 1 and tracks:
            latest = tracks[0]
            artist = latest.get("artist", {}).get("#text", "Unknown artist")
            title = latest.get("name", "Unknown track")
            latest_scrobble = f"{title} â€” {artist}"
            is_now_playing = latest.get("@attr", {}).get("nowplaying") == "true"

        for track in tracks:
            # The currently playing track has no scrobble timestamp yet.
            if "date" not in track:
                continue
            if int(track["date"]["uts"]) < cutoff:
                reached_cutoff = True
                break
            recent_plays += 1

        if reached_cutoff or page >= int(recent["@attr"]["totalPages"]):
            break
        page += 1

    loved = lastfm_request(client, "user.getlovedtracks", limit=1)
    images = profile.get("image", [])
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
        "tracks": profile["track_count"],
        "albums": profile["album_count"],
        "artists": profile["artist_count"],
        "latest_scrobble": latest_scrobble,
        "listening_status": "Listening now" if is_now_playing else "Last scrobbled",
    }


def push_to_discord(client: httpx.Client, data):
    dynamic = [
        {"type": 1, "name": "header_1", "value": data["name"]},
        {"type": 1, "name": "header_2", "value": f"@{data['username']}"},
        {
            "type": 1,
            "name": "scrobbles_all_time",
            "value": str(data["scrobbles_all_time"]),
        },
        {"type": 2, "name": "loved_tracks", "value": int(data["loved_tracks"])},
        {
            "type": 1,
            "name": "scrobbles_recently",
            "value": str(data["scrobbles_recently"]),
        },
        {"type": 1, "name": "tracks", "value": str(data["tracks"])},
        {"type": 1, "name": "albums", "value": str(data["albums"])},
        {"type": 1, "name": "artists", "value": str(data["artists"])},
        {"type": 1, "name": "latest_scrobble", "value": data["latest_scrobble"]},
        {"type": 1, "name": "listening_status", "value": data["listening_status"]},
    ]

    if data["profile_image"]:
        dynamic.insert(
            0,
            {
                "type": 3,
                "name": "profile_picture_url",
                "value": {"url": data["profile_image"]},
            },
        )

    response = client.patch(
        f"https://discord.com/api/v9/applications/{DISCORD_APP_ID}"
        f"/users/{DISCORD_USER_ID}/identities/0/profile",
        headers={
            "Authorization": f"Bot {DISCORD_BOT_TOKEN}",
            "User-Agent": "DiscordBot (https://github.com/discord/discord-api-docs, 1.0.0)",
        },
        json={"data": {"dynamic": dynamic}},
    )
    response.raise_for_status()


def main():
    with httpx.Client(timeout=30.0) as client:
        data = get_lastfm_data(client)
        push_to_discord(client, data)
    print(f"Updated Mei's widget from @{data['username']} successfully.")


if __name__ == "__main__":
    main()
