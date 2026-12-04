"""Exact per-question reviewed overlays; no semantic inference or rank selection.

Inputs are verified native source selections/proofs plus bounded supplemental
build-file proofs. Historical Root stays pinned to its immutable original view.
"""
from copy import deepcopy
from pathlib import Path
import ast, base64, hashlib, re, sys
from . import admission_evidence as evidence, upstream_provenance as source
from .corpus_snapshot import checked_file, digest

APPROVAL = 'STEP98_6A_USER_APPROVED_NINE_SUCCESSORS'
MAX_SUPPLEMENTAL_BYTES = 2 * 1024 * 1024
UNIT_SCHEME = 'python312-reviewed-class-module-v1'
UNIT_APPROVAL = 'STEP98_9_REVIEWED_PYTHON_UNITS_V1'


def unit_fingerprint(data, path, owner):
    """Exact reviewed syntax, never execution or general semantic equivalence.

    Only uniquely named top-level classes are supported. Non-definition module
    statements are retained in order; decorated foreign definitions and local
    definitions shadowing the selected class's dependencies are unsupported.
    This deliberately conservative scheme has a fixed Python AST version.
    """
    if sys.version_info[:2] != (3, 12) or len(data) > MAX_SUPPLEMENTAL_BYTES:
        return None
    try:
        root = ast.parse(data.decode('utf-8'), feature_version=(3, 12))
    except (UnicodeError, SyntaxError, ValueError, RecursionError):
        return None
    definitions = [n for n in root.body if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))]
    names = [n.name for n in definitions]
    selected = [n for n in definitions if n.name == owner and isinstance(n, ast.ClassDef)]
    if len(selected) != 1 or len(names) != len(set(names)):
        return None
    selected = selected[0]
    dependencies = {n.id for n in ast.walk(selected) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    static_bindings = dependencies | {'BaseModel','Enum','str','UserWarning','Field','ConfigDict',
                                     'model_validator','field_validator','classmethod','staticmethod'}
    if selected.type_params or any(n is not selected and (n.decorator_list or n.name in static_bindings) for n in definitions):
        return None
    # Foreign definitions are excluded from equality only for the reviewed
    # static schema topology. Class bodies execute at import time: an attribute
    # assignment or an arbitrary call there cannot be treated as unrelated.
    for node in definitions:
        if node is selected:
            continue
        if not isinstance(node, ast.ClassDef) or node.type_params or node.keywords or any(
                not isinstance(base, ast.Name) or base.id not in {'BaseModel','Enum','str','UserWarning'} for base in node.bases):
            return None
        for statement in node.body:
            if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if statement.type_params or any(not (isinstance(d,ast.Name) and d.id in {'classmethod','staticmethod'} or
                       isinstance(d,ast.Call) and isinstance(d.func,ast.Name)
                       and d.func.id in {'model_validator','field_validator'}) for d in statement.decorator_list):
                    return None
                expressions = statement.decorator_list + statement.args.defaults + statement.args.kw_defaults
            elif isinstance(statement, (ast.Assign, ast.AnnAssign)):
                targets = statement.targets if isinstance(statement, ast.Assign) else [statement.target]
                if any(not isinstance(target, ast.Name) for target in targets):
                    return None
                expressions = [statement]
            elif isinstance(statement, ast.Pass) or (isinstance(statement, ast.Expr)
                    and isinstance(statement.value, ast.Constant) and isinstance(statement.value.value,str)):
                continue
            else:
                return None
            for expression in expressions:
                if expression is None:
                    continue
                if any(isinstance(n, (ast.NamedExpr, ast.Lambda)) or isinstance(n, ast.Call) and
                       (not isinstance(n.func,ast.Name) or n.func.id not in
                        {'Field','ConfigDict','model_validator','field_validator'}) for n in ast.walk(expression)):
                    return None
    envelope = [ast.dump(n, include_attributes=False) for n in root.body if n not in definitions]
    return {'class_sha256': digest(ast.dump(selected, include_attributes=False)),
        'context_sha256': digest({'scheme': UNIT_SCHEME, 'path': path, 'owner': owner,
                                 'module_non_definition_statements': envelope})}

def validate_overlay(document, originals, spec):
    cfg = document['applicability']
    evidence.need(isinstance(cfg, dict) and set(cfg) in ({'original_guards','successors'},
        {'original_guards','successors','reviewed_units'})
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
    if 'reviewed_units' in cfg:
        units = cfg['reviewed_units']
        evidence.need(isinstance(units, dict) and set(units) == {'schema_version','witnesses'}
            and type(units['schema_version']) is int and units['schema_version'] == 1
            and isinstance(units['witnesses'], list) and 1 <= len(units['witnesses']) <= 5,
            'INVALID_REVIEWED_UNITS')
        seen = set()
        for w in units['witnesses']:
            evidence.need(isinstance(w, dict) and set(w) == {'question_id','repository','path','owner','scheme',
                'class_sha256','context_sha256','supersedes_reference_sha256','reviewed_source_sha256','approval'}
                and w['question_id'] in originals and w['question_id'] not in seen,
                'INVALID_REVIEWED_UNIT')
            qid = w['question_id']; seen.add(qid)
            evidence.need(w['approval'] == UNIT_APPROVAL and w['scheme'] == UNIT_SCHEME
                and w['repository'] in source.REPOSITORIES
                and isinstance(w['path'],str) and w['path'].startswith('repos/'+w['repository']+'/')
                and w['path'].endswith('.py') and w['path'] in cfg['original_guards'][qid]
                and isinstance(w['owner'],str) and re.fullmatch('[A-Za-z_][A-Za-z_0-9]*',w['owner'])
                and any(r['path'] == w['path'] for r in originals[qid]['requirements']),
                'UNSUPPORTED_REVIEWED_UNIT')
            evidence.need(all(isinstance(w[k],str) and re.fullmatch('[0-9a-f]{64}',w[k]) for k in
                ('class_sha256','context_sha256','supersedes_reference_sha256','reviewed_source_sha256')),
                'INVALID_REVIEWED_UNIT_PIN')
            evidence.need(w['supersedes_reference_sha256'] == digest(originals[qid]),'REFERENCE_PREDECESSOR_MISMATCH')
            approved = cfg['original_guards'][qid][w['path']]
            evidence.need(w['reviewed_source_sha256'] in (approved if isinstance(approved,list) else [approved]),
                          'REVIEWED_SOURCE_NOT_APPROVED')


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


class _SourceView(dict):
    """Lazily read only selected bytes after their Git proofs were verified."""
    def __init__(self, view, selection, materialized):
        super().__init__(view)
        self._selected = {'repos/'+i['repository']+'/'+i['path']: dict(i) for i in selection}
        self._root = Path(materialized)
        self._bytes = {}

    def source_bytes(self, path):
        if path not in self._selected:
            return None
        if path not in self._bytes:
            row = self._selected[path]
            data = checked_file(self._root, path).read_bytes()
            evidence.need(len(data) <= MAX_SUPPLEMENTAL_BYTES and len(data) == row['source_bytes']
                and hashlib.sha256(data).hexdigest() == row['source_sha256'] == self.get(path)
                and source._object(data,'blob') == row['git_blob'], 'REFERENCE_UNIT_SOURCE_INTEGRITY_FAILURE')
            self._bytes[path] = data
        return self._bytes[path]


def source_view(selection, proofs, upstreams, extra, *, materialized=None):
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
    return view if materialized is None else _SourceView(view, selection, materialized)


def materialize(document, spec, records, view, *, historical=False):
    originals=evidence.validate(document,spec); effective=deepcopy(originals);receipt={}
    for qid, old in originals.items():
        selected=None; unit=None; status='HISTORICAL_PINNED' if historical else 'APPLICABLE_UNCHANGED'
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
                witness=next((w for w in cfg.get('reviewed_units',{}).get('witnesses',[])
                              if w['question_id']==qid),None)
                if witness and isinstance(view,_SourceView) and matches({p:s for p,s in
                        cfg['original_guards'][qid].items() if p!=witness['path']}):
                    data=view.source_bytes(witness['path'])
                    fingerprint=unit_fingerprint(data,witness['path'],witness['owner']) if data is not None else None
                    if fingerprint == {k:witness[k] for k in ('class_sha256','context_sha256')}:
                        # Reuse the eligible status understood by historical outcomes.
                        # The unchanged predicates below remain independently mandatory.
                        unit=witness; status='APPLICABLE_UNCHANGED'
        if status in ('HISTORICAL_PINNED','APPLICABLE_UNCHANGED','REVIEWED_SUCCESSOR') and any(
                evidence.resolve(records,r)['status']!='RESOLVED' for r in effective[qid]['requirements']):
            status='INVALIDATED_REFERENCE'
        receipt[qid]={'status':status,'predecessor_sha256':digest(old),'effective_reference_sha256':digest(effective[qid]),
            'reference_revision':selected['reference_revision'] if selected else 'ORIGINAL_V1',
            'source_guard_sha256':digest(selected['guards'] if selected else document.get('applicability',{}).get('original_guards',{}).get(qid,{}))}
        if unit:
            receipt[qid]['reviewed_unit']={'basis':UNIT_SCHEME,'witness_sha256':digest(unit),
                'source_sha256':view[unit['path']],'path':unit['path'],'owner':unit['owner']}
    return effective, {'effective_sha256':digest(effective),'source_view_sha256':digest(view),'questions':receipt}
