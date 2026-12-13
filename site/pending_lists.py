"""Queue and no-stable-APK lists for the store page. Display data only, never catalog.json."""
import json
import re
from pathlib import Path

PAYLOAD = re.compile(r'(<script type="application/json" id="cfPendingData">)([^<]*(?:<(?!/script>)[^<]*)*)(</script>)')
SLUG = re.compile(r'^[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}$')
LIMIT = 500
# Repositories without an APK are mostly libraries or lists, so they are not shown by default.
SHOW_NO_APK = False
SHOW_QUEUE = False


def _text(value, limit):
    return ' '.join(value.split())[:limit] if isinstance(value, str) else ''


def build(state, apps):
    published = {str(a.get('repository', '')).casefold() for a in apps}
    repos = [r for r in (state.get('repos') or {}).values() if isinstance(r, dict)]
    known = {str((r.get('repo') or {}).get('name', '')).casefold() for r in repos if r.get('state')}
    queue, seen = [], set()
    for slug in (state.get('githubDocs') or {}).get('queue') or []:
        key = str(slug).casefold()
        if not SLUG.match(str(slug)) or key in published or key in known or key in seen:
            continue
        seen.add(key)
        queue.append({'package': 'repo:' + key, 'repository': slug, 'name': slug.split('/')[1]})
    no_apk = []
    for row in repos:
        info = row.get('repo') or {}
        name = str(info.get('name', ''))
        topics = [str(t).casefold() for t in info.get('topics') or []]
        if (row.get('state') != 'no_release_apk' or 'shizuku' not in topics or not SLUG.match(name)
                or name.casefold() in published):
            continue
        stars = info.get('githubStars')
        no_apk.append({'package': 'repo:' + name.casefold(), 'repository': name, 'name': name.split('/')[1],
                       'shortDescription': _text(info.get('description'), 280),
                       'githubStars': stars if isinstance(stars, int) and stars >= 0 else 0,
                       'license': _text(info.get('license'), 60)})
    no_apk.sort(key=lambda r: (-r['githubStars'], r['repository'].casefold()))
    queue.sort(key=lambda r: r['repository'].casefold())
    return {'queueApps': queue[:LIMIT] if SHOW_QUEUE else [], 'noApkApps': no_apk[:LIMIT] if SHOW_NO_APK else []}


def augment(html, lists):
    match = PAYLOAD.search(html)
    if not match or not match[2].strip():
        return html
    data = json.loads(match[2])
    data.update(lists)
    safe = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
    return html[:match.start(2)] + safe + html[match.end(2):]


def augment_files(public, state, apps):
    lists = build(state, apps)
    for name in ('index.html', 'details.html'):
        path = Path(public) / name
        if path.is_file():
            path.write_text(augment(path.read_text(encoding='utf-8'), lists), encoding='utf-8')
    return {k: len(v) for k, v in lists.items()}
