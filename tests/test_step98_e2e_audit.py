"""Bounded local lifecycle models: never real Hosted/API/scientific acceptance.

Authority and miniature construction are named test boundaries. V3 decisions,
Artifact ZIP identity/extraction, coordinator/P8, Release bytes, audit protocol,
Registry transitions and next-generation transaction verification execute real
code. Publication uses the ordinary repository reader and never queries the
Administration-only setting. No real credential capability is asserted.
"""
from contextlib import ExitStack, redirect_stdout
from copy import deepcopy
from pathlib import Path
import hashlib,io,json,os,re,shutil,tempfile,unittest,zipfile
from unittest.mock import patch

from scripts import automatic_lifecycle as cli,prepare_ci_v2_update as detector
from scripts import parent_authority_writer_gate as app_gate
from src import automatic_lifecycle as lifecycle,automatic_release as release
from src import derived_parent_registry as state,parent_authority_git_audit as audit
from src import quality_admission as quality,continuous_execution as packages
from src import automatic_lifecycle_policy as policy_api
from src import historical_candidate_archive as historical
from src.corpus_snapshot import digest,write_json,file_digest,read_json
import test_automatic_transport as publication_fixtures
import test_automatic_lifecycle as lineage_fixtures
import test_parent_authority_git_audit as audit_fixtures
import test_step97_receipts as receipt_fixtures
import test_quality_admission_v3 as quality_fixtures

ROOT=Path(__file__).resolve().parents[1]
RECOVERY_OBSERVATIONS={}
INTEGRATION_OBSERVATIONS={}


class DiagnosticTests(unittest.TestCase):
    def invoke_error(self,error,operation='pre-token'):
        case=receipt_fixtures.ReceiptTests();case.setUp();self.addCleanup(case.doCleanups)
        target='pre_token' if operation=='pre-token' else 'publish_and_advance'
        with patch.object(cli.lifecycle,target,side_effect=error),redirect_stdout(case.output):
            code=cli.main([operation,'--work',str(case.work)])
        self.assertEqual(code,1)
        return json.loads(case.output.getvalue()),case.output.getvalue()

    def test_gate_error_status_survives_without_private_message(self):
        result,raw=self.invoke_error(lifecycle.genuine.c.GateError('AUTHENTICATION_FAILED','Bearer PRIVATE_VALUE private body'))
        self.assertEqual(result['reason'],'AUTHENTICATION_FAILED')
        self.assertEqual(result['diagnostics']['component'],'RELEASE_TRANSPORT')
        self.assertEqual(result['diagnostics']['remote_mutation_state'],'NOT_ATTEMPTED')
        self.assertFalse(result['diagnostics']['retry_eligible']);self.assertNotIn('PRIVATE_VALUE',raw)

    def test_unallowlisted_gate_status_and_uppercase_message_are_not_logged(self):
        for error in (lifecycle.genuine.c.GateError('PRIVATE_SECRET_VALUE','hidden'),ValueError('PRIVATE_SECRET_VALUE')):
            result,raw=self.invoke_error(error)
            self.assertEqual(result['reason'],'AUTOMATIC_LIFECYCLE_FAILED');self.assertNotIn('PRIVATE_SECRET_VALUE',raw)

    def test_advance_error_never_claims_no_remote_writes_or_replay_permission(self):
        result,_=self.invoke_error(lifecycle.genuine.c.GateError('AUTHENTICATION_FAILED','hidden'),'advance')
        self.assertEqual(result['diagnostics']['remote_mutation_state'],'UNKNOWN_REQUIRES_RECONCILIATION')
        self.assertEqual(result['diagnostics']['recovery_recommendation'],'RECONCILE_RELEASE_AND_PARENT_READ_ONLY')

    def test_known_cause_is_retained_without_wrapper_or_cause_message(self):
        error=ValueError('AUTOMATIC_PUBLICATION_STOPPED_NO_RETRY')
        error.__cause__=ValueError('EXISTING_RELEASE_REQUIRES_VERIFIED_RECOVERY')
        result,_=self.invoke_error(error,'advance')
        self.assertEqual(result['diagnostics']['cause_code'],'EXISTING_RELEASE_REQUIRES_VERIFIED_RECOVERY')

    def test_api_diagnostics_have_closed_fields_values_and_bounds(self):
        error=audit.AuditError('AUDIT_API_OUTCOME_UNCERTAIN')
        error.api_diagnostics=[{'method':'GET','operation':'GIT_REF','http_status':403,'request_index':1,
            'scope':'READ_OR_DERIVED','outcome':'HTTP_ERROR','api_error_code':'INTEGRATION_ACCESS_DENIED',
            'token':'PRIVATE_VALUE','url':'https://secret.invalid','body':'PRIVATE_VALUE'},
            {'method':'PRIVATE_VALUE','operation':'PRIVATE_VALUE','request_index':True,'http_status':999}]
        result,raw=self.invoke_error(error)
        self.assertNotIn('PRIVATE_VALUE',raw);self.assertNotIn('secret.invalid',raw)
        self.assertEqual(result['api_diagnostics'][0]['http_status'],403)
        self.assertEqual(len(result['api_diagnostics']),1)

    def test_returned_uncertain_state_exits_one_with_reconciliation_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            work=Path(tmp);output=io.StringIO()
            def operation(*args):return {'status':'STATE_UNCERTAIN','retry':False}
            with patch.object(cli.lifecycle,'publish_and_advance',side_effect=operation),redirect_stdout(output):
                code=cli.main(['advance','--work',str(work)])
            result=json.loads(output.getvalue())
            self.assertEqual(code,1);self.assertEqual(result['status'],'STATE_UNCERTAIN')
            self.assertFalse(result['diagnostics']['retry_eligible'])


class OperationalLimitTests(unittest.TestCase):
    def test_historical_policy_is_unchanged_with_larger_local_ceiling(self):
        raw=json.loads((ROOT/'configs/ci_v2_automatic_lifecycle_policy_step97.json').read_text())
        self.assertEqual((raw['max_generations'],state.MAX_GENERATIONS),(8,512))
        self.assertEqual(raw['expires_at'],'2026-12-09T00:00:00Z')
        for value in (1,8):
            self.assertEqual(policy_api.validate({**raw,'max_generations':value},'a'*64)['max_generations'],value)
        for value in (0,513,True,8.0):
            with self.subTest(value=value),self.assertRaisesRegex(ValueError,'INVALID_AUTOMATIC_BOUNDS'):
                policy_api.validate({**raw,'max_generations':value},'a'*64)


class RecoveryMatrixTests(unittest.TestCase):
    def lineage(self):
        h=lineage_fixtures.LifecycleTests();h.setUp();self.addCleanup(h.doCleanups);return h
    def publication(self):
        h=publication_fixtures.PublicationTests();h.setUp();self.addCleanup(h.doCleanups);return h
    def fail_transaction(self,at):
        h=self.lineage();view=h.view();entry,item,protocol,model=h.proposal(view)
        calls=[]
        def revalidate():
            calls.append(1)
            if len(calls)==at:raise OSError('controlled interruption')
        result=state.advance(h.store,view,'next',entry,item,protocol,revalidate)
        self.assertEqual(result['status'],'STATE_UNCERTAIN');self.assertFalse(result['retry'])
        RECOVERY_OBSERVATIONS['boundary_'+str(at)]={'status':'BLOCKED','audit_state':protocol.inspect()['status'],
            'registry_changed':h.store.head()!=view['head'],'automatic_retry':False}
        return h,view,protocol,model

    def test_failure_before_release_creation_has_no_remote_mutation(self):
        h=self.publication()
        def fail():raise OSError('before create')
        with self.assertRaises(ValueError):
            release.publish(h.work,h.client,h.config,h.policy,h.root,h.verified,{},fail,h.work/'publication')
        self.assertEqual(h.mutations,[])
        RECOVERY_OBSERVATIONS['before_release_create']={'status':'PASS','mutations':0}

    def test_upload_failure_preserves_draft_without_retry(self):
        h=self.publication();h.failure='upload-timeout'
        with self.assertRaises(ValueError):h.execute()
        self.assertTrue(h.release['draft']);self.assertEqual(len(h.release['assets']),1)
        RECOVERY_OBSERVATIONS['during_upload']={'status':'BLOCKED','draft_preserved':True,'automatic_retry':False}

    def test_published_release_followed_by_pre_reservation_failure_stays_preserved(self):
        p=self.publication();p.execute();before=deepcopy(p.release)
        h,view,protocol,model=self.fail_transaction(1)
        self.assertEqual(h.store.head(),view['head']);self.assertEqual(p.release,before)
        self.assertTrue(p.release['immutable']);self.assertEqual(model.calls[-1][0],'GET')
        RECOVERY_OBSERVATIONS['after_publication']={'status':'BLOCKED','immutable_release_preserved':True}

    def test_failure_after_reservation_stays_reserved(self):
        h,view,p,_=self.fail_transaction(2)
        self.assertEqual(p.inspect()['status'],'RESERVED_REVIEW_REQUIRED');self.assertEqual(h.store.head(),view['head'])

    def test_failure_after_consumption_stays_burned(self):
        h,view,p,_=self.fail_transaction(3)
        self.assertEqual(p.inspect()['status'],'CONSUMED_REVIEW_REQUIRED');self.assertEqual(h.store.head(),view['head'])
        self.assertNotEqual(p.reserve()['status'],'RESERVED')

    def test_failure_after_registry_before_completion_is_not_a_usable_parent(self):
        h,view,p,_=self.fail_transaction(4)
        self.assertNotEqual(h.store.head(),view['head']);self.assertEqual(p.inspect()['status'],'CONSUMED_REVIEW_REQUIRED')
        with self.assertRaisesRegex(ValueError,'INCOMPLETE_DERIVED_TRANSACTION'):h.view()

    def test_completion_timeout_after_effect_can_be_read_reconciled_without_replay(self):
        h=self.lineage();view=h.view();entry,item,p,model=h.proposal(view);complete=p.complete
        def timeout(*args):complete(*args);raise TimeoutError()
        with patch.object(p,'complete',side_effect=timeout):
            result=state.advance(h.store,view,'next',entry,item,p,lambda:None)
        self.assertEqual(result['status'],'PARENT_ADVANCED');self.assertEqual(h.view()['generation'],1)
        self.assertEqual(result['reconciliation'],'SAME_INVOCATION_EXACT_READBACK')
        count=len([c for c in model.calls if c[0]!='GET'])
        again=state.advance(h.store,view,'next',entry,item,p,lambda:None)
        self.assertEqual(again['status'],'STATE_UNCERTAIN')
        self.assertEqual(count,len([c for c in model.calls if c[0]!='GET']))
        RECOVERY_OBSERVATIONS['already_completed']={'status':'PASS','read_reconciliation_generation':1,'replay_mutations':0}

    def existing_release(self,conflict=False):
        h=self.publication();h.execute();before=deepcopy(h.release);mutations=list(h.mutations);api=h.client._api
        existing=deepcopy(h.release)
        if conflict:existing['assets'][0]['digest']='sha256:'+'0'*64
        def request(method,path,*args,**kwargs):
            if method=='GET' and '/releases/tags/' in path:return existing
            return api(method,path,*args,**kwargs)
        with patch.object(h.client,'_api',side_effect=request),self.assertRaises(ValueError) as caught:
            release.publish(h.work,h.client,h.config,h.policy,h.root,h.verified,{},lambda:None,h.work/'second')
        self.assertEqual(str(caught.exception.__cause__),'EXISTING_RELEASE_REQUIRES_VERIFIED_RECOVERY')
        self.assertEqual(h.release,before);self.assertEqual(h.mutations,mutations)
        RECOVERY_OBSERVATIONS['existing_conflicting' if conflict else 'existing_matching']={
            'status':'BLOCKED','reuse_implemented':False,'duplicate_publication':False}

    def test_existing_matching_release_is_safe_but_no_supported_reuse_route(self):self.existing_release()
    def test_existing_conflicting_release_cannot_be_overwritten(self):self.existing_release(True)

    def test_deployed_permission_profile_cannot_read_admin_only_release_setting(self):
        h=self.publication();api=h.client._api
        def denied(method,path,*args,**kwargs):
            if path.endswith('/immutable-releases'):raise PermissionError('administration read required')
            return api(method,path,*args,**kwargs)
        with patch.object(h.client,'_api',side_effect=denied) as request:h.execute()
        self.assertFalse(any(c.args[1].endswith('/immutable-releases') for c in request.call_args_list))
        RECOVERY_OBSERVATIONS['immutable_setting_permission']={'status':'PASS','settings_queries':0,
            'basis':'Documented Administration:read endpoint; controlled permission denial, not real token test'}


class LocalLifecycleIntegrationTests(unittest.TestCase):
    def test_two_generations_detection_build_artifact_pretoken_publication_and_reuse(self):
        p=publication_fixtures.PublicationTests();p.setUp();self.addCleanup(p.doCleanups)
        h=lineage_fixtures.LifecycleTests();h.setUp();self.addCleanup(h.doCleanups)
        h.policy.update(schema_version=3,repository=app_gate.REPOSITORY,repository_id=app_gate.REPOSITORY_ID,
            derived_ref='refs/heads/ci-v2-authority-audit/derived-parent-state-v3')
        p.policy=h.policy;p.config.update(repository=h.policy['repository'],repository_id=h.policy['repository_id'],
            implementation_revision=h.config['implementation_revision'],default_branch='ci-upstream-refresh',
            workflow_path='.github/workflows/upstream_refresh.yml',schema_version=4,
            continuous_policy_path='configs/ci_v2_continuous_source_policy.json')
        p.client.repository=p.policy['repository'];p.client.token='controlled-ordinary-token'
        current={'upstreams':{'SPHinXsys':'1'*40,'SPHinXsim':'2'*40},'generation':0,
            'node_id':'sha256-'+'e'*64,'corpus_sha256':'f'*64}
        root_descriptor=deepcopy(current)
        context={};deliveries={};artifacts={};published={};trace=[];verified_by_id={}
        real_select=lifecycle.select;reject_science=[False]
        p.verified['report'].update(contract='AUTOMATIC_QUALITY_V3',q1='ADMISSION_EVIDENCE_V3_CHECKED')
        def selected(*args):return h.view(),deepcopy(current),p.root,None
        def authority(project,path,config,pin):
            actual=detector.detection(path);trace.append('CONTROLLED_AUTHORITY_AND_REAL_DETECTION')
            return {'workflow_run':context['actor'],'upstreams':actual['upstreams']}
        def produce(project,parent,base,target,pair,policy,descriptor,history,output,*args,**kwargs):
            # Named miniature construction/science boundary, not a Native v5 package.
            practical_profile=getattr(self,'practical_profile',False)
            if practical_profile:
                from test_step986a_practical import facts as practical_facts, practical
                facts=practical_facts();rules=practical()
            else:
                facts=quality_fixtures.facts();rules=quality_fixtures.rules()
            target_facts=deepcopy(facts)
            losses=9 if practical_profile and reject_science[0] else 2 if reject_science[0] or practical_profile and descriptor['generation']==1 else 0
            for i in range(losses):target_facts['combined/'+str(i)]['hits']['5']=False
            decision=quality.decision(rules,facts,target_facts,facts)
            if practical_profile and not reject_science[0]:
                self.assertEqual(decision['status'],'PASS' if descriptor['generation']==0 else 'PASS_WITH_WARNINGS')
            cid='sha256-'+digest({'pair':pair,'parent':descriptor,'quality':decision})
            p.verified.update(candidate_id=cid,eligible=decision['accepted'],parent={'node_id':cid,'generation':descriptor['generation']+1,
                'upstreams':pair,'corpus_sha256':digest(pair)})
            p.verified['report'].update(candidate_id=cid,decision=decision,accepted=decision['accepted'],
                observations={'base':facts,'target':target_facts,'anchor':facts},
                status='QUALITY_ACCEPTED' if decision['accepted'] else 'QUALITY_REVIEW_REQUIRED',
                P8='ELIGIBLE' if decision['accepted'] else 'P8_BLOCKED',reasons=decision['reasons'])
            verified_by_id[cid]=deepcopy(p.verified)
            shutil.copytree(p.root,output);trace.append('CONTROLLED_CONSTRUCTION_REAL_V3_DECISION')
            return deepcopy(p.verified)
        def clone(work,*args):work.mkdir(exist_ok=True)
        api=p.client._api
        def request(method,path,*args,**kwargs):
            run=context['actor']['run_id'];base='/repos/'+p.policy['repository']
            match=re.search(r'/actions/runs/([0-9]+)/',path)
            if match:run=int(match[1])
            if method=='GET':
                if path==base:return {'id':p.policy['repository_id'],'full_name':p.policy['repository'],'private':True}
                if path==base+'/git/ref/heads/'+p.config['default_branch']:
                    return {'ref':'refs/heads/'+p.config['default_branch'],'object':{'sha':p.config['implementation_revision']}}
                if '/actions/runs/' in path and '/artifacts?' in path:return {'total_count':1,'artifacts':[artifacts[run]]}
                if path.endswith('/attempts/1/jobs?per_page=100&page=1'):
                    return {'total_count':2,'jobs':[{'name':name,'id':offset+run,'run_id':run,
                        'head_sha':p.config['implementation_revision'],'status':'completed','conclusion':'success'}
                        for name,offset in (('continuous-candidate',900),('automatic-parent-writer',800))]}
                if path.endswith('/attempts/1'):
                    return {'id':run,'run_attempt':1,'event':'schedule','head_sha':p.config['implementation_revision'],
                        'head_branch':p.config['default_branch'],'repository':{'id':p.policy['repository_id'],'full_name':p.policy['repository']},
                        'path':p.config['workflow_path'],'workflow_id':10,'created_at':'2026-12-02T00:00:00Z',
                        'actor':{'id':9,'type':'User','login':'ControlledOwner'},'triggering_actor':{'id':9,'type':'User'}}
                if '/actions/workflows/' in path:return {'id':10,'path':p.config['workflow_path']}
                if '/releases/tags/' in path:return deepcopy(published.get(path.rsplit('/',1)[1]))
                if '/releases/' in path and path.rsplit('/',1)[1].isdigit():
                    number=int(path.rsplit('/',1)[1])
                    choices=list(published.values())+([p.release] if p.release is not None else [])
                    return deepcopy(next(v for v in choices if v['id']==number))
            value=api(method,path,*args,**kwargs)
            if method=='POST' and path.endswith('/releases'):
                p.release['id']=100+run;value=deepcopy(p.release)
            if method=='PATCH' and '/releases/' in path:published[p.release['tag_name']]=deepcopy(p.release)
            return value
        def download_zip(client,binding,destination):
            raw=deliveries[context['actor']['run_id']];destination.write_bytes(raw);trace.append('ORIGINAL_ARTIFACT_BYTES_DELIVERED')
        def artifact_delivery(run,out):
            data=io.BytesIO()
            with zipfile.ZipFile(data,'w') as archive:
                for f in out.rglob('*'):
                    if f.is_file():archive.write(f,f.relative_to(out).as_posix())
            deliveries[run]=data.getvalue();artifacts[run]={'id':700+run,'name':f'ci-v2-continuous-{run}-1',
                'expired':False,'size_in_bytes':len(deliveries[run]),'digest':'sha256:'+hashlib.sha256(deliveries[run]).hexdigest(),
                'workflow_run':{'id':run,'repository_id':p.policy['repository_id'],'head_sha':p.config['implementation_revision']}}
        def protocol(config,binding,person,token,revalidate):
            self.assertEqual(token,'controlled-app-token');revalidate()
            model=audit_fixtures.GitModel(config,binding);h.models[binding['decision']['transaction_id']]=model
            return audit._IsolatedGitProtocol(model,config,binding)
        with ExitStack() as stack:
            if getattr(self,'diagnostic_failure',False):
                stack.enter_context(patch.object(quality,'attribution',side_effect=ValueError('CONTROLLED_DIAGNOSTIC_FAILURE')))
            for obj,name,kwargs in [
                (lifecycle.genuine,'deployment',{'return_value':(p.config,'{}','0'*64)}),
                (lifecycle.policy_api,'load',{'return_value':p.policy}),
                (lifecycle.completion,'Client',{'return_value':p.client}),
                (lifecycle.writer,'observe',{'side_effect':lambda *a,**kw:deepcopy(context)}),
                (lifecycle,'select',{'side_effect':selected}),
                (lifecycle.derived,'GitState',{'return_value':h.store}),
                (lifecycle.genuine.scheduled,'load',{'return_value':{}}),
                (lifecycle.genuine.scheduled,'mutex',{}),
                (lifecycle.genuine,'_clone_sources',{'side_effect':clone}),
                (lifecycle.native,'produce',{'side_effect':produce}),
                (lifecycle.native,'verify',{'side_effect':lambda project,root,policy,cid,parent:deepcopy(verified_by_id[cid])}),
                (lifecycle.writer,'protocol',{'side_effect':protocol}),
                (historical,'_download',{'side_effect':download_zip}),
                (p.client,'_api',{'side_effect':request})]:stack.enter_context(patch.object(obj,name,**kwargs))
            stack.enter_context(patch('src.native_runtime_contract.authority',side_effect=authority))
            stack.enter_context(patch.dict(os.environ,{k:'true' for k in (
                'AUTOMATIC_LIFECYCLE_ENABLED','CONTINUOUS_CONSTRUCTION_ENABLED','CONTINUOUS_PUBLICATION_ENABLED')}))
            stack.enter_context(patch.dict(os.environ,{'AUTOMATIC_LIFECYCLE_POLICY_PATH':
                'configs/ci_v2_automatic_lifecycle_policy_step97.json'}))
            for generation in (1,2):
                p.release=None;run=generation
                actor={**h.actor,'run_id':run,'repository':p.policy['repository'],'repository_id':p.policy['repository_id'],
                    'branch':p.config['default_branch'],'actor_login':'ControlledOwner','run_created_at':'2026-12-02T00:00:00+00:00'}
                origin={k:p.config[k] for k in ('repository','repository_id','implementation_revision','workflow_path')}
                origin.update(run_id=run,run_attempt=1,workflow_id=10,job_id=900+run,event='schedule')
                context.update(actor=actor,origin=origin,ruleset_observation={'mode':'CONTROLLED'})
                pair={'SPHinXsys':str(generation*2+1)*40,'SPHinXsim':str(generation*2+2)*40}
                detection=p.work/('detection'+str(run)+'.json')
                write_json(detection,{repo:{'baseline_commit':current['upstreams'][repo],'latest_commit':pair[repo],
                    'update_available':True,'branch':'master' if repo=='SPHinXsys' else 'main'} for repo in pair})
                out=p.work/('build'+str(run));result=lifecycle.build(ROOT,detection,p.work/('work'+str(run)),out)
                self.assertEqual(result['status'],'NATIVE_CANDIDATE_BUILT')
                if getattr(self,'diagnostic_failure',False):self.assertFalse(result['scientific_diagnostics_written'])
                artifact_delivery(run,out)
                pre=lifecycle.pre_token(ROOT,p.work/('pre'+str(run)))
                self.assertEqual(pre['status'],'AUTOMATIC_PRETOKEN_VERIFIED');trace.append('REAL_PRETOKEN_AND_P8')
                env={'ACTUAL_WRITER_INSTALLATION_ID':str(app_gate.INSTALLATION_ID),'PARENT_AUTHORITY_AUDIT_TOKEN':'controlled-app-token'}
                def installation(endpoint,token=None):
                    self.assertEqual(token,env['PARENT_AUTHORITY_AUDIT_TOKEN'])
                    return {'total_count':1,'repositories':[{'id':app_gate.REPOSITORY_ID,'full_name':app_gate.REPOSITORY}]}
                app_gate.verify_token(env,installation);trace.append('CONTROLLED_INSTALLATION_SCOPE_INTERFACE')
                with patch.dict(os.environ,env):advanced=lifecycle.publish_and_advance(ROOT,p.work/('advance'+str(run)))
                self.assertEqual(advanced['status'],'PARENT_ADVANCED');self.assertEqual(h.view()['generation'],generation)
                current=deepcopy(p.verified['parent']);trace.append('REAL_RELEASE_BYTES_AUDIT_REGISTRY_READBACK_AND_REUSE')
            # Run the production selector and both archived-generation adapters,
            # not only the test's selected() convenience boundary.
            selected_work=p.work/'verified-lineage';selected_work.mkdir()
            def audit_transport(config,binding,token):return h.models[binding['decision']['transaction_id']]
            with patch.object(lifecycle.writer,'observe_rules'), \
                 patch.object(lifecycle,'_root',return_value=(h.registry,root_descriptor,p.root,None)), \
                 patch.object(lifecycle.writer,'GitHubAuditTransport',side_effect=audit_transport):
                selected_view,reused,_,_=real_select(ROOT,p.config,p.policy,p.client,selected_work,h.store)
            self.assertEqual(selected_view['generation'],2);self.assertEqual(reused,current)
            trace.append('PRODUCTION_SELECT_ORIGIN_COMPLETED_AUDIT_RETRIEVE_NOTICES_AND_REUSE')
            before=len(p.mutations);context['actor']['run_id']=3
            unchanged=p.work/'unchanged.json'
            write_json(unchanged,{repo:{'baseline_commit':pair[repo],'latest_commit':pair[repo],
                'update_available':False,'branch':'master' if repo=='SPHinXsys' else 'main'} for repo in pair})
            self.assertEqual(lifecycle.build(ROOT,unchanged,p.work/'unchanged-work',p.work/'no-update'),{'status':'NO_UPDATE'})
            trace.append('NO_UPDATE_WITHOUT_PUBLICATION_OR_ADVANCEMENT')
            reject_science[0]=True
            context['actor']={**context['actor'],'run_id':3};context['origin']={**context['origin'],'run_id':3,'job_id':903}
            rejected_pair={'SPHinXsys':'7'*40,'SPHinXsim':'8'*40};rejected_detection=p.work/'rejected-detection.json'
            write_json(rejected_detection,{repo:{'baseline_commit':current['upstreams'][repo],'latest_commit':rejected_pair[repo],
                'update_available':True,'branch':'master' if repo=='SPHinXsys' else 'main'} for repo in rejected_pair})
            rejected_out=p.work/'rejected-build'
            rejected=lifecycle.build(ROOT,rejected_detection,p.work/'rejected-work',rejected_out)
            self.assertFalse(rejected['eligible']);artifact_delivery(3,rejected_out)
            self.assertEqual(lifecycle.pre_token(ROOT,p.work/'rejected-pre')['status'],'QUALITY_REJECTED')
            with patch.dict(os.environ,env):denied=lifecycle.publish_and_advance(ROOT,p.work/'rejected-advance')
            self.assertEqual(denied['status'],'QUALITY_REJECTED');self.assertEqual(denied['writes'],'NONE')
            trace.append('REAL_V3_LOSS_REJECTION_PRETOKEN_AND_ADVANCE_NO_WRITES')
            with patch.object(lifecycle.completion,'retrieve_build',side_effect=lambda *a: (_ for _ in ()).throw(ValueError('BUILD_ARTIFACT_MISSING'))):
                with self.assertRaisesRegex(ValueError,'BUILD_ARTIFACT_MISSING'):lifecycle.pre_token(ROOT,p.work/'missing-artifact')
            self.assertEqual(len(p.mutations),before);self.assertEqual(h.view()['generation'],2)
        INTEGRATION_OBSERVATIONS['practical_two_generation_local_model' if getattr(self,'practical_profile',False) else 'two_generation_local_model']={'status':'PASS','generations':2,'trace':trace,
            'authority':'CONTROLLED_BOUNDARY','construction':'MINIATURE_CONTROLLED_BOUNDARY',
            'science':'REAL_PRACTICAL_C_ON_CONTROLLED_FACTS' if getattr(self,'practical_profile',False) else 'REAL_V3_PURE_DECISION_ON_CONTROLLED_FACTS',
            'artifact':'REAL_ORIGIN_BINDING_ZIP_HASH_AND_SAFE_EXTRACTION',
            'release':'STATEFUL_API_MODEL_IMMUTABLE_ASSET_BYTES_NO_ADMIN_SETTINGS',
            'parent':'REAL_TRANSACTION_REGISTRY_SELECT_ORIGIN_COMPLETION_AND_RELEASE_RETRIEVE_WITH_EXISTING_GIT_MODEL',
            'hosted':'NOT EXECUTED','production_permission_profile':'NOT_EXECUTED_HOSTED_TOKEN_SCOPE_UNVERIFIED'}


if __name__=='__main__':unittest.main()
