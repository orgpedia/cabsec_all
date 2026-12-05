# The AoB's top-level units as cells, per amendment (requirements.md in this folder). Reads only the states' output
# JSON (../aob-states_/output/) and the 1961 Rules (../aob-rules_/output/); writes output/cells.json,
# output/cells-review.json and output/cells-review.html (and cells-2004*, from series 271 on). Its code is in cells/ here: it imports nothing from docflow.
# Run aob-states_ first.

run := uv run --no-sync

.PHONY: all cells cells-2004 timeline site images page-images video linkcheck deploy deploy-direct indexnow test

all: cells cells-2004 timeline

cells:
	$(run) python -m cells src/cells.yml

# the same from the 2004 re-issue (series 271) on: output/cells-2004.json
cells-2004:
	$(run) python -m cells src/cells-2004.yml

# what the chart and the video read (ui-requirements U30): ui/timeline.json (from 1947); ui/timeline-2004.json is no longer read
timeline: cells cells-2004
	$(run) python -m cells.timeline src/cells.yml
	$(run) python -m cells.timeline src/cells-2004.yml

# the site, written into its repository (orgpedia/site.cabsec-aob, next to cabsec_all), which Cloudflare Pages serves
# at ministry-evolution.orgpedia.in (ui-requirements U63); make deploy publishes it
SITE ?= ../../../site.cabsec-aob
site:
	rsync -a --delete --exclude .DS_Store ui/people/ $(SITE)/people/
	rsync -a --exclude .DS_Store ui/assets/ $(SITE)/assets/
	rsync -a --delete --exclude .DS_Store ui/img/ $(SITE)/img/
	cp ui/index.html ui/engine.js ui/l-en.svg ui/timeline.json $(SITE)/
	$(run) python -m cells.site src/cells.yml $(SITE)

# the pictures the engine draws (ui-requirements U60, U71): ui/img/ (the chart's still picture, the previews), copied by
# make site; run on each update, after make timeline. Needs Playwright's Chrome once: uv run --with playwright playwright install chromium
images:
	$(run) --with playwright python -m cells.images ui

# publish the site (U63): commit and push its repository; Cloudflare Pages builds from main and serves it in a minute or two.
# Then, once it is live: make indexnow
deploy:
	cd $(SITE) && git pull --ff-only && git add -A && (git diff --cached --quiet || git commit -q -m "Update the site, $$(date +%F)") && git push
	@echo "Pushed. Cloudflare Pages deploys it in a minute or two; then: make indexnow"

# or upload the site straight to Cloudflare Pages, without git (Node and a Cloudflare login: npx wrangler login)
CF_PROJECT ?= site-cabsec-aob
deploy-direct:
	rsync -a --delete --exclude .git --exclude .github --exclude tools --exclude .DS_Store $(SITE)/ output/deploy/
	npx wrangler pages deploy output/deploy --project-name $(CF_PROJECT) --branch main --commit-dirty=true

# tell Bing which pages changed (U76): after the site is pushed and published
indexnow:
	$(run) python -m cells.indexnow

# every internal link and anchor of the built site (U36a)
linkcheck:
	$(run) python -m cells.linkcheck $(SITE)

# the amendments' page images (ui-requirements U49): WebP from the PDFs in ../aob-ammend_/input, made once (pages
# already made are kept); PAGES_LIMIT=500 makes at most that many in one run
page-images:
	$(run) python -m cells.pageimages src/cells.yml $(SITE)

# the 4:5 videos (ui-requirements U32), rendered from the site in headless Chrome (Playwright + ffmpeg): X at 2x
# (2:04, under X's 2:20), LinkedIn at 1.5x (2:44); an .srt of the captions beside each. Run make site first.
video:
	$(run) --with playwright python -m cells.video --site $(SITE) --speed 2 --out output/video/ministries-1947-2026-x.mp4
	$(run) --with playwright python -m cells.video --site $(SITE) --speed 1.5 --out output/video/ministries-1947-2026-linkedin.mp4

test:
	$(run) --with pytest pytest -q tests
