---
name: client-finder
description: Install and run Client Finder, a local app that finds businesses running Facebook ads, checks their website, writes an email and Facebook message, and sends only what you approve. Use for "install client finder", "set up client finder", "open client finder", "find customers".
---

# Client Finder

The app is in the `app` folder next to this file. It runs on the user's own computer with the user's own
Claude account and accounts. Nothing belongs to the author's accounts.

Client Finder is paid software (see the LICENSE file in the repository). Before setup, tell the user that
using it needs a licence from https://rimonbabu.com/contact/ and ask whether they have one.

## First-time setup
1. Check, and help the user fix anything missing:
   - Python 3.10+ (`python --version`).
   - Claude Code signed in with a paid Claude account (`claude --version`, then `/login` if needed).
   - Google Chrome with the Claude in Chrome extension connected to the same Claude account.
   - In that Chrome: signed in to the Gmail they will send from, and to Facebook.
2. Ask where to install (default: a `ClientFinder` folder in their home folder). Never overwrite an existing
   install's `config.json`, `tracker.csv`, `leads`, `reports` or `runs`.
3. Copy everything in `app` to that folder.
4. Ask for: name, job title (for example "a web developer"), website, Gmail address, one-sentence introduction,
   and postal address (US law requires one in commercial email). Do not guess any of these.
5. Write `config.json` from `config.example.json` with their answers.
6. On Windows, offer a desktop shortcut that runs `pythonw app.py` in that folder, with `icon.ico`.
7. Start it: `python app.py` in that folder (run it in the background). It opens http://127.0.0.1:8765.
8. Suggest one Practice run before any real send. Practice composes a message and discards it.

## Later
- Open: run `python app.py` in the install folder.
- Update: copy `app.py`, `page.html`, `audit.py`, `find_ads.js`, `FIND.md` and the icons again.
  Keep the user's config and data.

## Be honest with the user
- Sending uses their own Gmail and Facebook. Facebook does not allow automated messages and can restrict
  the account. Cold email can be marked as spam. Keep limits low and read messages before sending.
- Never send anything yourself during setup.
