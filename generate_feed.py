
name: Update FM4 Podcast Feed

on:
  schedule:
    # Daily FM4 feed update
    - cron: '0 16 * * *'

    # Monthly repository heartbeat
    - cron: '17 16 1 * *'

  workflow_dispatch:

permissions:
  contents: write
  pages: write
  id-token: write

jobs:

  # JOB 1: Generate and upload the podcast feed
  build:
    runs-on: ubuntu-latest

    steps:
      - name: Check out repository
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.x"

      - name: Install Playwright
        run: |
          pip install playwright
          playwright install chromium --with-deps

      - name: Generate FM4 podcast feed
        run: |
          python generate_feed.py

      - name: Monthly repository heartbeat
        if: github.event_name == 'schedule' && github.event.schedule == '17 16 1 * *'
        run: |
          mkdir -p .github
          date -u +"Last automated heartbeat: %Y-%m-%d %H:%M:%S UTC" > .github/heartbeat.txt

          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"

          git add .github/heartbeat.txt
          git commit -m "Monthly repository heartbeat"
          git push

      - name: Configure GitHub Pages
        uses: actions/configure-pages@v5

      - name: Upload feed
        uses: actions/upload-pages-artifact@v4
        with:
          name: github-pages
          path: "."

  # JOB 2: Deploy after the build job has finished
  deploy:
    needs: build
    runs-on: ubuntu-latest

    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}

    steps:
      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@v4
