"""Controlled generation/policy boundary tests, not eight Hosted generations."""
from copy import deepcopy
from datetime import datetime,timezone
import hashlib,json,os,tempfile,unittest
from pathlib import Path
from unittest.mock import Mock,patch
from src import automatic_lifecycle as lifecycle,automatic_lifecycle_policy as policies
from src import derived_parent_registry as state,continuous_build_policy as scope
from src.corpus_snapshot import canonical,digest
import test_automatic_lifecycle as fixtures
import test_step97_receipts as receipts
from scripts import automatic_lifecycle as cli

class LimitTests(unittest.TestCase):
    def harness(self,limit):
        h=fixtures.LifecycleTests();h.setUp();self.addCleanup(h.doCleanups)
        raw={k:v for k,v in h.policy.items() if k in policies.FIELDS};raw['max_generations']=limit
        h.policy=policies.validate(raw,hashlib.sha256(canonical(raw)).hexdigest())
        h.store=fixtures.StateModel(h.registry,state.genesis(h.registry,h.policy));return h
    def test_existing_two_generation_history_remains_valid(self):
        h=self.harness(2)
        for i in (1,2):self.assertEqual(h.advance(h.view(),'p'+str(i),i)[0]['status'],'PARENT_ADVANCED')
        self.assertEqual(h.view()['generation'],2)
    def test_twelve_valid_fixture_generations_without_eight_generation_exhaustion(self):
        h=self.harness(512)
        for i in range(1,13):self.assertEqual(h.advance(h.view(),'p'+str(i),i)[0]['status'],'PARENT_ADVANCED')
        self.assertEqual(h.view()['generation'],12)
    def test_pre_token_stops_at_each_policy_limit_before_science_or_writes(self):
        for limit in (2,8):
            with self.subTest(limit=limit):
                f=receipts.ReceiptTests();f.setUp();self.addCleanup(f.doCleanups);f.orchestration()
                f.view['generation']=limit;f.policy['max_generations']=limit
                code,result=f.invoke();self.assertEqual((code,result['reason']),(1,'AUTOMATIC_GENERATION_LIMIT'));f.no_writes()
    def test_practical_policy_upper_bound_is_finite(self):
        raw={k:v for k,v in self.harness(2).policy.items() if k in policies.FIELDS}
        self.assertEqual(policies.validate({**raw,'max_generations':512},'e'*64)['max_generations'],512)
        with self.assertRaisesRegex(ValueError,'INVALID_AUTOMATIC_BOUNDS'):policies.validate({**raw,'max_generations':513},'e'*64)
        self.assertEqual(state.MAX_GENERATIONS,512)
    def test_unauthorized_two_to_eight_changes_scope_and_rejects_existing_genesis(self):
        h=self.harness(2);old=deepcopy(h.store.rows);raw={k:v for k,v in h.policy.items() if k in policies.FIELDS}
        changed=policies.validate({**raw,'max_generations':8},'e'*64)
        self.assertNotEqual(changed['scope_sha256'],h.policy['scope_sha256'])
        with self.assertRaisesRegex(ValueError,'DERIVED_GENESIS_MISMATCH'):state.consume(h.store,changed,h.registry,h.verify_entry)
        self.assertEqual(h.store.rows,old)
    def test_owner_raw_pin_alone_cannot_reauthorize_old_genesis(self):
        h=self.harness(2);h.advance(h.view(),'p1');before=deepcopy(h.store.rows)
        raw={k:v for k,v in h.policy.items() if k in policies.FIELDS};raw['max_generations']=8
        changed=policies.validate(raw,hashlib.sha256(canonical(raw)).hexdigest())
        with self.assertRaisesRegex(ValueError,'DERIVED_GENESIS_MISMATCH'):state.consume(h.store,changed,h.registry,h.verify_entry)
        self.assertEqual(h.store.rows,before)
    def test_forged_old_scope_is_not_an_accepted_policy_field(self):
        h=self.harness(2);raw={k:v for k,v in h.policy.items() if k in policies.FIELDS}
        with self.assertRaisesRegex(ValueError,'INVALID_AUTOMATIC_POLICY'):policies.validate({**raw,'max_generations':8,'scope_sha256':h.policy['scope_sha256']},'e'*64)
    def test_original_expiry_is_enforced_exactly_for_two_and_eight(self):
        raw=json.loads((cli.P/'configs/ci_v2_automatic_lifecycle_policy_v3.json').read_text())
        self.assertEqual(raw['expires_at'],'2026-12-09T00:00:00Z');self.assertEqual(raw['max_advance_commits'],256)
        for limit in (2,8):
            value={**raw,'max_generations':limit}
            policies.validate(value,'f'*64,now=datetime(2026,12,8,23,59,59,tzinfo=timezone.utc))
            with self.assertRaisesRegex(ValueError,'AUTOMATIC_POLICY_EXPIRED_OR_NOT_CURRENT'):
                policies.validate(value,'f'*64,now=datetime(2026,12,9,tzinfo=timezone.utc))
    def test_modified_policy_bytes_cannot_use_old_raw_digest(self):
        h=self.harness(2);raw={k:v for k,v in h.policy.items() if k in policies.FIELDS}
        with tempfile.TemporaryDirectory(prefix='step97-pin-') as tmp:
            p=Path(tmp)/'policy.json';original=canonical(raw);p.write_bytes(canonical({**raw,'max_generations':8}))
            with self.assertRaises(ValueError):scope._read_pinned(Path(tmp),'policy.json',hashlib.sha256(original).hexdigest())
    def test_existing_history_mutation_remains_rejected(self):
        h=self.harness(8);h.advance(h.view(),'p1');h.store.rows[h.store.head()]['lineage.json']['root_policy_sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'LINEAGE_REWRITE'):h.view()
    def test_repair_with_unrenewed_original_policy_is_fail_closed(self):
        raw=json.loads((cli.P/'configs/ci_v2_automatic_lifecycle_policy_v3.json').read_text());pin=hashlib.sha256((cli.P/'configs/ci_v2_automatic_lifecycle_policy_v3.json').read_bytes()).hexdigest()
        config={k:raw[k] for k in ('repository','repository_id','continuous_policy_sha256')}
        config.update(default_branch='ci-upstream-refresh',workflow_path='.github/workflows/upstream_refresh.yml',registry_sha256=raw['root_registry_sha256'])
        from scripts import runtime_ruleset_observation as observation
        with patch.dict(os.environ,{'AUTOMATIC_LIFECYCLE_POLICY_PATH':'configs/ci_v2_automatic_lifecycle_policy_v3.json','AUTOMATIC_LIFECYCLE_POLICY_SHA256':pin}),patch.object(observation,'load',return_value={}):
            with self.assertRaisesRegex(ValueError,'AUTOMATIC_POLICY_DEPLOYMENT_MISMATCH'):policies.load(cli.P,config)
    def test_no_change_at_each_limit_never_builds_publishes_or_advances(self):
        for limit in (2,8):
            with self.subTest(limit=limit),tempfile.TemporaryDirectory(prefix='step97-no-change-') as tmp:
                root=Path(tmp);detection=root/'detection.json';detection.write_text('{}')
                config={'repository':'FixtureOwner/Test','repository_id':10001,'schema_version':4}
                policy={'schema_version':3,'derived_ref':'refs/heads/ci-v2-authority-audit/derived-parent-state-v2','max_generations':limit}
                upstreams={'SPHinXsys':'a'*40,'SPHinXsim':'b'*40};store=Mock();before=deepcopy(store.mock_calls)
                with patch.object(lifecycle.genuine,'deployment',return_value=(config,None,'c'*64)),patch.object(policies,'load',return_value=policy),patch('src.native_runtime_contract.authority',return_value={'workflow_run':{'event':'schedule'},'upstreams':upstreams}),patch.object(lifecycle.genuine.scheduled,'load'),patch.object(lifecycle.genuine.scheduled,'mutex'),patch.object(lifecycle.completion,'Client',return_value=Mock(token='fixture-read-only')),patch.object(state,'GitState',return_value=store),patch.object(lifecycle,'select',return_value=({'generation':limit},{'upstreams':upstreams},None,None)),patch.object(lifecycle.native,'produce') as build,patch.object(lifecycle.genuine,'_clone_sources') as clone,patch.object(lifecycle.releases,'publish') as publish,patch.object(state,'advance') as advance,patch.dict(os.environ,{k:'true' for k in ('AUTOMATIC_LIFECYCLE_ENABLED','CONTINUOUS_CONSTRUCTION_ENABLED','CONTINUOUS_PUBLICATION_ENABLED')}):
                    result=lifecycle.build(cli.P,detection,root/'work',root/'output')
                    self.assertEqual(result,{'status':'NO_UPDATE'});build.assert_not_called();clone.assert_not_called();publish.assert_not_called();advance.assert_not_called()
                self.assertEqual(store.mock_calls,before)
    def test_daily_schedule_and_reader_mapping_are_the_only_reviewed_workflow_edits(self):
        import subprocess,yaml
        old=subprocess.check_output(['git','show','90600b5f0e9809397d3a6c0d98eff180c2d16cfd:.github/workflows/upstream_refresh.yml'],cwd=cli.P).decode()
        current=(cli.P/'.github/workflows/upstream_refresh.yml').read_text()
        expected=yaml.safe_load(old.replace('0 6 * * 1','17 6 * * *',1))
        for operation in ('pre-token','advance'):
            step=next(s for s in expected['jobs']['automatic-parent-writer']['steps']
                if 'scripts/automatic_lifecycle.py '+operation in s.get('run',''))
            self.assertEqual(step['env']['GH_TOKEN'],'${{ secrets.GITHUB_TOKEN }}')
            self.assertNotIn('TRUSTED_RELEASE_TOKEN',step['env'])
            step['env']['TRUSTED_RELEASE_TOKEN']='${{ secrets.GITHUB_TOKEN }}'
        receipt=next(s for s in expected['jobs']['automatic-parent-writer']['steps'] if s.get('uses','').startswith('actions/upload-artifact'))
        receipt['with']['path']=receipt['with']['path'].replace('${{ runner.temp }}/automatic-parent/publication/publication-state.json\n','${{ runner.temp }}/automatic-parent/publication/publication-state.json\n${{ runner.temp }}/automatic-parent/transaction-state.json\n')
        for step in expected['jobs']['candidate-refresh']['steps']:
            if 'if' in step and 'build_continuous_ci_v2' in step['if']:
                step['if']=step['if'].replace('${{ !(', "${{ !(github.event_name == 'schedule' && vars.AUTOMATIC_LIFECYCLE_ENABLED == 'true') && !(",1)
        steps=expected['jobs']['automatic-parent-writer']['steps']
        next(s for s in steps if 'automatic_lifecycle.py pre-token' in s.get('run',''))['id']='pre-token'
        next(s for s in steps if s.get('id')=='app-token')['if']="steps.pre-token.outputs.writer_ready == 'true'"
        next(s for s in steps if 'automatic_lifecycle.py advance' in s.get('run',''))['if']="steps.pre-token.outputs.writer_ready == 'true' && steps.app-token.outcome == 'success'"
        self.assertEqual(yaml.safe_load(current),expected)

if __name__=='__main__':unittest.main()
