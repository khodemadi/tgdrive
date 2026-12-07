# Telegram Drive

[فارسی](README.fa.md)

A small web app that connects to a Telegram channel and lets you use it like Google Drive: browse, upload, download and delete files. The UI is in Persian (right-to-left) and works well on phones.

## Features
- List the files in the channel with name, size and date, plus search
- Upload with a button or drag and drop, multiple files at once, with a progress bar
- Download files
- Delete files (they are removed from the channel itself)
- Login with a username and password set in `.env`

## Why it uses your account instead of the Bot API
Telegram bots cannot read a channel's history, so they cannot list files that were uploaded earlier. This app signs in with your own account (MTProto, via Telethon) instead. Each file can be up to 2 GB (4 GB with Telegram Premium).

## Requirements
- Python 3.9 or newer
- A Telegram account that is the owner or an admin of the channel

## Setup
1. Go to https://my.telegram.org/apps, create an app and copy the `API_ID` and `API_HASH`.
2. Create a channel (a private one is recommended) where your account is owner or admin.
3. Copy `.env.example` to `.env` and fill in the values.
4. Install and sign in (first time only):

       pip install -r requirements.txt
       python login.py

   Enter your phone number and the verification code. This creates the `tgdrive.session` file. You must do this before running `app.py`.
5. Run:

       python app.py

   Then open `http://localhost:8000`.

## Finding the channel ID
- **Public channel:** use its username, for example `CHANNEL=@mychannel`.
- **Private channel:** use the numeric ID, for example `CHANNEL=-1001234567890`. To find it, open the channel in Telegram Web (web.telegram.org/a). The URL contains a number like `-1234567890`; put `-100` in front of the digits without the minus sign, so it becomes `-1001234567890`. Alternatively, forward a message from the channel to a bot such as @getidsbot.

## Accessing the app from your phone or another device
- **Same Wi-Fi network:** find your computer's local IP address (for example `192.168.1.20`) and open `http://192.168.1.20:8000` on the other device. The server already listens on all interfaces.
- **From anywhere:** run the app on a server and put it behind an HTTPS reverse proxy such as Caddy or Nginx. The login uses HTTP Basic auth, so never expose it over plain HTTP on the internet.

## Keeping it running
Closing the terminal stops the app. Options:
- Quick: `nohup python app.py > app.log 2>&1 &`
- Or use `tmux` or `screen` and run `python app.py` inside it.
- Proper: create a systemd service, for example `/etc/systemd/system/tgdrive.service`:

      [Unit]
      Description=Telegram Drive
      After=network.target

      [Service]
      WorkingDirectory=/path/to/tgdrive
      ExecStart=/usr/bin/python3 app.py
      Restart=always

      [Install]
      WantedBy=multi-user.target

  Then run `sudo systemctl enable --now tgdrive`.

## Limitations
- The list shows only the most recent 2000 messages of the channel. You can raise `limit` in `list_files` in `app.py`.
- Only files and documents are shown. Photos sent as regular Telegram photos (not as files) do not appear. Files uploaded through this app are always sent as documents.
- Uploads go to your server first and are then sent to Telegram. The progress bar reaches 100% when the server has the file; the Telegram transfer happens after that, so large files may take a while longer.
- Deleting is permanent and removes the message from the channel.

## Troubleshooting
- **"Run python login.py first" / not authorized:** you have not signed in yet, or `tgdrive.session` is missing. Run `python login.py`.
- **Channel not found / cannot find entity:** check `CHANNEL` in `.env`. For private channels use the numeric ID with the `-100` prefix, and make sure the signed-in account is a member of the channel.
- **Uploads fail:** the account must have permission to post in the channel (owner or admin), and the file must be under 2 GB (4 GB with Premium).
- **401 Unauthorized in the browser:** wrong `APP_USER` or `APP_PASSWORD`. Restart the app after changing `.env`.
- **Persian font does not load:** the font is loaded from a CDN. Without internet access the browser falls back to a system font; everything else still works.

## Security notes
- `tgdrive.session` is equivalent to your account password. Never share it and never commit it to git.
- Change the default password in `.env`.
- Use HTTPS if the app is reachable from outside your home network.

## Project structure
- `app.py`: backend (FastAPI + Telethon)
- `login.py`: one-time sign-in to your Telegram account
- `static/index.html`: user interface
- `.env.example`: sample configuration
- `requirements.txt`: Python dependencies
