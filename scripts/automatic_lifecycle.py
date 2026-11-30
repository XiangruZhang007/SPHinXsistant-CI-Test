#!/usr/bin/env python3
"""Existing scheduled pipeline's closed build/pre-token/writer entry points."""
from pathlib import Path
import argparse,json,os,re,sys
from urllib.error import HTTPError
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P))
from src import automatic_lifecycle as lifecycle,automatic_lifecycle_policy as policy_api
from src import automatic_writer as writer,genuine_continuous_execution as genuine
from src import continuous_completion as completion
from src.corpus_snapshot import write_json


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
    details={'operation':operation,'exception_type':type(error).__name__,'frames':frames[-8:]}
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
        else:
            result=lifecycle.publish_and_advance(P,args.work)
            write_json(args.work/'result.json',result)
        print(json.dumps(result,sort_keys=True))
        if args.operation=='pre-token' and result['status']=='QUALITY_REJECTED':return 1
        return 0 if result['status'] in ('BUILD_CONTEXT_VERIFIED','NATIVE_CANDIDATE_BUILT','NO_UPDATE','AUTOMATIC_PRETOKEN_VERIFIED','PARENT_ADVANCED','QUALITY_REJECTED') else 1
    except Exception as error:
        reason=str(error)
        if not isinstance(error,ValueError) or not re.fullmatch('[A-Z][A-Z0-9_]{0,99}',reason):
            reason='AUTOMATIC_LIFECYCLE_FAILED'
        result={'status':'BLOCKED','reason':reason,'retry':False,
            'diagnostics':_failure_details(error,args.operation),'receipt_written':True}
        if isinstance(error,lifecycle.audit.AuditError) and getattr(error,'api_diagnostics',None):
            result['api_diagnostics']=error.api_diagnostics
        result['receipt_written']=_failure_receipt(args.work,result)
        print(json.dumps(result))
        return 1

if __name__=='__main__':raise SystemExit(main())
