"""Local guard/policy/workflow models; no Hosted success or native install claim."""
from copy import deepcopy
from contextlib import redirect_stdout
from pathlib import Path
import hashlib,io,json,os,tempfile,unittest,zipfile
from unittest.mock import patch,Mock
from src import reference_applicability as a,admission_evidence as e,quality_admission as q
from src import derived_parent_registry as state,automatic_lifecycle_policy as policies
from src.corpus_snapshot import digest
from scripts import automatic_lifecycle as cli
B=Path(__file__).resolve().parents[1]

def practical():return json.loads((B/'configs/ci_v2_quality_admission_step986a.json').read_text())
def facts():
 result={}
 for mode,n in [('combined',84),('documentation_only',40)]:
  for i in range(n):
   result[mode+'/'+str(i)]={'id':str(i),'mode':mode,'critical':False,'primary':True,'unknown':False,
    'hits':{'5':True,'10':True},'requirements':[{'status':'RESOLVED','reason':None,'units':[['u']], 'coverage':{'5':[True],'10':[True]}}]}
 return result

def lose(data,key,unknown=False):
 data[key].update(unknown=unknown,hits={'5':False,'10':False})
 if unknown:data[key]['requirements']=[{'status':'UNRESOLVED','reason':'REFERENCE_SCOPE_NOT_INDEXED','units':[],'coverage':{'5':[],'10':[]}}]
 else:data[key]['requirements'][0]['coverage']={'5':[False],'10':[False]}

class PracticalTests(unittest.TestCase):
 def test_minor_fluctuation_is_visible_warning(self):
  base=facts();target=deepcopy(base)
  for i in range(2):lose(target,'combined/'+str(i))
  r=q.decision(practical(),base,target,base)
  self.assertTrue(r['accepted']);self.assertIn('NONCRITICAL_RETRIEVAL_VARIATION',r['warnings'])
 def test_limited_uncertainty_keeps_full_denominators(self):
  base=facts();target=deepcopy(base)
  for i in range(5):lose(target,'combined/'+str(i),True)
  r=q.decision(practical(),base,target,base)
  self.assertTrue(r['accepted']);self.assertEqual(r['metrics']['combined']['n'],84)
  self.assertEqual(r['metrics']['combined']['unknown_questions'],5)
  self.assertEqual(r['comparable_losses']['combined']['10']['confirmed_new_losses'],[])
  self.assertIn('REFERENCE_REVIEW_REQUIRED',r['warnings'])
 def test_coverage_limit_blocks(self):
  base=facts();target=deepcopy(base)
  for i in range(17):lose(target,'combined/'+str(i),True)
  self.assertIn('MAPPING_UNCERTAINTY_BUDGET_EXCEEDED',q.decision(practical(),base,target,base)['reasons'])
 def test_substantial_confirmed_decline_blocks(self):
  base=facts();target=deepcopy(base)
  for i in range(9):lose(target,'combined/'+str(i))
  self.assertIn('RETRIEVAL_REGRESSION_BUDGET_EXCEEDED',q.decision(practical(),base,target,base)['reasons'])
 def test_cumulative_drift_remains_bounded(self):
  anchor=facts();target=deepcopy(anchor)
  for i in range(17):lose(target,'combined/'+str(i))
  r=q.decision(practical(),target,target,anchor)
  self.assertIn('CUMULATIVE_REGRESSION_BUDGET_EXCEEDED',r['reasons'])
 def test_absolute_floor_blocks_even_with_bad_baselines(self):
  target=facts()
  for i in range(24):lose(target,'documentation_only/'+str(i))
  self.assertIn('ABSOLUTE_QUALITY_FLOOR_FAILED',q.decision(practical(),target,target,target)['reasons'])
 def test_critical_unknown_or_new_unit_loss_never_warning(self):
  for unknown in (True,False):
   base=facts();base['combined/0']['critical']=True;target=deepcopy(base);lose(target,'combined/0',unknown)
   r=q.decision(practical(),base,target,base)
   self.assertFalse(r['accepted']);self.assertTrue(any(x.startswith('CRITICAL_') for x in r['reasons']))
 def test_critical_inherited_debt_remains_visible(self):
  base=facts();base['combined/0']['critical']=True;lose(base,'combined/0')
  r=q.decision(practical(),base,base,base)
  self.assertTrue(r['accepted']);self.assertIn('INHERITED_CRITICAL_RETRIEVAL_LIMITATION',r['warnings'])
 def test_malformed_critical_and_population_fail_closed(self):
  base=facts();base['combined/0']['critical']=True;target=deepcopy(base);target['combined/0'].pop('requirements')
  with self.assertRaises(ValueError):q.decision(practical(),base,target,base)
  data=facts();data.pop('combined/0')
  with self.assertRaisesRegex(ValueError,'PRACTICAL_POPULATION_CHANGED'):q.decision(practical(),data,data,data)
 def test_strict_schema_bounds_preserved(self):
  p=practical();q.validate(p)
  bad={k:v for k,v in p.items() if k in q.FIELDS};bad['schema_version']=1
  with self.assertRaises(ValueError):q.validate(bad)
  for field in ('max_new_losses','max_anchor_losses'):
   bad=deepcopy(p);bad[field]['combined']['5']=True
   with self.assertRaises(ValueError):q.validate(bad)
 def test_pass_without_warnings_is_possible(self):
  base=facts();self.assertEqual(q.decision(practical(),base,base,base)['status'],'PASS')

class AdapterTests(unittest.TestCase):
 def setUp(self):
  self.spec={'questions':[{'id':'Q','requirements':[{}]}]}
  ref={'path':'repos/SPHinXsim/docs/a.md','section_title':'Old','symbol':None,'contains_all':[]}
  self.original={'id':'Q','critical':False,'requirements':[ref],'rationale':'Reviewed source instruction'}
  self.doc={'schema_version':2,'kind':'ADMISSION_REFERENCES_V1','benchmark_sha256':'a'*64,'root_reference_sha256':'b'*64,'anchor_corpus_sha256':'c'*64,'anchor_rows_sha256':'d'*64,'questions':[self.original],
   'applicability':{'original_guards':{'Q':{ref['path']:'a'*64}},'successors':[{'question_id':'Q','reference_revision':'REVIEWED_V1','supersedes_reference_sha256':digest(self.original),'requirements':[{**ref,'section_title':'New','contains_all':['native']}],'guards':{ref['path']:'b'*64},'approval':a.APPROVAL,'evidence_limitations':'Static source evidence only'}]}}
  self.records=[{'chunk_id':'1','source_path':ref['path'],'source_role':'documentation','section_title':'New','symbol':None,'start_line':1,'end_line':2,'content':'native instruction'}]
  self.view={ref['path']:'b'*64}
 def select(self):return a.materialize(self.doc,self.spec,self.records,self.view)
 def test_exact_selection_and_unrelated_change(self):
  before=self.select();self.view['repos/SPHinXsim/other.md']='c'*64
  after=self.select();self.assertEqual(before[0],after[0]);self.assertEqual(after[1]['questions']['Q']['status'],'REVIEWED_SUCCESSOR')
 def test_changed_dependency_becomes_review_required(self):
  self.view['repos/SPHinXsim/docs/a.md']='c'*64
  self.assertNotEqual(self.select()[1]['questions']['Q']['status'],'REVIEWED_SUCCESSOR')
 def test_conflict_requires_review(self):
  self.doc['applicability']['successors']*=2
  self.assertEqual(self.select()[1]['questions']['Q']['status'],'REVIEW_REQUIRED_CONFLICT')
 def test_unapproved_or_wrong_predecessor_cannot_apply(self):
  for field,value in [('approval','NOT_APPROVED'),('supersedes_reference_sha256','0'*64)]:
   saved=deepcopy(self.doc);self.doc['applicability']['successors'][0][field]=value
   with self.assertRaises(ValueError):self.select()
   self.doc=saved
 def test_no_critical_overlay(self):
  self.original['critical']=True
  self.doc['applicability']['successors'][0]['supersedes_reference_sha256']=digest(self.original)
  with self.assertRaisesRegex(ValueError,'CRITICAL_SUCCESSOR_REQUIRES_UNIT_REVIEW'):self.select()

class OperationalTests(unittest.TestCase):
 def test_pretoken_rejection_outputs_false_and_no_advance(self):
  with tempfile.TemporaryDirectory() as t:
   output=Path(t)/'output'
   with patch.dict(os.environ,{'GITHUB_OUTPUT':str(output)}),patch.object(cli.lifecycle,'pre_token',return_value={'status':'QUALITY_REJECTED'}),patch.object(cli.lifecycle,'publish_and_advance') as advance,redirect_stdout(io.StringIO()):
    self.assertEqual(cli.main(['pre-token','--work',t]),0)
   self.assertEqual(output.read_text(),'writer_ready=false\n');advance.assert_not_called()
 def test_writer_conditions_explicitly_require_ready_output(self):
  import yaml
  steps=yaml.safe_load((B/'.github/workflows/upstream_refresh.yml').read_text())['jobs']['automatic-parent-writer']['steps']
  mint=next(s for s in steps if s.get('id')=='app-token');write=next(s for s in steps if 'automatic_lifecycle.py advance' in s.get('run',''))
  self.assertIn("writer_ready == 'true'",mint['if']);self.assertIn("writer_ready == 'true'",write['if'])
 def test_extended_generations_still_bounded_and_scope_change_requires_migration(self):
  import test_automatic_lifecycle as f
  raw={k:v for k,v in f.policy().items() if k in policies.FIELDS};old=policies.validate(raw,'a'*64)
  new=policies.validate({**raw,'max_generations':512,'max_advance_commits':4096},'b'*64)
  self.assertNotEqual(old['scope_sha256'],new['scope_sha256'])
  with self.assertRaises(ValueError):policies.validate({**raw,'max_generations':513},'b'*64)
 def test_extended_state_and_transport_bounds(self):
  raw=state.serialize({'payload':'x'*(129*1024)});self.assertEqual(state.parse(raw)['payload'],'x'*(129*1024))
  with self.assertRaisesRegex(ValueError,'OVERSIZED_DERIVED_STATE'):state.parse(b' '*(state.MAX_STATE_BYTES+1))
  self.assertEqual(state.GitState.REQUEST_LIMIT,8192)
  from src.parent_authority_github_transport import MAX_REQUESTS
  self.assertEqual(MAX_REQUESTS,128)
 def test_512_boundary_stops_before_audit_mutation(self):
  import test_automatic_lifecycle as f
  h=f.LifecycleTests();h.setUp();self.addCleanup(h.doCleanups);v=h.view();v['generation']=512
  result,model=h.advance(v)
  self.assertEqual(result['status'],'STATE_UNCERTAIN');self.assertFalse(any(m!='GET' for m,_,_ in model.calls))

class SupplementalProofTests(unittest.TestCase):
 def test_real_local_git_capture_missing_dependency_and_tamper(self):
  import subprocess
  from src import upstream_provenance as source
  with tempfile.TemporaryDirectory() as t:
   checkout=Path(t);proofs={};upstreams={}
   for repo in source.REPOSITORIES:
    root=checkout/'repos'/repo;root.mkdir(parents=True)
    def git(*args):return subprocess.check_output(['git','-C',str(root),*args],stderr=subprocess.DEVNULL)
    git('init');(root/'CMakeLists.txt').write_text('install(TARGETS native DESTINATION package)')
    git('add','CMakeLists.txt');git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-m','fixture')
    commit=git('rev-parse','HEAD').decode().strip();upstreams[repo]=commit
    proofs[repo]={'repository':repo,'url':source.REPOSITORIES[repo],'commit':commit,'commit_raw':source._encoded(git('cat-file','commit',commit)),'trees':{}}
   extra=a.supplemental(checkout,{'repos/SPHinXsim/CMakeLists.txt','repos/SPHinXsim/missing.toml'})
   view=a.source_view([],proofs,upstreams,extra)
   self.assertIn('repos/SPHinXsim/CMakeLists.txt',view);self.assertNotIn('repos/SPHinXsim/missing.toml',view)
   extra['SPHinXsim']['sources']['repos/SPHinXsim/CMakeLists.txt']='YmFk'
   with self.assertRaisesRegex(ValueError,'REFERENCE_DEPENDENCY_INTEGRITY_FAILURE'):a.source_view([],proofs,upstreams,extra)

class ReviewedUnitTests(unittest.TestCase):
 """Real Git-object proofs, source reads, predicates and Practical decisions."""
 BODY=b'class Other:\n    "unrelated"\n\nclass DomainConfig:\n    def bounds(self, lo, hi):\n        if hi <= lo:\n            raise ValueError("greater than lower")\n'
 PATH='repos/SPHinXsim/schema.py'
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
  self.spec={'questions':[{'id':'Q','requirements':[{}]}]}
  self.reference={'path':self.PATH,'symbol':'bounds','section_title':None,'contains_all':['greater than lower']}
  original={'id':'Q','critical':True,'requirements':[self.reference],'rationale':'Reviewed bounds'}
  self.doc={'schema_version':2,'kind':'ADMISSION_REFERENCES_V1','benchmark_sha256':'a'*64,'root_reference_sha256':'b'*64,'anchor_corpus_sha256':'c'*64,'anchor_rows_sha256':'d'*64,'questions':[original],
   'applicability':{'original_guards':{'Q':{self.PATH:hashlib.sha256(self.BODY).hexdigest()}},'successors':[],
    'reviewed_units':{'schema_version':1,'witnesses':[{'question_id':'Q','repository':'SPHinXsim','path':self.PATH,'owner':'DomainConfig','scheme':a.UNIT_SCHEME,
      **a.unit_fingerprint(self.BODY,self.PATH,'DomainConfig'),'supersedes_reference_sha256':digest(original),
      'reviewed_source_sha256':hashlib.sha256(self.BODY).hexdigest(),'approval':a.UNIT_APPROVAL}]}}}
  self.records=[{'chunk_id':'bounds','source_path':self.PATH,'source_role':'config_or_schema','symbol':'bounds','section_title':None,'start_line':5,'end_line':7,'content':self.BODY.decode()}]
  self.rows=[{'id':'Q','mode':'combined','primary_score_eligible':True,'top_10_ids':['bounds']}]
 def view(self,body):
  from src import upstream_provenance as u
  path=self.root/self.PATH;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(body)
  oid=u._object(body,'blob');tree=b'100644 schema.py\0'+bytes.fromhex(oid);treeid=u._object(tree,'tree')
  raw=('tree '+treeid+'\n\nfixture').encode();commit=u._object(raw,'commit')
  self.selection=[{'repository':'SPHinXsim','path':'schema.py','git_mode':'100644','git_blob':oid,'source_sha256':hashlib.sha256(body).hexdigest(),'source_bytes':len(body)}]
  self.proofs={};self.upstreams={}
  for repo in u.REPOSITORIES:
   self.proofs[repo]={'repository':repo,'url':u.REPOSITORIES[repo],'commit':commit,'commit_raw':u._encoded(raw),'trees':{treeid:u._encoded(tree)} if repo=='SPHinXsim' else {}}
   self.upstreams[repo]=commit
  return a.source_view(self.selection,self.proofs,self.upstreams,{},materialized=self.root)
 def materialize(self,view,records=None):
  return a.materialize(self.doc,self.spec,self.records if records is None else records,view)
 def outcome(self,view,records=None,rows=None):
  records=self.records if records is None else records
  effective,receipt=self.materialize(view,records)
  return e.outcomes(records,self.rows if rows is None else rows,effective,applicability=receipt['questions'])['combined/Q']
 def decide(self,outcome):
  base=facts();base['combined/0']=self.outcome(self.view(self.BODY));base['combined/0']['id']='0'
  target=deepcopy(base);target['combined/0']=deepcopy(outcome);target['combined/0']['id']='0'
  return q.decision(practical(),base,target,base)
 def changed(self):return self.BODY.replace(b'"unrelated"',b'"another unrelated note"')
 def test_whole_file_fast_path_never_parses_or_reads(self):
  view=self.view(self.BODY)
  with patch.object(a,'unit_fingerprint',side_effect=AssertionError('unexpected AST')),patch.object(a._SourceView,'source_bytes',side_effect=AssertionError('unexpected read')):
   self.assertEqual(self.materialize(view)[1]['questions']['Q']['status'],'APPLICABLE_UNCHANGED')
 def test_unrelated_edit_has_proven_bytes_and_preserves_predicates(self):
  view=self.view(self.changed());effective,receipt=self.materialize(view)
  self.assertEqual(effective['Q']['requirements'],[self.reference])
  self.assertEqual(receipt['questions']['Q']['reviewed_unit']['basis'],a.UNIT_SCHEME)
  self.assertTrue(self.decide(self.outcome(view))['accepted'])
  self.assertNotIn(view[self.PATH],self.doc['applicability']['original_guards']['Q'].values())
 def test_missing_actual_evidence_blocks_after_unit_match(self):
  view=self.view(self.changed());outcome=self.outcome(view,[],[{**self.rows[0],'top_10_ids':[]}])
  self.assertIn('CRITICAL_CORPUS_EVIDENCE_FAILURE',self.decide(outcome)['reasons'])
  self.assertEqual(self.materialize(view,[])[1]['questions']['Q']['status'],'INVALIDATED_REFERENCE')
 def test_operator_change_with_identical_literals_blocks(self):
  view=self.view(self.changed().replace(b'hi <= lo',b'hi < lo'))
  self.assertEqual(e.resolve(self.records,self.reference)['status'],'RESOLVED')
  self.assertIn('CRITICAL_CORPUS_EVIDENCE_FAILURE',self.decide(self.outcome(view))['reasons'])
 def test_module_rebinding_or_import_change_blocks(self):
  for body in (self.changed()+b'\nDomainConfig.bounds = lambda *a: None\n',b'from other import ValueError\n'+self.changed(),
               self.changed()+b'\nclass Foreign:\n    DomainConfig.bounds = None\n',
               self.changed()+b'\nclass Foreign:\n    value = arbitrary_callback()\n'):
   self.assertEqual(self.materialize(self.view(body))[1]['questions']['Q']['status'],'REVIEW_REQUIRED_DEPENDENCY_CHANGED')
 def test_ambiguous_unsupported_owner_or_scheme_fails_closed(self):
  for body in (self.changed()+b'\nclass DomainConfig: pass\n',self.changed()+b'\ndef ValueError(): pass\n',
               self.changed()+b'\nclass classmethod: pass\n',self.changed()+b'\n@dynamic\nclass Unknown: pass\n',b'not valid python !'):
   self.assertEqual(self.materialize(self.view(body))[1]['questions']['Q']['status'],'REVIEW_REQUIRED_DEPENDENCY_CHANGED')
  for key,value in [('owner','Outer.DomainConfig'),('scheme','unreviewed-v2')]:
   doc=deepcopy(self.doc);doc['applicability']['reviewed_units']['witnesses'][0][key]=value
   with self.assertRaisesRegex(ValueError,'UNSUPPORTED_REVIEWED_UNIT'):a.materialize(doc,self.spec,self.records,{})
 def test_companion_guard_must_still_match(self):
  self.doc['applicability']['original_guards']['Q']['repos/SPHinXsys/companion.cpp']='a'*64
  self.assertEqual(self.materialize(self.view(self.changed()))[1]['questions']['Q']['status'],'REVIEW_REQUIRED_DEPENDENCY_CHANGED')
 def test_resolved_evidence_rank_loss_still_blocks(self):
  view=self.view(self.changed());outcome=self.outcome(view,rows=[{**self.rows[0],'top_10_ids':[]}])
  self.assertFalse(outcome['unknown'])
  self.assertIn('CRITICAL_RETRIEVAL_DEGRADATION',self.decide(outcome)['reasons'])
 def test_plain_digest_map_never_authorizes_unit_fallback(self):
  self.assertEqual(self.materialize(dict(self.view(self.changed())))[1]['questions']['Q']['status'],'REVIEW_REQUIRED_DEPENDENCY_CHANGED')
 def test_source_bytes_corruption_and_symlink_are_blocked(self):
  view=self.view(self.changed());(self.root/self.PATH).write_bytes(self.changed()+b'\n# tamper')
  with self.assertRaisesRegex(ValueError,'REFERENCE_UNIT_SOURCE_INTEGRITY_FAILURE'):self.materialize(view)
  view=self.view(self.changed());path=self.root/self.PATH;path.rename(path.with_suffix('.copy'));path.symlink_to(path.with_suffix('.copy'))
  with self.assertRaises(ValueError):self.materialize(view)
 def test_proof_repository_and_candidate_commit_must_match(self):
  self.view(self.changed())
  self.upstreams['SPHinXsim']='0'*40
  with self.assertRaisesRegex(ValueError,'REFERENCE_SOURCE_IDENTITY_MISMATCH'):a.source_view(self.selection,self.proofs,self.upstreams,{},materialized=self.root)
  self.view(self.changed());self.proofs['SPHinXsim']['url']='https://example.invalid/foreign.git'
  with self.assertRaises(ValueError):a.source_view(self.selection,self.proofs,self.upstreams,{},materialized=self.root)
 def test_self_consistent_digest_with_wrong_git_blob_is_blocked(self):
  self.view(self.changed());forged=self.changed()+b'\n# unbound bytes'
  (self.root/self.PATH).write_bytes(forged);self.selection[0].update(source_sha256=hashlib.sha256(forged).hexdigest(),source_bytes=len(forged))
  view=a.source_view(self.selection,self.proofs,self.upstreams,{},materialized=self.root)
  with self.assertRaisesRegex(ValueError,'REFERENCE_UNIT_SOURCE_INTEGRITY_FAILURE'):self.materialize(view)
 def test_witness_predecessor_and_approved_origin_are_mandatory(self):
  for key in ('supersedes_reference_sha256','reviewed_source_sha256'):
   doc=deepcopy(self.doc);doc['applicability']['reviewed_units']['witnesses'][0][key]='0'*64
   with self.assertRaises(ValueError):a.materialize(doc,self.spec,self.records,{})
 def test_historical_and_legacy_receipts_unchanged(self):
  old=deepcopy(self.doc);old['applicability'].pop('reviewed_units')
  view=self.view(self.BODY)
  self.assertEqual(a.materialize(old,self.spec,self.records,view),self.materialize(view))
  self.assertEqual(a.materialize(old,self.spec,self.records,{},historical=True),a.materialize(self.doc,self.spec,self.records,{},historical=True))


class PracticalLifecycleModelTests(unittest.TestCase):
 def test_practical_pass_warning_rejection_no_update_and_next_generation(self):
  from test_step98_e2e_audit import LocalLifecycleIntegrationTests
  case=LocalLifecycleIntegrationTests('test_two_generations_detection_build_artifact_pretoken_publication_and_reuse')
  case.practical_profile=True
  try:case.debug()
  finally:case.doCleanups()

 def test_diagnostic_failure_cannot_block_verified_eligible_lifecycle(self):
  from test_step98_e2e_audit import LocalLifecycleIntegrationTests
  case=LocalLifecycleIntegrationTests('test_two_generations_detection_build_artifact_pretoken_publication_and_reuse')
  case.practical_profile=True;case.diagnostic_failure=True
  try:case.debug()
  finally:case.doCleanups()

if __name__=='__main__':unittest.main()
