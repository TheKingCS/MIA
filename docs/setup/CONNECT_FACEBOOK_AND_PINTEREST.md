# Connecting Facebook, Instagram and Pinterest to MIA

MIA posts only what you approve, using **your own developer apps**. Nothing goes through anyone else's servers. You
make each app once, paste its two keys into MIA, and sign in. Steps checked against Meta's and Pinterest's
documentation on 2026-12-09; their dashboards change their wording often, so if a button is named differently,
look for the nearest match.

Where it happens in MIA: **Businesses › your business › Open The Maker Desk › Marketing › Channels**. Each channel
row shows the *redirect address* to register; on this PC it's normally:

- Facebook and Instagram: `http://localhost:8765/api/business/meta/callback`
- Pinterest: `http://localhost:8765/api/business/pinterest/callback`

MIA must be running (with its server on) when you press Connect, because the sign-in comes back to it.

---

## Part 1: Facebook Page and Instagram (one Meta app does both)

### Before you start (about 10 minutes)
1. **A Facebook Page for the business.** If you don't have one: Facebook › Menu › Pages › Create new Page.
2. **Instagram as a Professional account** (Business or Creator): Instagram › Settings › Account type and tools ›
   Switch to professional account.
3. **Link Instagram to the Page**: on the Page, Settings › Linked accounts › Instagram › Connect. MIA can only post
   to an Instagram account linked to the Page.

### Make the app (about 15 minutes)
1. Go to **developers.facebook.com**, sign in with your own Facebook account, and press **Get Started** if it asks
   you to register as a developer (verify with your phone).
2. **My Apps › Create App.** Name it something like "MIA for my shop". Contact email: yours.
3. **Use cases**: pick **"Manage everything on your Page"**, and also add **"Manage messaging & content on
   Instagram"** (choose the *API setup with Facebook login* option when it asks). If it asks for an app type
   instead, choose **Business**.
4. If it asks for a business portfolio, pick yours or skip.
5. In each use case press **Customize** and make sure these permissions are added (MIA asks for exactly these,
   and Facebook refuses the sign-in if one is missing):
   - `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, `pages_read_user_content`, `read_insights`,
     `business_management`
   - `instagram_basic`, `instagram_content_publish`, `instagram_manage_insights`, `instagram_manage_comments`
6. **Facebook Login settings** (under the use case, or Facebook Login › Settings): in **Valid OAuth Redirect URIs**
   paste `http://localhost:8765/api/business/meta/callback` and save.
7. **Leave the app in Development mode.** In development mode it works for you (the app's own admin) with all of
   those permissions, no App Review needed, and Facebook allows the plain `http://localhost` address only in
   development mode. Don't press "Go live".
8. **App settings › Basic**: copy the **App ID** and press Show to copy the **App Secret**.

### Connect it in MIA (2 minutes)
1. Maker Desk › Marketing › Channels › **Facebook & Instagram › Connect**.
2. Paste the App ID and App Secret, press Next. MIA keeps them sealed on this PC.
3. A Facebook tab opens: sign in, choose your business Page and its Instagram account when asked, and allow
   everything it lists.
4. The tab says how it went. If you manage more than one Page, press **Choose Page** on the Channels row.
5. The row now says **Connected**, with the Page's name.

**If Instagram says the account isn't allowed** (an "insufficient role" error): in the app dashboard, **App roles ›
Roles › Add people › Instagram Tester**, add your Instagram username, then accept the invite in Instagram
(Settings › Website permissions › Apps and websites › Tester invites) and press Connect again.

**If Facebook refuses the redirect address**, tell Claude: MIA can be given an HTTPS address for it.

---

## Part 2: Pinterest

### Before you start
1. **A Pinterest business account.** Convert yours (Settings › Account management › Convert to business) or make one
   at business.pinterest.com.
2. Make at least one board, or let MIA make **"Handmade work"** the first time it pins (you can change the board's
   name later in Settings: `modules.pinterest.board`).

### Make the app (about 10 minutes, then a wait)
1. Go to **developers.pinterest.com**, sign in with the business account, and open **My apps › Connect app**
   (or **Create app**).
2. Fill in the form: app name ("MIA for my shop"), what it does ("Posts my own handmade products' photos to my
   boards after I approve each one"), and your website or shop link. Submit it.
3. Pinterest reviews the request; you'll get an email when the app is approved for **Trial access**.
4. Open the app's page and, under **Redirect URIs**, add `http://localhost:8765/api/business/pinterest/callback`
   exactly as written (a single wrong character gives a "bad request" error). If Pinterest won't take an
   `http://localhost` address, tell Claude and MIA will be given an HTTPS one.
5. Copy the **App ID** and the **App secret key**.
6. **On Trial access**, Pinterest only lets an app write to its *sandbox*. On the app's page, generate a **sandbox
   access token** and copy it too. Pins MIA makes on Trial are visible only to you.

### Connect it in MIA
1. Maker Desk › Marketing › Channels › **Pinterest › Connect**.
2. Paste the App ID, the App secret and (on Trial) the sandbox token, press Next.
3. A Pinterest tab opens: sign in and press **Give access**. The tab says how it went; the row shows Connected and
   your access level.

### Getting Standard access (so Pins are public)
Pinterest asks for a short **screen-recorded video** showing the app working end to end. Once you've connected
MIA and made one Pin from it:
1. Record your screen: the Maker Desk, open a craft's folder, pick a photo, **Make A Post**, approve it for
   Pinterest, then show the Pin on Pinterest.
2. On the app's page press **Upgrade** (Standard access), attach the video and submit.
3. When it's granted, press **Connect** again in MIA (no sandbox token needed any more). New Pins are public from
   then on.

---

## Afterwards
- **Posting**: approved posts go out at their time on Facebook, Instagram and Pinterest. TikTok, Etsy and
  Marketplace stay ready-to-post packages for you.
- **Results**: each post's numbers are read once a day for 30 days and shown in its craft's folder under Content.
- **Comments**: Facebook and Instagram comments, Etsy reviews and customers' emails show under Marketing ›
  Customers Waiting On You.
- **Disconnect** any time from the same Channels row. Removing the app on developers.facebook.com or
  developers.pinterest.com also cuts MIA off.

Sources: [Meta: Create an app](https://developers.facebook.com/documentation/development/create-an-app),
[Meta: HTTPS for Facebook Login (localhost in development mode)](https://developers.facebook.com/blog/post/2018/06/08/enforce-https-facebook-login/),
[Pinterest: authentication](https://developers.pinterest.com/docs/getting-started/set-up-authentication-and-authorization/),
[Pinterest: Standard access walkthrough](https://community.pinterest.biz/t/standard-access-walkthrough-a-step-by-step-guide/52518).
