import json
import os
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


class ProfileImages(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attributes):
        if tag == "meta":
            attributes = dict(attributes)
            name = attributes.get("property") or attributes.get("name")
            if name in {"og:image", "og:image:secure_url", "twitter:image"}:
                self.urls.append(attributes.get("content") or "")


def fetch(url, headers=None):
    request = Request(url, headers={"User-Agent": "KieeePortalAvatarRefresh/1.0", **(headers or {})})
    with urlopen(request, timeout=20) as response:
        return response.read().decode("utf-8")


def steam():
    profile = ET.fromstring(fetch("https://steamcommunity.com/id/kieeeshadow/?xml=1"))
    return profile.findtext("avatarFull") or ""


def public_image(url, hosts, path_prefix="/"):
    metadata = ProfileImages()
    metadata.feed(fetch(url))
    for image in metadata.urls:
        parsed = urlsplit(image)
        if parsed.hostname in hosts and parsed.path.startswith(path_prefix):
            return image
    return ""


def discord():
    token = os.environ.get("DISCORD_BOT_TOKEN")
    if not token:
        return ""

    user_id = "487780851267010560"
    user = json.loads(fetch(
        f"https://discord.com/api/v10/users/{user_id}",
        {"Authorization": f"Bot {token}", "User-Agent": "DiscordBot (https://thecyaniteproject.github.io, 1.0)"},
    ))
    avatar = user.get("avatar")
    if avatar:
        extension = "gif" if avatar.startswith("a_") else "png"
        return f"https://cdn.discordapp.com/avatars/{user_id}/{avatar}.{extension}?size=256"

    default_index = (int(user_id) >> 22) % 6 if user["discriminator"] == "0" else int(user["discriminator"]) % 5
    return f"https://cdn.discordapp.com/embed/avatars/{default_index}.png"


def reddit():
    profile = json.loads(fetch("https://www.reddit.com/user/KieShadowalker/about.json"))["data"]
    return profile.get("snoovatar_img") or profile.get("icon_img") or ""


def main():
    manifest = Path("resources/avatars.json")
    avatars = json.loads(manifest.read_text()) if manifest.exists() else {}
    sources = {
        "steam": steam,
        "discord": discord,
        "vrchat": lambda: public_image(
            "https://vrchat.com/home/user/usr_1c793e88-9ba9-4a21-aa80-6bad9662740a",
            {"api.vrchat.cloud", "api.vrchat.com"}, "/api/1/image/file_",
        ),
        "youtube": lambda: public_image(
            "https://www.youtube.com/channel/UC66JInudNOz4e5tk8FdnK1w",
            {"yt3.ggpht.com", "yt3.googleusercontent.com"},
        ),
        "twitch": lambda: public_image(
            "https://www.twitch.tv/kieee", {"static-cdn.jtvnw.net"}, "/jtv_user_pictures/",
        ),
        "reddit": reddit,
    }
    for profile, resolve in sources.items():
        try:
            url = resolve().strip()
            if url.startswith("https://") and urlsplit(url).hostname:
                avatars[profile] = url
            else:
                print(f"{profile}: no avatar available")
        except (OSError, ValueError, KeyError, ET.ParseError) as error:
            print(f"{profile}: {type(error).__name__}")

    manifest.write_text(json.dumps(avatars, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
