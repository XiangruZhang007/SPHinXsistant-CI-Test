"""Exact per-question reviewed overlays; no semantic inference or rank selection.

Inputs are verified native source selections/proofs plus bounded supplemental
build-file proofs. Historical Root stays pinned to its immutable original view.
"""
from copy import deepcopy
from pathlib import Path
import base64, hashlib, re
from . import admission_evidence as evidence, upstream_provenance as source
from .corpus_snapshot import digest

APPROVAL = 'STEP98_6A_USER_APPROVED_NINE_SUCCESSORS'
MAX_SUPPLEMENTAL_BYTES = 2 * 1024 * 1024

def validate_overlay(document, originals, spec):
    cfg = document['applicability']
    evidence.need(isinstance(cfg, dict) and set(cfg) == {'original_guards','successors'}
        and isinstance(cfg['original_guards'],dict) and set(cfg['original_guards']) == set(originals)
        and isinstance(cfg['successors'],list) and len(cfg['successors']) <= 32, 'INVALID_REFERENCE_OVERLAY')
    def guards(value):
        evidence.need(isinstance(value,dict) and bool(value) and len(value)<=16, 'INVALID_REFERENCE_GUARDS')
        for path, sha in value.items():
            parts = path.split('/') if isinstance(path,str) else []
            evidence.need(len(parts)>=3 and parts[:2] in (['repos','SPHinXsim'],['repos','SPHinXsys'])
                and all(p not in ('','.','..') for p in parts)
                and (isinstance(sha,str) and re.fullmatch('[0-9a-f]{64}',sha) or
                     isinstance(sha,list) and 1<=len(sha)<=16 and len(set(sha))==len(sha)
                     and all(isinstance(s,str) and re.fullmatch('[0-9a-f]{64}',s) for s in sha)),
                'INVALID_REFERENCE_GUARDS')
    for value in cfg['original_guards'].values(): guards(value)
    for row in cfg['successors']:
        evidence.need(isinstance(row,dict) and set(row)=={'question_id','reference_revision','supersedes_reference_sha256',
            'requirements','guards','approval','evidence_limitations'} and row['question_id'] in originals
            and row['approval']==APPROVAL and isinstance(row['reference_revision'],str) and bool(row['reference_revision'])
            and isinstance(row['evidence_limitations'],str) and bool(row['evidence_limitations']), 'INVALID_REFERENCE_SUCCESSOR')
        old = originals[row['question_id']]
        # Critical migrations require evidence-unit correspondence beyond this adapter.
        evidence.need(not old['critical'], 'CRITICAL_SUCCESSOR_REQUIRES_UNIT_REVIEW')
        evidence.need(row['supersedes_reference_sha256']==digest(old), 'REFERENCE_PREDECESSOR_MISMATCH')
        guards(row['guards'])
        effective = {k:v for k,v in document.items() if k != 'applicability'}
        effective['schema_version']=1; effective=deepcopy(effective)
        next(q for q in effective['questions'] if q['id']==old['id'])['requirements']=row['requirements']
        evidence.validate(effective,spec)
        evidence.need({r['path'] for r in row['requirements']} <= set(row['guards']), 'REFERENCE_GUARD_COVERAGE_MISSING')
    for qid, row in originals.items():
        evidence.need({r['path'] for r in row['requirements']} <= set(cfg['original_guards'][qid]),
                      'REFERENCE_GUARD_COVERAGE_MISSING')


def supplemental(checkout, paths):
    """Capture only declared dependency files outside the selected Corpus."""
    result = {}
    for repo in ('SPHinXsys','SPHinXsim'):
        relevant = [p for p in sorted(paths) if p.startswith('repos/'+repo+'/')]
        if not relevant: continue
        root=Path(checkout)/'repos'/repo
        commit=source._git(root,'rev-parse','HEAD').decode().strip()
        proof={'repository':repo,'url':source.REPOSITORIES[repo],'commit':commit,
            'commit_raw':source._encoded(source._git(root,'cat-file','commit',commit)),'trees':{}}
        selection=[]; sources={}
        for path in relevant:
            relative=path.split('/',2)[2];tree,_=source._commit(source._decoded(proof['commit_raw'],'commit',commit))
            path_trees={}; data=None
            for i, part in enumerate(relative.split('/')):
                raw=source._git(root,'cat-file','tree',tree);path_trees[tree]=source._encoded(raw)
                mode,oid=source._tree(raw).get(part,(None,None))
                if i==len(relative.split('/'))-1:
                    if mode!='100644':break
                    data=source._git(root,'cat-file','blob',oid)
                else:
                    if mode!='40000':break
                    tree=oid
            # Missing/unsupported optional dependency invalidates applicability;
            # it does not fabricate coverage or fail a correct Corpus build.
            if data is None:continue
            proof['trees'].update(path_trees)
            evidence.need(len(data)<=MAX_SUPPLEMENTAL_BYTES, 'OVERSIZED_REFERENCE_DEPENDENCY')
            selection.append({'repository':repo,'path':relative,'git_mode':mode,'git_blob':oid,
                'source_sha256':hashlib.sha256(data).hexdigest(),'source_bytes':len(data)})
            sources[path]=base64.b64encode(data).decode()
        if selection:result[repo]={'proof':proof,'selection':selection,'sources':sources}
    return result


def source_view(selection, proofs, upstreams, extra):
    """No unverified file digest or foreign repository can become a guard fact."""
    evidence.need(set(proofs)==set(source.REPOSITORIES) and isinstance(extra,dict)
        and set(extra)<=set(source.REPOSITORIES), 'INVALID_REFERENCE_SOURCE_VIEW')
    view={}
    for repo in source.REPOSITORIES:
        evidence.need(proofs[repo]['repository']==repo and source.verify_proof(proofs[repo],selection)==upstreams[repo],
                      'REFERENCE_SOURCE_IDENTITY_MISMATCH')
    for item in selection:
        view['repos/'+item['repository']+'/'+item['path']]=item['source_sha256']
    total=0
    for repo,bundle in extra.items():
        evidence.need(set(bundle)=={'proof','selection','sources'} and bundle['proof']['repository']==repo
            and all(i['repository']==repo for i in bundle['selection'])
            and source.verify_proof(bundle['proof'],bundle['selection'])==upstreams[repo], 'REFERENCE_SOURCE_IDENTITY_MISMATCH')
        expected={'repos/'+repo+'/'+i['path'] for i in bundle['selection']}
        evidence.need(expected==set(bundle['sources']) and len(expected)==len(bundle['selection']), 'INVALID_REFERENCE_SOURCE_VIEW')
        for item in bundle['selection']:
            path='repos/'+repo+'/'+item['path'];data=base64.b64decode(bundle['sources'][path],validate=True)
            total+=len(data)
            evidence.need(total<=MAX_SUPPLEMENTAL_BYTES and len(data)==item['source_bytes']
                and hashlib.sha256(data).hexdigest()==item['source_sha256']
                and source._object(data,'blob')==item['git_blob'], 'REFERENCE_DEPENDENCY_INTEGRITY_FAILURE')
            evidence.need(path not in view, 'DUPLICATE_REFERENCE_DEPENDENCY')
            view[path]=item['source_sha256']
    return view


def materialize(document, spec, records, view, *, historical=False):
    originals=evidence.validate(document,spec); effective=deepcopy(originals);receipt={}
    for qid, old in originals.items():
        selected=None; status='HISTORICAL_PINNED' if historical else 'APPLICABLE_UNCHANGED'
        if document['schema_version']==2 and not historical:
            cfg=document['applicability']
            matches=lambda guards:all(view.get(path) in (sha if isinstance(sha,list) else [sha])
                                      for path,sha in guards.items())
            candidates=[s for s in cfg['successors'] if s['question_id']==qid and matches(s['guards'])]
            original_valid=matches(cfg['original_guards'][qid])
            if len(candidates)>1 or candidates and original_valid:
                status='REVIEW_REQUIRED_CONFLICT'
            elif candidates:
                selected=candidates[0];effective[qid]['requirements']=deepcopy(selected['requirements']);status='REVIEWED_SUCCESSOR'
            elif not original_valid:
                status='REVIEW_REQUIRED_DEPENDENCY_CHANGED'
        if status in ('HISTORICAL_PINNED','APPLICABLE_UNCHANGED','REVIEWED_SUCCESSOR') and any(
                evidence.resolve(records,r)['status']!='RESOLVED' for r in effective[qid]['requirements']):
            status='INVALIDATED_REFERENCE'
        receipt[qid]={'status':status,'predecessor_sha256':digest(old),'effective_reference_sha256':digest(effective[qid]),
            'reference_revision':selected['reference_revision'] if selected else 'ORIGINAL_V1',
            'source_guard_sha256':digest(selected['guards'] if selected else document.get('applicability',{}).get('original_guards',{}).get(qid,{}))}
    return effective, {'effective_sha256':digest(effective),'source_view_sha256':digest(view),'questions':receipt}
