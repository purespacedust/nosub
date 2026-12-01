# UNSUBSCRIBE ($NOSUB)

**Pay forever. Own nothing.** Subscription-economy satire for a pre-launch Solana meme coin project. The proposed launch venue is Pump.fun. No token, sale or trading link is provided. Cancel everything.

## Build and test

Install Python 3, ImageMagick and the DejaVu Sans fonts. The project requires no Python packages, JavaScript package manager or paid API.

```sh
python3 -m unittest discover -s tests
python3 scripts/build.py
python3 scripts/telegram.py --dry-run
python3 -m http.server 8000 --directory dist
```

Open http://localhost:8000. Use `python3 scripts/build.py --date YYYY-MM-DD` to reproduce a specific UTC edition. The generator pairs editorial templates with everyday products for 361 distinct daily headlines before cycling. The published edition is updated on each successful Pages deployment. GitHub may delay or skip scheduled runs.

### Original logo

Put the original image, byte for byte, at `site/assets/logo.<extension>` using its original format. Supported formats are PNG, JPEG, WebP, SVG, AVIF and GIF. Keep one logo file. The build copies it directly and the header displays it at its original aspect ratio. The header uses the project name while the image is unavailable.

## Enable GitHub Pages

1. Merge the reviewed PR into `main`.
2. In [Settings → Pages](https://github.com/purespacedust/nosub/settings/pages), set **Build and deployment → Source** to **GitHub Actions**.
3. In **Settings → Secrets and variables → Actions → Variables**, add repository variable `PAGES_ENABLED` with value `true`.
4. In **Actions → NOSUB site and daily satire → Run workflow**, select `main`. Confirm that the `pages` job succeeds and open the deployment URL shown for the `github-pages` environment. The expected project URL is https://purespacedust.github.io/nosub/.
5. Future pushes to `main` and the daily schedule refresh the site. Remove `PAGES_ENABLED` to stop future deployments.

## Configure Telegram

1. In Telegram, create a bot through [@BotFather](https://t.me/BotFather). Keep its token private.
2. Add the bot as an administrator to the intended channel and grant **Post Messages**. Use the public channel username (for example `@your_channel`) or the numeric `-100…` ID of a private channel.
3. In **Settings → Secrets and variables → Actions → Secrets**, create repository secrets `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`. Scope the bot to the intended channel and rotate the token if exposed.
4. When ready for live channel posts, set repository variable `TELEGRAM_ENABLED` to `true`. The first attempt of each scheduled run can send a single image and caption at approximately 14:17 UTC. Pull requests, pushes, manual runs and reruns skip live Telegram posting. Remove the variable to pause. The dry run in every build previews the caption without credentials or network access.
5. Check the first scheduled run and verify the post in Telegram. If a delivery is uncertain, check the channel before sending anything manually.

GitHub Pages, standard GitHub-hosted runners for public repositories and the Telegram Bot API can be used without a paid API or recurring service subscription. Use GitHub's published limits and terms for your account.

## Launch disclosures

The website and scheduled content do not use wallets, place trades, generate trading volume or spend funds. Before approving a launch, verify the allocation, the lock and vesting method, and Pump.fun's effective creator trading fee and recipients. Update the public disclosures with verified terms and on-chain evidence when applicable.
