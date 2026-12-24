# Proxy Extractor

A small Python script that collects the proxy links hidden in a public Telegram channel's post, so you don't have to copy them one by one.

You give it a channel address. It finds the newest post with proxies, prints the links and saves them to `proxies.txt`.

## What you need

- Python 3
- An internet connection that can open `t.me` (use a VPN if Telegram is blocked where you are)

You don't need a Telegram account or API key.

## Setup (only once)

Open a terminal in the project folder.

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install requests beautifulsoup4
```

**Linux or macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install requests beautifulsoup4
```

The next time, you only need the activate line before running the script.

## How to run

Type `python`, the file name, then the address in double quotes.

**Get proxies from the newest post**

```powershell
python extract_proxies.py "https://t.me/CHANNEL_NAME"
```

**Get proxies from one chosen post** (right-click the post in Telegram and copy its link)

```powershell
python extract_proxies.py "https://t.me/CHANNEL_NAME/1234"
```

Replace `CHANNEL_NAME` and `1234` with real values. `"@CHANNEL_NAME"` works too.

## Result

The links are printed on the screen and saved to `proxies.txt`, one per line:

```
https://t.me/proxy?server=example.com&port=443&secret=ee1234abcd
```

Each run replaces the old `proxies.txt`. To use a proxy, open its link in Telegram.

## Problems

| Message or problem | What to do |
|---|---|
| `Could not open ...` | Check your internet and VPN. Try your VPN's system-wide (TUN) mode. |
| `No proxy links found` | Open `https://t.me/s/CHANNEL_NAME` in your browser and check that the posts and proxies appear there. |
| `That is not a Telegram channel or post address` | Use one of the address forms shown above. |
| `No module named 'requests'` or `'bs4'` | Activate `.venv`, then run the `pip install` line again. |
| PowerShell won't run `Activate.ps1` | Run `Set-ExecutionPolicy -Scope Process RemoteSigned`, then activate again. |

## Good to know

- Only public channels with a web preview work. Private channels and groups don't.
- The script does not test whether a proxy works.
- Proxies come from strangers. Whoever runs one can see your IP address, so use channels you trust.
