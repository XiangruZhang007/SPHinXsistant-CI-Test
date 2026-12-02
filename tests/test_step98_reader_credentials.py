"""Workflow read-credential propagation through real Root/Notices download gates.

HTTP bytes, Hosted authority, science decisions and all write boundaries are
explicit fixtures. No real credentials, schedule context or remote mutations.
"""
from contextlib import ExitStack, redirect_stdout
from pathlib import Path
import hashlib, io, json, os, unittest
from unittest.mock import Mock, patch

import yaml
from src import automatic_lifecycle as lifecycle, trusted_snapshot as trust
from src import candidate_promotion_policy as promotion
from src.corpus_snapshot import digest, write_json
from scripts import automatic_lifecycle as cli
import test_notices_delivery as notices_fixtures

PROJECT=Path(__file__).resolve().parents[1]
WORKFLOW_TOKEN='fixture-workflow-read-credential'
WRITER_TOKEN='fixture-dedicated-state-writer-credential'


def execution_step(operation):
    jobs=yaml.safe_load((PROJECT/'.github/workflows/upstream_refresh.yml').read_text())['jobs']
    job=jobs['continuous-candidate' if operation=='build' else 'automatic-parent-writer']
    return job,next(s for s in job['steps']
        if 'scripts/automatic_lifecycle.py '+operation in s.get('run',''))


class ReaderCredentialTests(unittest.TestCase):
    def setUp(self):
        self.fixture=notices_fixtures.NoticesDeliveryTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.root=self.fixture.root
        self.reference=self.fixture.ref
        entry={'reference':self.reference,'expected_reference_sha256':digest(self.reference)}
        self.registry={'schema_version':2,'baselines':{'root':entry}}
        self.registry_raw=(json.dumps(self.registry,sort_keys=True)+'\n').encode()
        self.parent={'node_id':self.reference['node_id'],'generation':0}
        self.config={'repository':self.fixture.repository,'repository_id':self.fixture.repository_id,
            'registry_path':'configs/registry.json','continuous_policy_path':'configs/source.json',
            'continuous_policy_sha256':'c'*64,'implementation_revision':'d'*40}
        self.policy={'repository':self.config['repository'],'repository_id':self.config['repository_id'],'schema_version':3,'initial_parent_key':'root',
            'root_registry_canonical_sha256':digest(self.registry),'root_revision':'e'*40,
            'root_registry_sha256':hashlib.sha256(self.registry_raw).hexdigest(),
            'build_fingerprint':'f'*64,'historical_rows_sha256':hashlib.sha256(b'[]\n').hexdigest(),
            'derived_ref':'refs/heads/ci-v2-authority-audit/derived-parent-state-v3',
            'max_generations':8,'policy_sha256':'a'*64}
        self.tokens=[]

    def environment(self,operation):
        _,step=execution_step(operation)
        mappings={'${{ secrets.GITHUB_TOKEN }}':WORKFLOW_TOKEN,
            '${{ steps.app-token.outputs.token }}':WRITER_TOKEN,
            '${{ steps.app-token.outputs.installation-id }}':'42'}
        # Only known test markers are substituted, never real secret values.
        return {**{k:v for k,v in self.fixture.env.items() if k!='TRUSTED_RELEASE_TOKEN'},
            **{name:mappings[value] for name,value in step['env'].items()}}

    def root_boundaries(self):
        stack=ExitStack();self.addCleanup(stack.close)
        def request(url,*,binary=False,token=None):
            self.tokens.append(token)
            if token!=WORKFLOW_TOKEN:
                raise trust.c.GateError('AUTHENTICATION_FAILED','Fixture read access denied')
            return self.fixture.request(url,binary=binary,token=token)
        stack.enter_context(patch.object(trust,'_request',side_effect=request))
        stack.enter_context(patch.object(lifecycle.scope,'_read_pinned',return_value=self.registry))
        stack.enter_context(patch.object(lifecycle.scope,'load_policy',return_value={}))
        stack.enter_context(patch.object(lifecycle.scope,'_parent',
            return_value=('root',self.registry['baselines']['root'],None)))
        stack.enter_context(patch.object(lifecycle.source,'_git',
            side_effect=lambda project,*args:self.registry_raw if args[0]=='show' else b''))
        def restore(project,archive,destination,reference,pin,*,notices_path):
            # The fixture archive is intentionally not a scientific package;
            # the real Notices gate and downloader remain active here.
            self.assertEqual(trust.verify_notices(reference,pin,notices_path)['status'],'NOTICES_VERIFIED')
            Path(destination).mkdir()
            return {}
        self.restore=stack.enter_context(patch.object(trust,'restore',side_effect=restore))
        stack.enter_context(patch.object(lifecycle.anchor,'qualify_parent_anchor',return_value={
            'status':'QUALIFIED','execution':'NO_FRESH_REPLAY','historical_rows':[]}))
        stack.enter_context(patch.object(lifecycle.source,'verify',return_value={'generation':0}))
        stack.enter_context(patch.object(lifecycle.native,'parent_descriptor',return_value=self.parent))
        return stack

    def run_root(self,operation,name='root'):
        with patch.dict(os.environ,self.environment(operation),clear=True):
            client=lifecycle.completion.Client(self.config['repository'],os.environ.get('GH_TOKEN'))
            return lifecycle._root(PROJECT,self.config,self.policy,client,self.root/name)

    def coordinator(self,*,decision='APPROVED_RELEASE_ELIGIBLE',eligible=True):
        stack=self.root_boundaries()
        self.actor={'run_id':701,'run_attempt':1}
        self.view={'head':'b'*40,'generation':0}
        self.candidate='sha256-'+'c'*64
        observed={'actor':self.actor,'ruleset_observation':{}}
        stack.enter_context(patch.object(lifecycle.genuine,'deployment',return_value=(self.config,None,None)))
        stack.enter_context(patch.object(lifecycle.policy_api,'load',return_value=self.policy))
        self.observe=stack.enter_context(patch.object(lifecycle.writer,'observe',return_value=observed))
        def retrieve(client,config,run,attempt,destination):
            self.assertEqual(client.token,WORKFLOW_TOKEN)
            destination.mkdir();(destination/'run').mkdir()
            write_json(destination/'selection.json',{'view':self.view,'parent':self.parent,
                'policy_sha256':self.policy['policy_sha256'],'producer':self.actor,'candidate_id':self.candidate})
            return {},{'id':702}
        stack.enter_context(patch.object(lifecycle.completion,'retrieve_build',side_effect=retrieve))
        self.store=Mock();self.store.head.return_value=self.view['head']
        self.state=stack.enter_context(patch.object(lifecycle.derived,'GitState',return_value=self.store))
        def select(project,config,policy,client,work,store):
            _,parent,folder,history=lifecycle._root(project,config,policy,client,work/'root')
            return self.view,parent,folder,history
        stack.enter_context(patch.object(lifecycle,'select',side_effect=select))
        stack.enter_context(patch.object(promotion,'assess_automatic',return_value={'decision':decision}))
        stack.enter_context(patch.object(lifecycle.native,'verify',return_value={
            'candidate_id':self.candidate,'eligible':eligible,'parent':self.parent,
            'report':{'reasons':['FIXTURE_SCIENTIFIC_REJECTION']}}))
        self.publish=stack.enter_context(patch.object(lifecycle.releases,'publish',return_value={'release_id':703}))
        stack.enter_context(patch.object(lifecycle.writer,'transaction',return_value=({'transition_id':'t','old_registry_sha256':'1'*64,'new_registry_sha256':'2'*64,'entry_sha256':'3'*64}, {'ref':'refs/heads/audit','genesis_sha':'4'*40}, {'request_sha256':'5'*64}, {})))
        self.protocol=stack.enter_context(patch.object(lifecycle.writer,'protocol',return_value=object()))
        def advance(*args):
            args[-1]()  # Exercise the unchanged final authority revalidation.
            return {'status':'PARENT_ADVANCED'}
        self.advance=stack.enter_context(patch.object(lifecycle.derived,'advance',side_effect=advance))
        return stack

    def no_writes(self):
        self.publish.assert_not_called();self.advance.assert_not_called();self.protocol.assert_not_called()

    def test_existing_build_and_both_writer_phases_download_all_three_root_assets(self):
        self.root_boundaries()
        for operation in ('build','pre-token','advance'):
            with self.subTest(operation=operation):
                self.run_root(operation,operation)
                folder=self.root/operation
                self.assertEqual((folder/'root.tar.gz').read_bytes(),self.fixture.data[51])
                self.assertEqual((folder/'root-rows.json').read_bytes(),self.fixture.data[52])
                self.assertEqual((folder/'root-notices.zip').read_bytes(),self.fixture.data[53])
        self.assertEqual(len(self.tokens),36)  # 4 authenticated requests per asset.
        self.assertTrue(all(token==WORKFLOW_TOKEN for token in self.tokens))

    def test_original_missing_alias_reproduces_notices_failure_after_two_downloads(self):
        self.root_boundaries();env=self.environment('pre-token');env.pop('TRUSTED_RELEASE_TOKEN')
        with patch.dict(os.environ,env,clear=True):
            client=lifecycle.completion.Client(self.config['repository'],os.environ['GH_TOKEN'])
            with self.assertRaises(trust.c.GateError) as caught:
                lifecycle._root(PROJECT,self.config,self.policy,client,self.root/'old-root')
        self.assertEqual(caught.exception.status,'AUTHENTICATION_FAILED')
        self.assertEqual((self.root/'old-root/root.tar.gz').read_bytes(),self.fixture.data[51])
        self.assertEqual((self.root/'old-root/root-rows.json').read_bytes(),self.fixture.data[52])
        self.assertFalse((self.root/'old-root/root-notices.zip').exists())
        self.assertEqual(len(self.tokens),8);self.restore.assert_not_called()

    def test_missing_empty_or_whitespace_notice_credential_is_not_optional(self):
        self.root_boundaries()
        for index,value in enumerate((None,'','invalid token')):
            env=self.environment('pre-token')
            if value is None:env.pop('TRUSTED_RELEASE_TOKEN')
            else:env['TRUSTED_RELEASE_TOKEN']=value
            with self.subTest(index=index),patch.dict(os.environ,env,clear=True):
                with self.assertRaises(trust.c.GateError) as caught:
                    lifecycle._root(PROJECT,self.config,self.policy,
                        lifecycle.completion.Client(self.config['repository'],WORKFLOW_TOKEN),self.root/str(index))
                self.assertEqual(caught.exception.status,'AUTHENTICATION_FAILED')
        self.restore.assert_not_called()

    def test_syntactically_valid_unauthorized_notice_credential_is_rejected(self):
        self.root_boundaries();env=self.environment('advance');env['TRUSTED_RELEASE_TOKEN']='fixture-denied-reader'
        with patch.dict(os.environ,env,clear=True):
            with self.assertRaises(trust.c.GateError) as caught:
                lifecycle._root(PROJECT,self.config,self.policy,
                    lifecycle.completion.Client(self.config['repository'],WORKFLOW_TOKEN),self.root/'denied')
        self.assertEqual(caught.exception.status,'AUTHENTICATION_FAILED')
        self.assertFalse((self.root/'denied/root-notices.zip').exists());self.restore.assert_not_called()

    def test_pre_token_real_coordinator_reaches_assessment_without_writer_credential(self):
        self.coordinator()
        with patch.dict(os.environ,self.environment('pre-token'),clear=True):
            self.assertNotIn('PARENT_AUTHORITY_AUDIT_TOKEN',os.environ)
            result=lifecycle.pre_token(PROJECT,self.root/'pre-token')
        self.assertEqual(result['status'],'AUTOMATIC_PRETOKEN_VERIFIED')
        self.assertEqual(result['writer_credential_access'],'NOT_ATTEMPTED')
        self.assertEqual(self.state.call_args.args[2],WORKFLOW_TOKEN)
        self.assertNotIn('writable',self.state.call_args.kwargs);self.no_writes()

    def test_pre_token_cli_quality_rejection_safely_completes_before_mint(self):
        self.coordinator(decision='QUALITY_REJECTED');output=io.StringIO()
        with patch.dict(os.environ,self.environment('pre-token'),clear=True),redirect_stdout(output):
            code=cli.main(['pre-token','--work',str(self.root/'quality-rejected')])
        result=json.loads(output.getvalue())
        self.assertEqual((code,result['status']),(0,'QUALITY_REJECTED'));self.no_writes()
        self.assertNotIn(WORKFLOW_TOKEN,output.getvalue());self.assertNotIn(WRITER_TOKEN,output.getvalue())

    def test_pre_token_cli_missing_notice_credential_preserves_sanitized_failure(self):
        self.coordinator();env=self.environment('pre-token');env.pop('TRUSTED_RELEASE_TOKEN')
        output=io.StringIO()
        with patch.dict(os.environ,env,clear=True),redirect_stdout(output):
            code=cli.main(['pre-token','--work',str(self.root/'missing-notice')])
        result=json.loads(output.getvalue())
        self.assertEqual((code,result['status']),(1,'BLOCKED'));self.no_writes()
        functions=[f['function'] for f in result['diagnostics']['frames']]
        self.assertIn('fetch_notices',functions);self.assertIn('download',functions)
        self.assertTrue(result['receipt_written']);self.assertNotIn(WORKFLOW_TOKEN,output.getvalue())

    def test_advance_uses_ordinary_reader_for_notices_and_separate_writer_for_state(self):
        self.coordinator()
        with patch.dict(os.environ,self.environment('advance'),clear=True):
            result=lifecycle.publish_and_advance(PROJECT,self.root/'advance')
        self.assertEqual(result['status'],'PARENT_ADVANCED')
        self.assertTrue(all(token==WORKFLOW_TOKEN for token in self.tokens))
        self.assertEqual(self.state.call_args.args[2],WRITER_TOKEN)
        self.assertIs(self.state.call_args.kwargs['writable'],True)
        self.assertEqual(self.protocol.call_args.args[3],WRITER_TOKEN)
        self.assertEqual(self.publish.call_args.args[1].token,WORKFLOW_TOKEN)
        self.assertTrue(all(call.kwargs.get('token') is True for call in self.observe.call_args_list))

    def test_advance_quality_failure_still_prevents_publication_and_state_change(self):
        self.coordinator(eligible=False)
        with patch.dict(os.environ,self.environment('advance'),clear=True):
            result=lifecycle.publish_and_advance(PROJECT,self.root/'advance-rejected')
        self.assertEqual(result['status'],'QUALITY_REJECTED');self.assertEqual(result['writes'],'NONE');self.no_writes()

    def test_missing_ordinary_reader_cannot_fall_back_to_privileged_writer(self):
        self.coordinator();env=self.environment('advance');env.pop('GH_TOKEN')
        with patch.dict(os.environ,env,clear=True),self.assertRaisesRegex(ValueError,'PUBLICATION_AUTHORIZATION_UNAVAILABLE'):
            lifecycle.publish_and_advance(PROJECT,self.root/'no-reader')
        self.observe.assert_not_called();self.restore.assert_not_called();self.no_writes()

    def test_root_restore_does_not_download_notices_a_second_time(self):
        self.root_boundaries();self.run_root('pre-token')
        urls=self.fixture.requests
        self.assertEqual(sum(u.endswith('/assets/53') for u in urls),2)  # Metadata plus one binary body.
        self.assertEqual(self.restore.call_count,1)


class WorkflowBoundaryTests(unittest.TestCase):
    def test_reader_aliases_are_step_scoped_and_never_use_the_app_token(self):
        for operation in ('build','pre-token','advance'):
            job,step=execution_step(operation)
            self.assertEqual(step['env']['GH_TOKEN'],'${{ secrets.GITHUB_TOKEN }}')
            self.assertEqual(step['env']['TRUSTED_RELEASE_TOKEN'],'${{ secrets.GITHUB_TOKEN }}')
            self.assertNotIn('TRUSTED_RELEASE_TOKEN',job.get('env',{}))
        job,pre=execution_step('pre-token');_,advance=execution_step('advance')
        self.assertNotIn('PARENT_AUTHORITY_AUDIT_TOKEN',pre['env'])
        self.assertEqual(advance['env']['PARENT_AUTHORITY_AUDIT_TOKEN'],'${{ steps.app-token.outputs.token }}')
        mint=next(s for s in job['steps'] if s.get('id')=='app-token')
        self.assertLess(job['steps'].index(pre),job['steps'].index(mint))
        self.assertLess(job['steps'].index(mint),job['steps'].index(advance))
        self.assertEqual(mint['with']['permission-contents'],'write')
        self.assertIn("github.event_name == 'schedule'",job['if'])
        self.assertNotIn('continue-on-error',pre)


if __name__=='__main__':unittest.main()
