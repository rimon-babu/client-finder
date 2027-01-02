# Client Finder

A Claude skill that finds businesses running Facebook ads, checks their website, writes an email and a Facebook message, and sends only what you approve. It runs on your own computer, with your own Claude, Gmail and Facebook accounts.

[![Watch the Client Finder video](https://img.youtube.com/vi/V0tdwWVoP-g/maxresdefault.jpg)](https://youtu.be/V0tdwWVoP-g)

[Watch the video on YouTube](https://youtu.be/V0tdwWVoP-g)

## Licence
Free to use for your own business. Please do not sell or republish it. See [LICENSE](LICENSE).
Full guide: [how to use it and how it works](https://rimonbabu.com/client-finder/guide/).

## What you need
- A paid Claude plan (Pro or higher) and Claude Code
- Windows (built and tested there)
- Python 3.10 or newer
- Google Chrome with the Claude in Chrome extension
- The Gmail you send from, and Facebook, signed in in that Chrome

## Install
In Claude Code:

    /plugin marketplace add rimon-babu/client-finder
    /plugin install client-finder@client-finder

Then say: **set up client finder**. Claude checks your computer, asks for your details and opens the app.

## Use it
1. **My business:** your name, job, website, introduction, and your own message wording if you want it.
2. **Find new customers:** choose the kind of business, area and how many. Watch it work.
3. **Customers:** read each message, edit it, tick the ones you approve. Try **Practice** first.
4. **Send now**, or **Send at** a time you set. Replies: open Gmail, WhatsApp or Messenger from the side menu.

If a business shows WhatsApp on its Facebook page, the short message goes there first (stay signed in to web.whatsapp.com). A message that fails is left unsent and the next one is tried; a captcha or security warning ends that channel for the batch.

Timed runs work only while the PC is on, awake and the app is running.

## Before you send
- Facebook does not allow automated messages and can restrict your account. Send few, or send those by hand.
- Cold email can be marked as spam. US law (CAN-SPAM) requires your postal address and a way to opt out.
- Check the findings yourself. The website check is automatic and can be wrong.
- You are responsible for what you send and for following the law where you and your recipients are.

Made by [Rimon Babu](https://rimonbabu.com).
