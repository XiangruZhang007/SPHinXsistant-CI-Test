"""Offline CLI/pre-token orchestration. All Hosted/scientific boundaries modeled.

No fixture is an original Hosted result or a publishable scientific Candidate.
"""
from contextlib import ExitStack,redirect_stdout
from copy import deepcopy
import io,json,subprocess,tempfile,types,unittest
from pathlib import Path
from unittest.mock import Mock,patch
from scripts import automatic_lifecycle as cli
from src import candidate_promotion_policy as promotion

class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='step97-receipt-');self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.work=self.root/'automatic-pre-token'
        self.output=io.StringIO()
    def invoke(self,module=cli):
        with redirect_stdout(self.output):code=module.main(['pre-token','--work',str(self.work)])
        return code,json.loads(self.output.getvalue())
    def failure(self,error):
        with patch.object(cli.lifecycle,'pre_token',side_effect=error),patch.object(cli.lifecycle,'publish_and_advance') as publish:
            code,result=self.invoke();publish.assert_not_called()
        self.assertEqual(code,1);self.assertEqual(result['status'],'BLOCKED');self.assertIs(result['retry'],False)
        return result
    def orchestration(self,*,decision='APPROVED_RELEASE_ELIGIBLE',selection_change=None,observe_error=None,retrieve_error=None):
        stack=ExitStack();self.addCleanup(stack.close)
        self.view={'head':'a'*40,'generation':0};self.parent={'node_id':'sha256-'+'b'*64}
        self.actor={'run_id':1,'run_attempt':1};self.policy={'schema_version':3,'derived_ref':'refs/heads/ci-v2-authority-audit/derived-parent-state-v2','max_generations':2,'policy_sha256':'c'*64}
        selection={'view':self.view,'parent':self.parent,'producer':self.actor,'policy_sha256':'c'*64,'candidate_id':'sha256-'+'d'*64}
        selection.update(selection_change or {})
        if '_omit' in selection:selection.pop(selection.pop('_omit'))
        def retrieve(client,config,run,attempt,destination):
            if retrieve_error:raise retrieve_error
            destination.mkdir();(destination/'run').mkdir()
            (destination/'selection.json').write_text(json.dumps(selection))
            return {'run_id':1},{'id':1,'digest':'sha256:'+'e'*64}
        self.client=Mock(token='fixture-inspection-only')
        def read_only(method,*args,**kwargs):
            if method!='GET':raise AssertionError('REMOTE_WRITE_NOT_ALLOWED')
            return {}
        self.client._api.side_effect=read_only
        stack.enter_context(patch.object(cli.genuine,'deployment',return_value=({'repository':'FixtureOwner/Test','repository_id':10001},None,None)))
        stack.enter_context(patch.object(cli.policy_api,'load',return_value=self.policy))
        stack.enter_context(patch.object(cli.completion,'Client',return_value=self.client))
        stack.enter_context(patch.object(cli.writer,'observe',side_effect=observe_error,return_value={'actor':self.actor,'ruleset_observation':{}}))
        stack.enter_context(patch.object(cli.completion,'retrieve_build',side_effect=retrieve))
        stack.enter_context(patch.object(cli.lifecycle.derived,'GitState',return_value=Mock(head=lambda:'a'*40)))
        stack.enter_context(patch.object(cli.lifecycle,'select',return_value=(self.view,self.parent,None,None)))
        stack.enter_context(patch.object(promotion,'assess_automatic',return_value={'decision':decision}))
        self.publish=stack.enter_context(patch.object(cli.lifecycle.releases,'publish'))
        self.advance=stack.enter_context(patch.object(cli.lifecycle.derived,'advance'))
        self.protocol=stack.enter_context(patch.object(cli.writer,'protocol'))
    def no_writes(self):
        self.publish.assert_not_called();self.advance.assert_not_called();self.protocol.assert_not_called()
        self.assertTrue(all(call.args[0]=='GET' for call in self.client._api.call_args_list))
    def test_baseline_reproduces_generic_stdout_and_missing_receipt(self):
        module=types.ModuleType('baseline_entry');module.__file__=str(cli.P/'scripts/automatic_lifecycle.py')
        raw=subprocess.check_output(['git','show','90600b5f0e9809397d3a6c0d98eff180c2d16cfd:scripts/automatic_lifecycle.py'],cwd=cli.P)
        exec(compile(raw,module.__file__,'exec'),module.__dict__)
        with patch.object(module.lifecycle,'pre_token',side_effect=RuntimeError('fixture exception')):code,result=self.invoke(module)
        self.assertEqual((code,result),(1,{'status':'BLOCKED','reason':'AUTOMATIC_LIFECYCLE_FAILED','retry':False}))
        self.assertFalse((self.work/'result.json').exists())
    def test_valid_pre_token_real_coordinator_writes_verified_receipt_without_writes(self):
        self.orchestration();code,result=self.invoke()
        self.assertEqual(code,0);self.assertEqual(result['status'],'AUTOMATIC_PRETOKEN_VERIFIED')
        self.assertEqual(json.loads((self.work/'result.json').read_text()),result);self.no_writes()
    def test_quality_rejection_is_successful_safe_no_publication(self):
        self.orchestration(decision='QUALITY_REJECTED');code,result=self.invoke()
        self.assertEqual((code,result['status']),(0,'QUALITY_REJECTED'));self.no_writes()
        self.assertEqual(json.loads((self.work/'result.json').read_text()),result)
    def test_unexpected_error_is_sanitized_and_archived(self):
        result=self.failure(RuntimeError('Bearer PRIVATE_SECRET_VALUE https://secret.invalid/?token=hidden'))
        self.assertEqual(result['reason'],'AUTOMATIC_LIFECYCLE_FAILED')
        self.assertEqual(result['diagnostics']['exception_type'],'RuntimeError')
        self.assertEqual(result['diagnostics']['operation'],'pre-token')
        self.assertEqual(json.loads((self.work/'result.json').read_text()),result)
        self.assertNotIn('PRIVATE_SECRET',self.output.getvalue());self.assertNotIn(str(cli.P),self.output.getvalue())
        self.assertNotIn('token=hidden',self.output.getvalue());self.assertTrue(result['receipt_written'])
    def test_unexpected_uppercase_exception_message_is_not_a_reason(self):
        result=self.failure(RuntimeError('PRIVATE_SECRET_VALUE'))
        self.assertNotIn('PRIVATE_SECRET_VALUE',json.dumps(result))
    def test_expected_policy_failure_keeps_closed_reason(self):
        result=self.failure(ValueError('AUTOMATIC_POLICY_DEPLOYMENT_MISMATCH'))
        self.assertEqual(result['reason'],'AUTOMATIC_POLICY_DEPLOYMENT_MISMATCH')
        self.assertTrue(result['receipt_written'])
    def test_protection_failure_stops_real_coordinator_before_artifact_and_writes(self):
        self.orchestration(observe_error=ValueError('RUNTIME_PUBLIC_RULESET_DRIFT'))
        code,result=self.invoke();self.assertEqual((code,result['reason']),(1,'RUNTIME_PUBLIC_RULESET_DRIFT'));self.no_writes()
        self.assertIn('pre_token',[r['function'] for r in result['diagnostics']['frames']])
    def test_invalid_context_denied_without_publication(self):
        self.orchestration(observe_error=ValueError('AUTOMATIC_WRITER_RUNTIME_MISMATCH'))
        code,result=self.invoke();self.assertEqual((code,result['reason']),(1,'AUTOMATIC_WRITER_RUNTIME_MISMATCH'));self.no_writes()
    def test_missing_producer_artifact_denied_with_uploadable_receipt(self):
        self.orchestration(retrieve_error=ValueError('BUILD_ARTIFACT_MISSING'))
        code,result=self.invoke();self.assertEqual((code,result['reason']),(1,'BUILD_ARTIFACT_MISSING'));self.no_writes()
        self.assertTrue((self.work/'result.json').is_file())
    def test_mismatched_producer_selection_is_blocked(self):
        self.orchestration(selection_change={'producer':None})
        code,result=self.invoke();self.assertEqual((code,result['reason']),(1,'STALE_OR_UNBOUND_BUILD_DELIVERY'));self.no_writes()
    def test_unbound_policy_selection_denied_before_approval(self):
        self.orchestration(selection_change={'policy_sha256':'0'*64})
        code,result=self.invoke();self.assertEqual((code,result['reason']),(1,'STALE_OR_UNBOUND_BUILD_DELIVERY'));self.no_writes()
    def test_missing_selection_field_has_safe_key_error_location(self):
        self.orchestration(selection_change={'_omit':'parent'})
        code,result=self.invoke();self.assertEqual((code,result['reason']),(1,'AUTOMATIC_LIFECYCLE_FAILED'))
        self.assertEqual(result['diagnostics']['exception_type'],'KeyError');self.no_writes()
        self.assertIn('pre_token',[r['function'] for r in result['diagnostics']['frames']])
    def test_http_status_is_retained_without_url_headers_or_remote_body(self):
        from urllib.error import HTTPError
        error=HTTPError('https://secret.invalid/?token=PRIVATE_SECRET',403,'sensitive reason',{},None)
        result=self.failure(error);self.assertEqual(result['diagnostics']['http_status'],403)
        self.assertNotIn('secret.invalid',self.output.getvalue());self.assertNotIn('sensitive reason',self.output.getvalue())
    def test_existing_receipt_is_preserved(self):
        self.work.mkdir();p=self.work/'result.json';p.write_text('existing evidence\n')
        result=self.failure(RuntimeError('fixture'));self.assertFalse(result['receipt_written']);self.assertEqual(p.read_text(),'existing evidence\n')
    def test_symlink_output_does_not_redirect_diagnostics(self):
        target=self.root/'target';target.mkdir();self.work.symlink_to(target,target_is_directory=True)
        result=self.failure(RuntimeError('fixture'));self.assertFalse(result['receipt_written']);self.assertFalse((target/'result.json').exists())
    def test_symlink_receipt_does_not_overwrite_target(self):
        self.work.mkdir();target=self.root/'target';target.write_text('preserved');(self.work/'result.json').symlink_to(target)
        result=self.failure(RuntimeError('fixture'));self.assertFalse(result['receipt_written']);self.assertEqual(target.read_text(),'preserved')
    def test_receipt_io_failure_does_not_change_blocked_exit(self):
        with patch.object(cli,'write_json',side_effect=OSError('secret path')):result=self.failure(RuntimeError('fixture'))
        self.assertFalse(result['receipt_written']);self.assertNotIn('secret path',self.output.getvalue())
    def test_source_overlap_is_not_written(self):
        self.assertFalse(cli._failure_receipt(cli.P,{'status':'BLOCKED'}))
    def test_audit_error_keeps_previously_sanitized_http_classification(self):
        error=cli.lifecycle.audit.AuditError('AUDIT_API_OUTCOME_UNCERTAIN')
        error.api_diagnostics=[{'method':'GET','operation':'GIT_REF','http_status':403,'outcome':'HTTP_ERROR','request_index':1,'scope':'READ_OR_DERIVED','api_error_code':'INTEGRATION_ACCESS_DENIED'}]
        result=self.failure(error);self.assertEqual(result['api_diagnostics'],error.api_diagnostics)
    def test_workflow_mint_and_advance_remain_after_failing_gate_with_matching_upload(self):
        import yaml
        steps=yaml.safe_load((cli.P/'.github/workflows/upstream_refresh.yml').read_text())['jobs']['automatic-parent-writer']['steps']
        gate=next(i for i,s in enumerate(steps) if 'automatic_lifecycle.py pre-token' in s.get('run',''))
        mint=next(i for i,s in enumerate(steps) if s.get('id')=='app-token')
        advance=next(i for i,s in enumerate(steps) if 'automatic_lifecycle.py advance' in s.get('run',''))
        self.assertLess(gate,mint);self.assertLess(mint,advance)
        self.assertNotIn('continue-on-error',steps[gate]);self.assertIn("writer_ready == 'true'",steps[mint]['if']);self.assertIn("writer_ready == 'true'",steps[advance]['if'])
        upload=next(s for s in steps if s.get('uses','').startswith('actions/upload-artifact@'))
        self.assertEqual(upload['if'],'always()');self.assertIn('${{ runner.temp }}/automatic-pre-token/result.json',upload['with']['path'])

if __name__=='__main__':unittest.main()
