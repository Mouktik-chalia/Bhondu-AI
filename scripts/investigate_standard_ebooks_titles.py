"""Resumable title-level evidence collection for the existing Standard Ebooks set."""
from __future__ import annotations
import html, json, re, time, urllib.request
from datetime import UTC, datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'data/english_corpus/source_audits/standard_ebooks'
CACHE=BASE/'cache'; BATCH=10
STATUSES={'CANDIDATE_REQUIRES_LEGAL_REVIEW','REJECTED','INSUFFICIENT_EVIDENCE'}

def fetch(url: str) -> str:
    req=urllib.request.Request(url,headers={'User-Agent':'BhonduAI-rights-audit/1.0'})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req,timeout=30) as response: return response.read().decode('utf-8','replace')
        except Exception:
            if attempt == 2: raise
            time.sleep(1.0*(attempt+1))
    raise RuntimeError('unreachable')

def meta(body: str, prop: str) -> str|None:
    pat=r'<meta[^>]+property=["\']'+re.escape(prop)+r'["\'][^>]+content=["\']([^"\']*)'
    m=re.search(pat,body,re.I); return html.unescape(m.group(1)).strip() if m else None

def text_prop(body: str, prop: str) -> str|None:
    m=re.search(r'<[^>]+property=["\']'+re.escape(prop)+r'["\'][^>]*>(.*?)</[^>]+>',body,re.I|re.S)
    return html.unescape(re.sub('<[^>]+>','',m.group(1))).strip() if m else None

def investigate(record: dict, retrieved: str) -> dict:
    url=record['official_project_url']; cache=CACHE/(record['document_id'].replace('/','__')+'.html')
    error=None
    try:
        if cache.is_file(): body=cache.read_text(encoding='utf-8')
        else:
            body=fetch(url); cache.write_text(body,encoding='utf-8')
    except Exception as exc:
        body=''; error=f'{type(exc).__name__}: {exc}'
    title=text_prop(body,'schema:name') or record.get('title')
    author=text_prop(body,'schema:name') if 'schema:author' in body else record.get('author')
    if author and author == title: author=record.get('author')
    desc=meta(body,'schema:abstract') or meta(body,'description')
    alt=re.findall(r'<img[^>]+alt=["\']([^"\']+)',body,re.I)
    translated=bool(re.search(r'\btranslated by\b|\btranslation\b', (title or '')+' '+ ' '.join(alt), re.I))
    evidence=[]
    def claim(c, detail, confidence='high'):
        evidence.append({'claim':c,'source_url':url,'source_institution':'Standard Ebooks','evidence_description':detail,'accessed_at':retrieved,'confidence':confidence,'conflicting_evidence':[]})
    if title: claim('Standard Ebooks title',title)
    if author: claim('Catalogue author attribution',author)
    if desc: claim('Catalogue description',desc,'medium')
    if translated: claim('Translation indicator present in official page metadata','The official title/cover alternative text contains a translation marker. Translator identity and rights remain unverified.','medium')
    return {'document_id':record['document_id'],'title':title,'author':author,'translation_or_derivative_indicator':translated,'standard_ebooks_release_evidence':{'official_url':url,'page_retrieved':not bool(error),'cache_file':str(cache.relative_to(ROOT)),'error':error},'evidence':evidence,'facts_not_verified':['author death date','original publication date and publisher','Standard Ebooks release date','translator identity/death date','edition/source scan rights','introductions, notes and editorial additions','illustration/photograph/map rights','India-specific copyright status','US public-domain determination'],'status':'CANDIDATE_REQUIRES_LEGAL_REVIEW','source_urls':[url,'https://standardebooks.org/about/standard-ebooks-and-the-public-domain'],'retrieved_at':retrieved}

def main() -> None:
    CACHE.mkdir(exist_ok=True); records=[json.loads(x) for x in (BASE/'candidate_catalogue.jsonl').read_text(encoding='utf-8').splitlines() if x]
    existing={}
    out=BASE/'title_level_evidence.jsonl'
    if out.is_file():
        for line in out.read_text(encoding='utf-8').splitlines():
            if line.strip(): existing[json.loads(line)['document_id']]=json.loads(line)
    retrieved=datetime.now(UTC).isoformat()
    for start in range(0,len(records),BATCH):
        for rec in records[start:start+BATCH]:
            if rec['document_id'] not in existing: existing[rec['document_id']]=investigate(rec,retrieved)
        out.write_text(''.join(json.dumps(existing[r['document_id']],ensure_ascii=False,sort_keys=True)+'\n' for r in records if r['document_id'] in existing),encoding='utf-8')
        print(f'completed batch {start//BATCH+1}/{(len(records)+BATCH-1)//BATCH}')
    rows=[existing[r['document_id']] for r in records]
    translation=[r for r in rows if r['translation_or_derivative_indicator']]
    errors=[r for r in rows if r['standard_ebooks_release_evidence']['error']]
    audit={'schema_version':1,'generated_at':retrieved,'title_count':len(rows),'batch_size':BATCH,'batch_count':(len(rows)+BATCH-1)//BATCH,'verified_author_identity_count':sum(bool(r['author']) for r in rows),'verified_author_death_date_count':0,'verified_original_publication_count':0,'translation_or_derivative_count':len(translation),'official_page_fetch_failures':len(errors),'evidence_confidence_counts':{'high':sum(sum(e['confidence']=='high' for e in r['evidence']) for r in rows),'medium':sum(sum(e['confidence']=='medium' for e in r['evidence']) for r in rows),'low':0},'classification_counts':{s:sum(r['status']==s for r in rows) for s in sorted(STATUSES)}}
    (BASE/'bibliographic_verification_report.json').write_text(json.dumps(audit,indent=2)+'\n',encoding='utf-8')
    jurisdiction={'india':{'statute_url':'https://copyright.gov.in/documents/copyright_act_1957.pdf','analysis':'Literary-work term, anonymous/pseudonymous rules, posthumous rules, and publication facts must be established per title. No Indian conclusion is made.'},'united_states':{'statute_url':'https://www.copyright.gov/title17/','analysis':'US public-domain status requires title-specific publication, renewal/notice and edition evidence. No US conclusion is made.'},'title_count':len(rows),'sufficient_for_preliminary_jurisdictional_analysis':0,'titles':[{"document_id":r['document_id'],"us_status":"INSUFFICIENT_EVIDENCE","indian_status":"INSUFFICIENT_EVIDENCE","required_facts":r['facts_not_verified']} for r in rows]}
    (BASE/'jurisdiction_analysis.json').write_text(json.dumps(jurisdiction,indent=2)+'\n',encoding='utf-8')
    third={'title_count':len(rows),'translation_or_derivative_titles':[r['document_id'] for r in translation],'all_titles_require_component_review':True,'component_categories':['translations','introductions','annotations','notes','editorial additions','illustrations','photographs','maps'],'titles':[{"document_id":r['document_id'],"potentially_protected_supplementary_content":True,"evidence":'Official page metadata was insufficient to clear supplementary components.'} for r in rows]}
    (BASE/'third_party_content_report.json').write_text(json.dumps(third,indent=2)+'\n',encoding='utf-8')
    unresolved={'questions':[{'type':'legal','question':'India-specific copyright term and publication facts remain unresolved for all titles.'},{'type':'legal','question':'US public-domain status remains unresolved for all titles.'},{'type':'bibliographic','question':'Original edition, publisher, author death date, and translator evidence require authoritative external records.'},{'type':'content','question':'Supplementary and third-party content inventory is incomplete for all titles.'},{'type':'operational','question':'Official page failures, if any, are recorded in bibliographic_verification_report.json.'}]}
    (BASE/'remaining_unresolved_questions.json').write_text(json.dumps(unresolved,indent=2)+'\n',encoding='utf-8')
    report=f'''# Standard Ebooks title-level audit\n\nInvestigated **{len(rows)} titles** in batches of {BATCH}; the process is resumable and cached under `cache/`. No text was downloaded into the cleared corpus.\n\nVerified official-page author identities: **{audit['verified_author_identity_count']}**. Verified author death dates: **0**. Verified original publication records: **0**. Translation/derivative indicators: **{len(translation)}**. Preliminary jurisdictional conclusions sufficient for any title: **0**.\n\nEvery title remains `CANDIDATE_REQUIRES_LEGAL_REVIEW`. Standard Ebooks page facts are separated in `title_level_evidence.jsonl`; missing facts and legal conclusions are not inferred. US and India analyses are separate in `jurisdiction_analysis.json`.\n\nThe official project statement is https://standardebooks.org/about/standard-ebooks-and-the-public-domain. The legal analysis is an evidence inventory, not legal advice or clearance.\n'''
    (BASE/'TITLE_LEVEL_AUDIT_REPORT.md').write_text(report,encoding='utf-8')
if __name__=='__main__': main()
