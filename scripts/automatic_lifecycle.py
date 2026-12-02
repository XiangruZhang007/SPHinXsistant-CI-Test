#!/usr/bin/env python3
"""Existing scheduled pipeline's closed build/pre-token/writer entry points."""
from pathlib import Path
import argparse,json,os,sys
from urllib.error import HTTPError
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P))
from src import automatic_lifecycle as lifecycle,automatic_lifecycle_policy as policy_api
from src import automatic_writer as writer,genuine_continuous_execution as genuine
from src import continuous_completion as completion
from src.corpus_snapshot import write_json


# Public classifications only. Exception messages/status attributes are not a
# logging interface, even when they happen to look like uppercase identifiers.
FAILURE_CODES=frozenset('''
AUTHENTICATION_FAILED RELEASE_DOWNLOAD_FAILED CORRUPT_DOWNLOAD NOTICES_REQUIRED NOTICES_INVALID
INVALID_REFERENCE INVALID_OUTPUT UNSAFE_INPUT AUTHORIZATION_FAILED RUNNER_INCOMPATIBLE
IMPLEMENTATION_INCOMPATIBLE UNREVIEWED_EXECUTION_CHECKOUT EXECUTION_CONTRACT_MISMATCH
NATIVE_RUNTIME_CONTRACT_MISMATCH NATIVE_V3_SCHEDULE_REQUIRED DETECTION_REQUIRED
CONTINUOUS_DEPLOYMENT_NOT_CONFIGURED CONTINUOUS_DEPLOYMENT_PIN_MISMATCH
AUTOMATIC_POLICY_NOT_CONFIGURED AUTOMATIC_POLICY_DEPLOYMENT_MISMATCH
AUTOMATIC_POLICY_EXPIRED_OR_NOT_CURRENT AUTOMATIC_GENERATION_LIMIT AUTOMATIC_LIFECYCLE_DISABLED
AUTOMATIC_WRITER_RUNTIME_MISMATCH AUTOMATIC_WRITER_SCOPE_MISMATCH
AUTOMATIC_ENVIRONMENT_CONFIGURATION_REQUIRED AUTOMATIC_ENVIRONMENT_BRANCH_MISMATCH
AUTOMATIC_WRITER_CONTEXT_CHANGED AUTOMATIC_OWNER_MISMATCH RUNTIME_PUBLIC_RULESET_DRIFT
WRITER_INSTALLATION_MISMATCH WRITER_INSTALLATION_TOKEN_REQUIRED
WRITER_INSTALLATION_REPOSITORY_SCOPE_MISMATCH PUBLICATION_AUTHORIZATION_UNAVAILABLE
BUILD_ARTIFACT_MISSING BUILD_ARTIFACT_BINDING_MISMATCH ORIGINAL_BUILD_ZIP_HASH_MISMATCH
STALE_OR_UNBOUND_BUILD_DELIVERY STALE_PRETOKEN_PARENT STALE_AUTOMATIC_PARENT
STALE_CONSUMER_IMPLEMENTATION DERIVED_GENESIS_MISMATCH INCOMPLETE_DERIVED_TRANSACTION
DERIVED_STATE_CHANGED_DURING_READ DERIVED_GENERATION_LIMIT
DERIVED_HISTORY_BOUND_EXCEEDED AUDIT_REQUEST_BUDGET_EXCEEDED
IMMUTABLE_RELEASES_DISABLED EXISTING_RELEASE_REQUIRES_VERIFIED_RECOVERY
AUTOMATIC_PUBLICATION_STOPPED_NO_RETRY P8_OR_PROMOTION_BLOCKED CANDIDATE_NOT_ADMITTED
APPROVED_ASSET_IDENTITY_MISMATCH APPROVED_RELEASE_NOT_IMMUTABLE
PUBLICATION_REPOSITORY_MISMATCH PUBLISHED_RELEASE_IDENTITY_CHANGED APPROVED_RELEASE_INVENTORY_MISMATCH
PUBLICATION_TAG_MISMATCH AUDIT_API_OUTCOME_UNCERTAIN AUDIT_ENDPOINT_DENIED
AUDIT_REF_CREATION_UNCERTAIN AUDIT_API_REJECTED
'''.split())


def _failure_code(error):
    if isinstance(error,genuine.c.GateError):
        value=error.status
    elif isinstance(error,ValueError):
        value=str(error)
    else:return 'AUTOMATIC_LIFECYCLE_FAILED'
    return value if isinstance(value,str) and value in FAILURE_CODES else 'AUTOMATIC_LIFECYCLE_FAILED'


def _safe_api_diagnostics(error):
    rows=getattr(error,'api_diagnostics',None)
    if not isinstance(rows,list):return []
    enums={'method':{'GET','POST','PATCH'},
        'operation':{'REPOSITORY_OR_RULE_READ','GIT_TREES','GIT_BLOBS','GIT_COMMITS','GIT_REFS','GIT_REF','GIT_MATCHING_REFS'},
        'outcome':{'HTTP_RESPONSE','HTTP_ERROR','TRANSPORT_OR_RESPONSE_UNCERTAIN'},
        'scope':{'INITIALIZE','APPEND','READ_OR_DERIVED'},
        'api_error_code':{'ERROR_BODY_TOO_LARGE','NOT_FOUND','BAD_CREDENTIALS','INTEGRATION_ACCESS_DENIED',
            'VALIDATION_FAILED','TREE_HAS_NO_FILES','TREE_NOT_FOUND','UNCLASSIFIED_API_ERROR','INVALID_ERROR_BODY'}}
    safe=[]
    for row in rows[-8:]:
        if not isinstance(row,dict):continue
        item={k:v for k,v in row.items() if k in enums and isinstance(v,str) and v in enums[k]}
        if row.get('http_status') is None or type(row.get('http_status')) is int and 100<=row['http_status']<=599:
            item['http_status']=row.get('http_status')
        if type(row.get('request_index')) is int and 0<=row['request_index']<=128:
            item['request_index']=row['request_index']
        if item:safe.append(item)
    return safe


def _failure_details(error,operation):
    # Record code locations, never exception contents, source lines or locals.
    frames=[];cursor=error.__traceback__
    while cursor is not None:
        code=cursor.tb_frame.f_code
        try:relative=Path(code.co_filename).resolve().relative_to(P).as_posix()
        except ValueError:relative=''
        if relative.startswith(('src/','scripts/')) and relative.endswith('.py'):
            frames.append({'file':relative,'function':code.co_name,'line':cursor.tb_lineno})
        cursor=cursor.tb_next
    reason=_failure_code(error)
    if reason in {'AUTHENTICATION_FAILED','PUBLICATION_AUTHORIZATION_UNAVAILABLE'}:
        component,classification,recovery='RELEASE_TRANSPORT','CREDENTIAL_OR_ACCESS','FIX_READ_CREDENTIAL_OR_ACCESS'
    elif reason.startswith('NOTICES_'):
        component,classification,recovery='NOTICES','COMPLIANCE','RESTORE_VERIFIED_NOTICES'
    elif reason in {'EXISTING_RELEASE_REQUIRES_VERIFIED_RECOVERY','AUTOMATIC_PUBLICATION_STOPPED_NO_RETRY'}:
        component,classification,recovery='PUBLICATION','PUBLICATION_STOPPED','RECONCILE_RELEASE_AND_PARENT_READ_ONLY'
    elif 'CONTRACT' in reason or 'POLICY' in reason or reason=='UNREVIEWED_EXECUTION_CHECKOUT':
        component,classification,recovery='DEPLOYMENT_BINDING','AUTHORIZATION_OR_COMPATIBILITY','REVIEW_APPROVED_BINDINGS'
    else:component,classification,recovery='AUTOMATIC_LIFECYCLE','VALIDATION_OR_INFRASTRUCTURE','INSPECT_SANITIZED_EVIDENCE'
    # Advance may have crossed a mutation boundary before raising. Without a
    # verified journal/state readback, never infer a safe replay from the error.
    mutation='UNKNOWN_REQUIRES_RECONCILIATION' if operation=='advance' else 'NOT_ATTEMPTED'
    details={'operation':operation,'component':component,'error_code':reason,
        'error_classification':classification,'exception_type':type(error).__name__,'frames':frames[-8:],
        'retry_eligible':False,'remote_mutation_state':mutation,
        'recovery_recommendation':'RECONCILE_RELEASE_AND_PARENT_READ_ONLY' if operation=='advance' else recovery}
    if error.__cause__ is not None:
        cause=_failure_code(error.__cause__)
        if cause!='AUTOMATIC_LIFECYCLE_FAILED':details['cause_code']=cause
    if isinstance(error,HTTPError) and type(error.code) is int and 100<=error.code<=599:
        details['http_status']=error.code
    return details


def _failure_receipt(work,result):
    # Do not overwrite an existing receipt or follow a redirected output path.
    try:
        work=work.absolute()
        if any(p.is_symlink() for p in (work,*work.parents)):return False
        work=work.resolve()
        if work.is_relative_to(P) or P.is_relative_to(work):return False
        work.mkdir(parents=True,exist_ok=True)
        write_json(work/'result.json',result)
        return True
    except (OSError,ValueError,RuntimeError):return False


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation',choices=('context','build','pre-token','advance'))
    parser.add_argument('--detection',type=Path)
    parser.add_argument('--work',type=Path,required=True)
    args=parser.parse_args(argv)
    try:
        if args.operation=='context':
            if args.detection is None:raise ValueError('DETECTION_REQUIRED')
            config,_,pin=genuine.deployment();policy=policy_api.load(P,config)
            if policy['schema_version']==3:
                from src.native_runtime_contract import authority
                observed=authority(P,args.detection,config,pin)
                result={'status':'BUILD_CONTEXT_VERIFIED','execute_candidate':False,
                    'authority_observation':observed,'construction':'NOT_PERFORMED'}
            else:
                result=genuine.preflight(P,args.detection)
            args.work.mkdir(parents=True,exist_ok=False)
            write_json(args.work/'result.json',result)
        elif args.operation=='build':
            if args.detection is None:raise ValueError('DETECTION_REQUIRED')
            result=lifecycle.build(P,args.detection,args.work,args.work.parent/'continuous-result')
            if os.environ.get('GITHUB_OUTPUT'):
                with open(os.environ['GITHUB_OUTPUT'],'a') as stream:
                    stream.write('candidate_built='+('true' if result['status']=='NATIVE_CANDIDATE_BUILT' else 'false')+'\n')
        elif args.operation=='pre-token':
            result=lifecycle.pre_token(P,args.work)
            if os.environ.get('GITHUB_OUTPUT'):
                with open(os.environ['GITHUB_OUTPUT'],'a') as stream:
                    stream.write('writer_ready='+('true' if result['status']=='AUTOMATIC_PRETOKEN_VERIFIED' else 'false')+'\n')
        else:
            result=lifecycle.publish_and_advance(P,args.work)
            if result.get('status')=='STATE_UNCERTAIN':
                result={**result,'diagnostics':{'operation':'advance','component':'PARENT_STATE',
                    'error_code':'STATE_UNCERTAIN','error_classification':'REMOTE_OUTCOME_UNCERTAIN',
                    'retry_eligible':False,'remote_mutation_state':'UNKNOWN_REQUIRES_RECONCILIATION',
                    'recovery_recommendation':'RECONCILE_RELEASE_AND_PARENT_READ_ONLY'}}
            try:write_json(args.work/'result.json',result)
            except OSError:
                if result.get('status')!='PARENT_ADVANCED':raise
                result={**result,'receipt_written':False}
        print(json.dumps(result,sort_keys=True))
        return 0 if result['status'] in ('BUILD_CONTEXT_VERIFIED','NATIVE_CANDIDATE_BUILT','NO_UPDATE','AUTOMATIC_PRETOKEN_VERIFIED','PARENT_ADVANCED','QUALITY_REJECTED') else 1
    except Exception as error:
        reason=_failure_code(error)
        result={'status':'BLOCKED','reason':reason,'retry':False,
            'diagnostics':_failure_details(error,args.operation),'receipt_written':True}
        if isinstance(error,lifecycle.audit.AuditError):
            safe=_safe_api_diagnostics(error)
            if safe:result['api_diagnostics']=safe
        result['receipt_written']=_failure_receipt(args.work,result)
        print(json.dumps(result))
        return 1

if __name__=='__main__':raise SystemExit(main())
