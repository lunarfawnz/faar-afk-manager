FAAR catch feed relay (Cloudflare Worker)

The app sends rare catches here, and this passes them on to your Discord channel. Your real webhook link is
stored as a secret in Cloudflare, so it's never in the app's code, the exe or on GitHub.

Setup (about 10 minutes, free):
1. Make a free account at https://dash.cloudflare.com/sign-up
2. In the dashboard: Workers & Pages -> Create -> Create Worker. Name it faar-feed, then Deploy.
3. Click Edit code. Delete everything in worker.js, paste in the contents of worker.js from this folder, then Deploy.
4. Go back to the Worker -> Settings -> Variables and Secrets -> Add.
   Type: Secret.  Name: WEBHOOK.  Value: your Discord webhook link.  Then Deploy.
5. Open the Worker's address (https://faar-feed.<your-name>.workers.dev). It should say
   "FAAR feed relay is running."
6. Put that address in app/community.py as RELAY_URL (or send it to whoever builds the app).

Changing the webhook later: edit the WEBHOOK secret in Cloudflare. No new release needed.
What it does with each post: only accepts FAAR catch posts, removes pings (@everyone, roles), links and
formatting from names, only passes real JPEG screenshots, and allows about 6 posts a minute per person.
