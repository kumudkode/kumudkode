"""Generate public-only GitHub activity, accessible README tables and SVG snapshots."""
import collections
import datetime as dt
import html
import json
import os
from pathlib import Path
import re
import time
import urllib.parse as u
import urllib.request as req

ROOT = Path(__file__).resolve().parents[1]
USER = 'kumudkode'
FEATURED = ['CareConnect','maze-runner','Shell-Utility-Toolkit','Portfolio']


def api(path, **params):
    url = 'https://api.github.com/' + path + ('?' + u.urlencode(params) if params else '')
    headers = {'Accept':'application/vnd.github+json','User-Agent':'kumudkode-public-profile','X-GitHub-Api-Version':'2022-11-28'}
    token = os.environ.get('PROFILE_READ_TOKEN') or os.environ.get('GITHUB_TOKEN')
    if token:
        headers['Authorization'] = 'Bearer ' + token
    with req.urlopen(req.Request(url,headers=headers),timeout=30) as r:
        return json.load(r)


def search(kind, query):
    # Fail closed rather than publish misleading counts from an incomplete search.
    items = []
    for page in range(1,11):
        response = api('search/'+kind, q=query, per_page=100, page=page)
        total = response['total_count']
        if response.get('incomplete_results') or total > 1000:
            raise RuntimeError('Incomplete search or search cap exceeded; prior snapshot retained: '+kind)
        items.extend(response['items'])
        if len(items) >= total or len(response['items']) < 100:
            if len(items) != total:
                raise RuntimeError('Search changed during pagination; retry later')
            return items
        time.sleep(.5)
    raise RuntimeError('Search pagination exceeded')


def repo_of_pr(p):
    return p['repository_url'].split('/repos/',1)[1]


def collect():
    today = dt.datetime.now(dt.timezone.utc).date()
    since = today-dt.timedelta(days=365)
    base = f'is:pr is:public author:{USER} created:>{since}'
    pulls = search('issues',base)
    merged = search('issues',base+' is:merged')
    commits = search('commits',f'is:public author:{USER} author-date:>{since}')
    merged_ids = {p['id'] for p in merged}
    if not merged_ids.issubset({p['id'] for p in pulls}):
        raise RuntimeError('PR search snapshots inconsistent')
    repos = collections.defaultdict(lambda: {'commits':0,'prs':0,'merged':0,'open':0,'closed':0})
    for c in commits:
        if c['repository'].get('private') is not False:
            raise RuntimeError('Unexpected non-public commit result')
        repos[c['repository']['full_name']]['commits'] += 1
    pr_rows=[]
    for p in pulls:
        name=repo_of_pr(p)
        state='Merged' if p['id'] in merged_ids else ('Open' if p['state']=='open' else 'Closed, unmerged')
        row=repos[name]; row['prs']+=1; row[{'Merged':'merged','Open':'open','Closed, unmerged':'closed'}[state]]+=1
        # No PR body, title, email or commit message is copied.
        pr_rows.append({'repo':name,'number':p['number'],'url':p['html_url'],'state':state,'created':p['created_at']})
    rows=[{'repo':n,**v} for n,v in sorted(repos.items(),key=lambda nv:(-nv[1]['merged'],-nv[1]['prs'],-nv[1]['commits'],nv[0].lower()))]
    langs=[]
    for name in FEATURED:
        full=USER+'/'+name
        meta=api('repos/'+full)
        if meta.get('private') is not False:
            raise RuntimeError('Featured repository not public')
        values=api('repos/'+full+'/languages')
        total=sum(values.values())
        langs.append({'repo':full,'languages':[{'name':k,'bytes':v,'percent':round(100*v/total,1)} for k,v in sorted(values.items(),key=lambda kv:-kv[1])] if total else []})
    return {'updated':str(today),'since':str(since),'counts':{'commits':len(commits),'prs':len(pulls),'merged':len(merged),'repositories':len(rows)},'repos':rows,'pulls':sorted(pr_rows,key=lambda p:p['created'],reverse=True),'languages':langs}


def esc(value):return html.escape(str(value),quote=True)
def md(value):return str(value).replace('|','\\|').replace('[','\\[').replace(']','\\]').replace('\n',' ')
def repo_link(n):return f'[{md(n)}](https://github.com/{u.quote(n,safe="/")})'


def render(data):
    rows=data['repos']; pulls=data['pulls']; counts=data['counts']; updated=data['updated']
    lines=[f"**Snapshot: {updated} UTC** · public activity after {data['since']}.", '', '| Repository | Commits | PRs | Merged | Open | Closed unmerged |','| :--- | ---: | ---: | ---: | ---: | ---: |']
    for r in rows: lines.append(f"| {repo_link(r['repo'])} | {r['commits']} | {r['prs']} | {r['merged']} | {r['open']} | {r['closed']} |")
    if not rows:lines.append('| No matching public activity | 0 | 0 | 0 | 0 | 0 |')
    lines += ['', '<details><summary>Recent pull requests and merge status</summary>', '', '| Repository / PR | Status | Opened |','| :--- | :--- | :--- |']
    for p in pulls[:20]:lines.append(f"| [{md(p['repo'])} #{p['number']}]({p['url']}) | {p['state']} | {p['created'][:10]} |")
    if not pulls: lines.append('| No matching public pull requests | — | — |')
    lines += ['', '[View all public authored pull requests ↗](https://github.com/pulls?q=is%3Apr+is%3Apublic+author%3Akumudkode)', '', '</details>', '', '<sub>Commits are GitHub-search-indexed authored commits on default branches; PRs are authored in this period and classified by current status. Merged is a subset of PRs. Counts are not hours or lines written.</sub>']
    lang=['| Project | Repository language mix |','| :--- | :--- |']
    for r in data['languages']:
        language=' · '.join(f"{md(x['name'])} {x['percent']:g}%" for x in r['languages']) or 'No detected languages'
        lang.append(f"| {repo_link(r['repo'])} | {language} |")
    card=svg_summary(counts, updated)
    readme=(ROOT/'README.md').read_text()
    for tag,body in [('ACTIVITY','\n'.join(lines)),('LANGUAGES','\n'.join(lang))]:
        pattern=rf'<!-- {tag}:START -->.*?<!-- {tag}:END -->'
        readme,n=re.subn(pattern,lambda m:f'<!-- {tag}:START -->\n{body}\n<!-- {tag}:END -->',readme,flags=re.S)
        if n!=1:raise RuntimeError(f'Missing or duplicate marker {tag}')
    # Build all output in memory before replacing files.
    return {'README.md':readme,'assets/contribution-summary.svg':card,'docs/activity.json':json.dumps(data,indent=2)+'\n'}


def svg_summary(counts=None, updated=None):
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="200" viewBox="0 0 900 200" role="img" aria-label="Public contribution snapshot">','<rect x="1" y="1" width="898" height="198" rx="14" fill="#090909" stroke="#383838"/>','<g font-family="Arial, Helvetica, sans-serif">','<text x="27" y="31" fill="#b0b0b0" font-size="12" letter-spacing="2">PUBLIC ACTIVITY / 365 DAYS</text>']
    for i,(key,label) in enumerate([('commits','COMMITS'),('prs','PULL REQUESTS'),('merged','MERGED PRS'),('repositories','REPOS TOUCHED')]):
        x=27+i*221
        if i:parts.append(f'<path d="M{x-18} 57V151" stroke="#333"/>')
        v='—' if counts is None else f'{counts[key]:,}'
        parts.append(f'<g><text x="{x}" y="112" fill="#f5f5f5" font-size="44" font-weight="bold">{esc(v)}</text><text x="{x}" y="139" fill="#aaa" font-size="12" letter-spacing="1">{label}</text><animate attributeName="opacity" from="0.1" to="1" dur=".6s" begin="{i*.12}s" fill="freeze"/></g>')
    status=f'REFRESHED {updated} UTC' if updated else 'AWAITING FIRST SUCCESSFUL DATA REFRESH'
    parts.append(f'<path d="M27 160H873" stroke="#292929"/><text x="27" y="180" font-size="10" fill="#aaa" letter-spacing="1">{status}</text></g></svg>')
    return ''.join(parts)


if __name__=='__main__':
    for path,content in render(collect()).items():
        (ROOT/path).write_text(content,encoding='utf-8')
