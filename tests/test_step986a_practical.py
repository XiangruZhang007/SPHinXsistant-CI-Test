"""Local guard/policy/workflow models; no Hosted success or native install claim."""
from copy import deepcopy
from contextlib import redirect_stdout
from pathlib import Path
import io,json,os,tempfile,unittest,zipfile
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
