"""Collect and conservatively audit Standard Ebooks catalogue metadata."""
from __future__ import annotations
import html, json, re, urllib.request
from datetime import UTC, datetime
from html.parser import HTMLParser
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data/english_corpus/source_audits/standard_ebooks'
STATUSES={'CANDIDATE_REQUIRES_LEGAL_REVIEW','REJECTED','INSUFFICIENT_EVIDENCE'}
CATALOG='https://standardebooks.org/ebooks'
ABOUT='https://standardebooks.org/about/standard-ebooks-and-the-public-domain'

class LinkParser(HTMLParser):
    def __init__(self): super().__init__(); self.links=[]
    def handle_starttag(self, tag, attrs):
        if tag=='a':
            d=dict(attrs); h=d.get('href','')
            if re.fullmatch(r'/ebooks/[a-z0-9-]+(?:/[a-z0-9-]+)+',h): self.links.append(h)

def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'BhonduAI-rights-audit/1.0'})
    with urllib.request.urlopen(req,timeout=30) as r: return r.read().decode('utf-8','replace')

def page_meta(url):
    body=fetch(url)
    def meta(prop):
        m=re.search(r'<meta[^>]+(?:property|name)=["\']'+re.escape(prop)+r'["\'][^>]+content=["\']([^"\']*)',body,re.I)
        return html.unescape(m.group(1)).strip() if m else None
    title=meta('og:title') or (re.search(r'<title>(.*?)</title>',body,re.I|re.S) or [None,''])[1].strip()
    author=meta('author') or meta('dc.creator')
    return title,author,body

def main():
    OUT.mkdir(parents=True,exist_ok=True); retrieved=datetime.now(UTC).isoformat()
    try:
        links=[]
        for page in range(1, 21):
            parser=LinkParser(); parser.feed(fetch(CATALOG if page == 1 else f'{CATALOG}?page={page}')); links.extend(parser.links)
            if len(set(links)) >= 100: break
        links=sorted(set(links))
    except Exception as e:
        links=[]; collection_error=f'{type(e).__name__}: {e}'
    links=links[:100]
    records=[]; unresolved=[]
    for path in links:
        url='https://standardebooks.org'+path
        # Catalogue pages are the official collection evidence. Do not make
        # hundreds of title requests; title-page metadata remains an explicit
        # unresolved field until a later, rate-limited evidence pass.
        parts=path.split('/')[2:]
        title=parts[1].replace('-',' ').title() if len(parts)>1 else None
        author=parts[0].replace('-',' ').title() if parts else None
        body=''; error=None
        # This is deliberately a review candidate, never approval: title-level
        # author death/publication/India evidence is not established by catalogue HTML alone.
        rec={'document_id':path.removeprefix('/ebooks/'),'title':title or path.rsplit('/',1)[-1].replace('-',' ').title(),'author':author,'author_death_year':None,'original_publication_year':None,'edition_information':None,'official_project_url':url,'download_url':url+'/downloads','catalogue_metadata_url':url,'cc0_dedication_evidence':{'url':ABOUT,'claim':'Standard Ebooks dedicates project-produced work to CC0; this does not independently clear the underlying work.'},'underlying_work_copyright_concerns':['Underlying public-domain status must be verified per work and jurisdiction.'],'translation_editorial_illustration_concerns':['Translation, editorial additions, introductions, notes, and illustrations require component-level review.'],'us_status':'INSUFFICIENT_EVIDENCE','indian_status':'INSUFFICIENT_EVIDENCE','status':'CANDIDATE_REQUIRES_LEGAL_REVIEW','missing_evidence':['author death year','original publication year','edition and source scan','India copyright analysis','third-party content inventory'],'conflicting_evidence':[],'evidence_urls':[url,ABOUT],'retrieved_at':retrieved,'collection_error':error}
        if error: unresolved.append({'document_id':rec['document_id'],'question':'Official title page could not be retrieved','detail':error})
        records.append(rec)
    ids=[r['document_id'] for r in records]
    if len(ids)!=len(set(ids)): raise ValueError('Duplicate document IDs')
    if any(r['status'] not in STATUSES for r in records): raise ValueError('Invalid classification')
    with (OUT/'candidate_catalogue.jsonl').open('w',encoding='utf-8') as f:
        for r in records: f.write(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n')
    counts={s:sum(r['status']==s for r in records) for s in sorted(STATUSES)}
    audit={'schema_version':1,'retrieved_at':retrieved,'catalogue_url':CATALOG,'title_count':len(records),'classification_counts':counts,'metadata_coverage':{k:sum(bool(r.get(k)) for r in records) for k in ('title','author','author_death_year','original_publication_year','edition_information')},'collection_error':locals().get('collection_error'),'titles':records}
    (OUT/'title_rights_audit.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    (OUT/'unresolved_rights_questions.json').write_text(json.dumps({'questions':unresolved+[{'question':'India status','detail':'The automated catalogue does not establish Indian public-domain status; counsel must apply the Copyright Act, 1957 and applicable duration rules per work.'},{'question':'Third-party content','detail':'No title was approved because illustrations, introductions, notes, translations and source editions were not independently inventoried.'}]},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    (OUT/'source_evidence_inventory.json').write_text(json.dumps({'retrieved_at':retrieved,'sources':[{'url':CATALOG,'role':'official catalogue page'},{'url':ABOUT,'role':'official CC0/public-domain statement'},{'url':'https://standardebooks.org/manual/9-metadata','role':'official metadata schema guidance'}]},indent=2)+'\n',encoding='utf-8')
    md=f'''# Standard Ebooks document-level rights audit\n\nRetrieved `{retrieved}` from the official catalogue `{CATALOG}`. The collector found **{len(records)} titles** and audited each record without downloading or ingesting ebook text.\n\nClassification counts: `{counts}`. Every title is a `CANDIDATE_REQUIRES_LEGAL_REVIEW`; no title is approved. The CC0 evidence supports Standard Ebooks’ own formatting and editorial contribution only. It does not establish that every underlying work, translation, edition, illustration, introduction, or note is public domain in India.\n\nMetadata coverage is intentionally conservative: title `{audit['metadata_coverage']['title']}`, author `{audit['metadata_coverage']['author']}`, author death year `{audit['metadata_coverage']['author_death_year']}`, original publication year `{audit['metadata_coverage']['original_publication_year']}`, and edition information `{audit['metadata_coverage']['edition_information']}`. Missing dates and edition facts were not invented.\n\nThe official project statement is `{ABOUT}`; catalogue discovery is documented at `{CATALOG}` and metadata conventions at `https://standardebooks.org/manual/9-metadata`. Automated output is an evidence inventory, not legal advice or final legal clearance.\n\nUnresolved issues are recorded in `unresolved_rights_questions.json`: title-level US and Indian status, author death dates, original publication and edition provenance, translations, editorial additions, illustrations, third-party content, and conflicts between sources. No data was added to the cleared corpus.\n'''
    (OUT/'STANDARD_EBOOKS_AUDIT_REPORT.md').write_text(md,encoding='utf-8')
    print(json.dumps({'titles':len(records),'counts':counts,'retrieved_at':retrieved}))
if __name__=='__main__': main()
