# CoreFetch

[العربية](README.ar.md) · [Web store](https://corefetch.siwane.xyz/) · [Suggest an app](https://github.com/elhizazi1/CoreFetch-Community/issues/new?template=suggest.yml)

CoreFetch is a free, independent catalog of Android apps that work with [Shizuku](https://shizuku.rikka.app/). Every listed app is classified from its own APK: the manifest and the compiled code are inspected, and repository topics are only used to discover projects. The catalog links to each publisher's own release; CoreFetch does not host APKs.

## What is in this repository

| Part | Where | What it does |
| --- | --- | --- |
| Scanner bot | `bot.py`, `*.py`, `ops/` | Discovers repositories, downloads stable APKs, checks signatures and Shizuku usage, writes the catalog. |
| Web store | `site/` | Static store pages (list, details, usage, about, contact, privacy) built on the catalog. |
| Worker | `cloudflare/` | Cloudflare Worker and D1: serves the site, watches releases, dispatches scans, optional moderation panel. |
| Contract tool | `tools/catalog_contract.py` | Compares two catalogs and fails if a key or field was lost. |
| Tests | `tests/`, `cloudflare/worker/*.test.mjs` | Python and Node test suites run on every push. |

Published data lives on the `shizuku-catalog-data` branch (written by GitHub Actions only). `main` holds the code.

## The catalog format

`public/catalog.json` has the keys `schemaVersion`, `generatedAt`, `apps` and `providers`. App identity is the pair `package` and `distribution`. Field names are a stable contract used by the Android app: they are never renamed, and `tools/catalog_contract.py compare OLD NEW` is the judge.

```bash
python tools/catalog_contract.py describe public/catalog.json
python tools/catalog_contract.py compare old.json new.json   # exit 1 on a breaking change
```

## How Shizuku apps are classified

1. The release APK is downloaded and its manifest is read (`ShizukuProvider`, Shizuku API permissions).
2. The compiled code is searched for real Shizuku calls (permission request, binder, user service).
3. Matching source code is used as supporting evidence.
4. The result is `mandatory`, `optional`, `secondary`, or it is held for review. An app that only bundles the library without using it is not listed.

Role declarations are accepted from the publisher's `shizu_store.json` (only when usage is verified) or from a reviewed community submission (see below).

## Suggest an app

Open an issue in [CoreFetch-Community](https://github.com/elhizazi1/CoreFetch-Community). After the owner approves it with `/approve https://github.com/OWNER/REPO [mandatory|optional|secondary]`, the bot scans it first. When the owner states the dependency type, it is recorded as a human review.

## Develop

```bash
python -m pip install -r requirements.txt
COREFETCH_VERIFY_APK_SIGNATURE=0 python -m unittest discover -s tests -q
node --test tests/*.test.cjs cloudflare/worker/*.test.mjs
```

Never commit tokens, `.env` or `.dev.vars` files. Secrets belong in GitHub Actions secrets and Cloudflare Worker secrets only.

## License

No license file has been added yet. Until one is added, all rights are reserved by the author.
