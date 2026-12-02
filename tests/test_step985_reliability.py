"""Step 98.5 controlled local models; no Hosted success or reference approval."""
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock,patch
from urllib.error import HTTPError,URLError
import http.client,io,json,tempfile,unittest
from contextlib import redirect_stdout
from src import automatic_release as r,automatic_lifecycle as life,derived_parent_registry as state
from src import quality_admission as q,gradio_deployment_adapter as adapter
from src.corpus_snapshot import read_json
import test_automatic_transport as pub
import test_automatic_lifecycle as lineage
import test_quality_admission_v3 as science
import test_step98_reader_credentials as readers
from scripts import automatic_lifecycle as cli

ROOT=Path(__file__).resolve().parents[1]
class ReliabilityTests(unittest.TestCase):
    def publication(self):
        h=pub.PublicationTests();h.setUp();self.addCleanup(h.doCleanups);return h
    def lineage(self):
        h=lineage.LifecycleTests();h.setUp();self.addCleanup(h.doCleanups);return h
    def test_selected_read_retry_success_and_exhaustion(self):
        with patch.object(r.time,'sleep') as sleep:
            op=Mock(side_effect=[TimeoutError(),7]);self.assertEqual(r.retry_read(op),7);self.assertEqual(op.call_count,2)
            op=Mock(side_effect=TimeoutError())
            with self.assertRaises(TimeoutError):r.retry_read(op)
            self.assertEqual(op.call_count,2);self.assertEqual(sleep.call_count,2)
    def test_nontransient_errors_never_retry(self):
        for error in (PermissionError(),ValueError('HASH_MISMATCH'),HTTPError('x',403,'',{},None),HTTPError('x',429,'',{},None)):
            op=Mock(side_effect=error)
            with self.subTest(error=type(error).__name__),self.assertRaises(type(error)):r.retry_read(op)
            self.assertEqual(op.call_count,1)
    def test_typed_sanitized_transport_context_only(self):
        from src.candidate_release_archive import ArchiveError
        error=ArchiveError('SAFE');error.__context__=URLError(TimeoutError())
        self.assertTrue(r.transient_read_error(error))
        self.assertFalse(r.transient_read_error(ValueError('timeout')))
    def test_partial_download_retries_into_fresh_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            calls=[]
            def download(client,asset,path,expected):
                calls.append(path);self.assertFalse(path.exists());path.write_bytes(b'partial' if len(calls)==1 else b'complete')
                if len(calls)==1:raise http.client.IncompleteRead(b'partial')
            with patch.object(r.completion,'_download',side_effect=download),patch.object(r.time,'sleep'):
                path=Path(tmp)/'final';r._download(None,{},path,'x')
            self.assertEqual(path.read_bytes(),b'complete');self.assertNotEqual(calls[0],calls[1])
    def test_final_release_failures_block_without_repeated_mutations(self):
        variants=['mutable','missing_immutable','id','tag','inventory','asset_id','hash','size','source','bytes']
        for variant in variants:
            with self.subTest(variant=variant):
                h=self.publication();original=h.client._api
                def api(method,path,*args,**kwargs):
                    value=original(method,path,*args,**kwargs)
                    if method=='GET' and '/releases/4' in path and value.get('draft') is False:
                        if variant=='mutable':value['immutable']=False
                        if variant=='missing_immutable':value.pop('immutable')
                        if variant=='id':value['id']=True
                        if variant=='tag':value['tag_name']='other'
                        if variant=='inventory':value['assets'].pop()
                        if variant=='asset_id':value['assets'][0]['id']=True
                        if variant=='hash':value['assets'][0]['digest']='sha256:'+'0'*64
                        if variant=='size':value['assets'][0]['size']+=1
                        if variant=='source':value['target_commitish']='0'*40
                        if variant=='bytes':h.failure='corrupt-bytes'
                    return value
                with patch.object(h.client,'_api',side_effect=api),self.assertRaises(ValueError):h.execute()
                self.assertEqual([x[0] for x in h.mutations],['POST','UPLOAD','UPLOAD','UPLOAD','PATCH'])
                self.assertEqual(read_json(h.work/'publication/publication-state.json')['status'],'REMOTE_STATE_UNCERTAIN')
    def test_publication_timeout_does_not_override_stale_parent(self):
        h=self.publication();h.failure='publish-timeout'
        def validate():
            if h.release and not h.release['draft']:raise ValueError('STALE_PARENT')
        with self.assertRaises(ValueError):r.publish(h.work,h.client,h.config,h.policy,h.root,h.verified,{},validate,h.work/'publication')
        self.assertEqual(sum(m=='PATCH' for m,_ in h.mutations),1)
    def test_publication_receipt_io_failure_does_not_revoke_success(self):
        h=self.publication();original=r.write_json
        def write(path,value):
            if Path(path).name=='publication-state.json':raise OSError('private diagnostic')
            return original(path,value)
        with patch.object(r,'write_json',side_effect=write):result=h.execute()
        self.assertEqual(result['release_id'],4);self.assertFalse(h.client.automatic_publication_receipt_written)
    def test_publication_failure_never_initializes_parent(self):
        h=readers.ReaderCredentialTests();h.setUp();self.addCleanup(h.doCleanups);h.coordinator()
        with patch.dict('os.environ',h.environment('advance'),clear=True),patch.object(life.releases,'publish',side_effect=ValueError('VERIFY_FAILED')):
            with self.assertRaises(ValueError):life.publish_and_advance(ROOT,h.root/'failed')
        h.protocol.assert_not_called();h.advance.assert_not_called()
    def test_transaction_locator_required_before_first_audit_write(self):
        h=readers.ReaderCredentialTests();h.setUp();self.addCleanup(h.doCleanups);h.coordinator()
        original=life.write_json
        def write(path,value):
            if Path(path).name=='transaction-state.json':raise OSError()
            return original(path,value)
        with patch.dict('os.environ',h.environment('advance'),clear=True),patch.object(life,'write_json',side_effect=write):
            with self.assertRaises(OSError):life.publish_and_advance(ROOT,h.root/'failed')
        h.protocol.assert_not_called();h.advance.assert_not_called()
    def test_later_transaction_receipt_failure_is_visible_after_success(self):
        h=readers.ReaderCredentialTests();h.setUp();self.addCleanup(h.doCleanups);h.coordinator()
        original=life.write_json;seen=[]
        def write(path,value):
            if Path(path).name=='transaction-state.json':
                seen.append(deepcopy(value))
                if len(seen)>1:raise OSError()
            return original(path,value)
        def protocol(*args):
            self.assertEqual(seen[0]['phase'],'BEFORE_AUDIT_INITIALIZATION');return object()
        h.protocol.side_effect=protocol
        with patch.dict('os.environ',h.environment('advance'),clear=True),patch.object(life,'write_json',side_effect=write):
            result=life.publish_and_advance(ROOT,h.root/'success')
        self.assertEqual(result['status'],'PARENT_ADVANCED');self.assertFalse(result['transaction_receipt_written'])
    def test_cli_optional_result_receipt_failure_after_proven_success(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(cli.lifecycle,'publish_and_advance',return_value={'status':'PARENT_ADVANCED'}),patch.object(cli,'write_json',side_effect=OSError()),redirect_stdout(io.StringIO()) as output:
            self.assertEqual(cli.main(['advance','--work',tmp]),0)
        self.assertFalse(json.loads(output.getvalue())['receipt_written'])
    def test_incomplete_or_conflicting_completion_never_reconciles(self):
        for variant in ('incomplete','registry','parent','claim'):
            with self.subTest(variant=variant):
                h=self.lineage();view=h.view();entry,item,p,model=h.proposal(view);complete=p.complete
                def lost(*args):
                    if variant=='incomplete':raise TimeoutError()
                    complete(*args)
                    if variant=='claim':p._nonce='wrong'
                    if variant in ('registry','parent'):
                        original=h.store.read
                        def read(sha):
                            value=deepcopy(original(sha))
                            if sha!=view['head']:
                                if variant=='registry':value['registry.json']={}
                                else:value['parent']='f'*40
                            return value
                        h.store.read=read
                    raise TimeoutError()
                with patch.object(p,'complete',side_effect=lost) as operation:
                    result=state.advance(h.store,view,'next',entry,item,p,lambda:None)
                self.assertEqual(result['status'],'STATE_UNCERTAIN');self.assertEqual(operation.call_count,1)
    def test_failed_original_writer_still_rejected(self):
        producer={'event':'schedule','run_id':1,'run_attempt':1,'workflow_id':2,'implementation_revision':'a'*40}
        config={'repository':'o/r','repository_id':1,'workflow_path':'.github/workflows/w.yml','default_branch':'main'}
        actor={**config,'workflow_id':2,'run_id':1,'run_attempt':1,'event':'schedule','branch':'main','commit_sha':'a'*40,'actor_id':3,'actor_login':'user','run_created_at':'2026-01-01T00:00:00+00:00'};actor.pop('default_branch')
        run={'actor':{'id':3,'type':'User','login':'user'},'triggering_actor':{'id':3,'type':'User'},'created_at':'2026-01-01T00:00:00Z','workflow_id':2}
        client=Mock();client._api.side_effect=[run,{'total_count':1,'jobs':[{'name':'automatic-parent-writer','head_sha':'a'*40,'status':'completed','conclusion':'failure'}]}]
        # Establish a real completed controlled audit/data transition, then let
        # the production selector reject its failed original Writer job.
        from src import automatic_writer as writer,parent_authority_git_audit as audit
        from src.corpus_snapshot import digest
        from test_parent_authority_git_audit import GitModel
        h=self.lineage();view=h.view();parent={'generation':0}
        reference={'kind':'AUTOMATIC_PARENT_REFERENCE_V1','node_id':'sha256-'+'b'*64,'parent':parent,'policy_sha256':h.policy['policy_sha256']}
        entry={'entry_kind':'AUTOMATIC_ADMITTED_PARENT_V1','authority':'BUILD_CANDIDATE','reference':reference,'expected_reference_sha256':digest(reference)}
        receipt,cfg,binding,_=writer.transaction(h.policy,{'implementation_revision':'a'*40},view,'next',entry,h.release,{'actor':actor,'origin':producer})
        protocol=audit._IsolatedGitProtocol(GitModel(cfg,binding),cfg,binding)
        result=state.advance(h.store,view,'next',entry,receipt,protocol,lambda:None)
        self.assertEqual(result['status'],'PARENT_ADVANCED');self.assertEqual(protocol.inspect()['status'],'COMPLETED_REVIEW_REQUIRED')
        client._api.side_effect=[{'ref':'refs/heads/main','object':{'sha':'a'*40}},run,{'total_count':1,'jobs':[{'name':'automatic-parent-writer','head_sha':'a'*40,'status':'completed','conclusion':'failure'}]}]
        config['implementation_revision']='a'*40
        with patch.object(life.writer,'observe_rules'),patch.object(life,'_root',return_value=(h.registry,parent,ROOT,None)),patch.object(life.completion,'origin',return_value=producer),self.assertRaisesRegex(ValueError,'DERIVED_WRITER_NOT_COMPLETED'):
            life.select(ROOT,config,h.policy,client,ROOT,h.store)
    def test_failed_selection_never_activates(self):
        from test_gradio_deployment_adapter import Driver
        class ControlledDriver(Driver,adapter.DeploymentDriver):pass
        driver=ControlledDriver();policy={'deployment_path':'x','deployment_sha256':'a'*64}
        settings={'schema_version':1,'kind':'VERIFIED_GRADIO_DRIVER_V1','enabled':True,'storage_root':'/tmp/unused','queries':['test']}
        with patch.object(life.genuine,'_checkout'),patch.object(life.policy_api,'load',return_value=policy),patch('src.continuous_build_policy._read_pinned',return_value=settings),patch.object(life,'select',side_effect=ValueError('BLOCKED')) as select,patch.object(driver,'activate') as activate:
            with self.assertRaisesRegex(ValueError,'BLOCKED'):adapter.deploy_selected(ROOT,{},policy,Mock(),Mock(),ROOT,driver,app_python='/fixture/python')
        select.assert_called_once();activate.assert_not_called()
    def test_attribution_preserves_official_rejection_and_full_population(self):
        base=science.facts();target=deepcopy(base);anchor=deepcopy(base)
        target['combined/0']['unknown']=True;target['combined/0']['hits']={'5':False,'10':False}
        target['combined/1']['hits']['10']=False
        decision=q.decision(science.rules(),base,target,anchor);saved=deepcopy(decision)
        result=q.attribution({'base':base,'target':target,'anchor':anchor},decision)
        self.assertEqual(decision,saved);self.assertEqual(q.decision(science.rules(),base,target,anchor),saved)
        self.assertFalse(result['official_accepted']);self.assertTrue(result['supplementary_only'])
        detail=result['modes']['combined'];self.assertEqual(detail['official_n'],40)
        self.assertEqual(detail['cutoffs']['10']['resolved_reference_regressions'],['combined/1'])
        self.assertEqual(detail['cutoffs']['10']['unresolved_reference_losses'],['combined/0'])
