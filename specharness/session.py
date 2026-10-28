"""Conversation context delivery and resumable work records."""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .context_engine import assemble
from .state import ContractError, digest, load, locked, save, within


def conversation_key(conversation, target):
    if not isinstance(conversation, str) or not conversation or len(conversation)>128 or any(c in conversation for c in '/\\:'):
        raise ContractError('Invalid conversation ID')
    return conversation + '::' + target


def prepare(context, db, conversation=None, reset=False):
    if not conversation or context['status']!='READY':
        return {**context,'delta_status':'FULL' if context['status']=='READY' else 'BLOCKED',
                'changed':context['sources'],'removed':[],'conversation':conversation,'acknowledged':False,'persisted':False}
    key=conversation_key(conversation,context['task'])
    sessions=db.setdefault('conversation_sessions',{})
    session=sessions.setdefault(key,{'baseline':{},'generation':0,'checkpoints':[]})
    if reset:
        session['baseline']={}
        session['generation']+=1
    previous=session['baseline'];manifest={};sources=[]
    for source in context['sources']:
        parts=[]
        for part in source['slices']:
            identifier=('knowledge:' if source.get('knowledge_key') else 'document:')+json.dumps(
                [source['path'],source.get('knowledge_key') or part['section']],ensure_ascii=False)
            fingerprint=digest(part['text'].encode())
            manifest[identifier]={'sha256':fingerprint,'source_sha256':source['sha256'],'path':source['path'],
                                  'knowledge_key':source.get('knowledge_key')}
            if previous.get(identifier,{}).get('sha256')!=fingerprint:parts.append(part)
        if parts:
            text=''.join(part['text'] for part in parts)
            sources.append({**source,'slices':parts,'text':text,'size_bytes':len(text.encode()),'size_chars':len(text.encode()),'size_characters':len(text)})
    removed=sorted(set(previous)-set(manifest))
    pack_id='PACK-'+uuid.uuid4().hex
    session.setdefault('pending',{})[pack_id]={'manifest':manifest,'baseline':previous,'generation':session['generation']}
    # Keep a bounded delivery queue. Compile again after an old pack expires.
    while len(session['pending'])>20:session['pending'].pop(next(iter(session['pending'])))
    return {**context,'sources':sources,'changed':sources,'source_manifest':[
                {k:v for k,v in source.items() if k not in {'text','slices'}} for source in context['sources']],
            'removed':removed,'delta_status':'CHANGED' if sources or removed else 'UNCHANGED',
            'previous_source_count':len(previous),'conversation':conversation,'pack_id':pack_id,
            'delivery_bytes':sum(s['size_bytes'] for s in sources),'acknowledged':False,'persisted':False}


def compile_delta(root:Path,task:str,skill:str,budget_chars:int=20000,persist:bool=True,
                  session_id:str='default',acknowledged:bool=True,*,conversation=None,reset=False,
                  budget_unit='bytes',intent='')->dict:
    if not isinstance(session_id,str) or not session_id or len(session_id)>128 or '/' in session_id:
        raise ContractError('Invalid session ID')
    context=assemble(root,task,skill,budget_chars,budget_unit=budget_unit,intent=intent)
    # Old fingerprints remain readable. Only an explicit conversation permits reuse.
    if not conversation or not persist:return prepare(context,{},None,False)
    with locked(root):
        db=load(root)
        result=prepare(context,db,conversation,reset)
        save(root,db)
    return result


def acknowledge(root,task,conversation,pack_id):
    key=conversation_key(conversation,task)
    with locked(root):
        db=load(root)
        session=db.get('conversation_sessions',{}).get(key,{})
        pending=session.get('pending',{}).get(pack_id)
        if not pending:raise ContractError('Unknown or expired context pack')
        if pending['generation']!=session['generation'] or pending['baseline']!=session['baseline']:
            raise ContractError('Context baseline changed; compile again')
        for record in pending['manifest'].values():
            file=within(root,record['path'])
            if not file.is_file() or digest(file.read_bytes())!=record['source_sha256']:
                raise ContractError('Context source changed before acknowledgment')
            if record.get('knowledge_key'):
                finding=db.get('knowledge',{}).get(record['knowledge_key'],{}).get('finding','')
                if digest(finding.encode())!=record['sha256']:raise ContractError('Knowledge changed before acknowledgment')
        session['baseline']=pending['manifest']
        session['pending']={}
        save(root,db)
    return {'status':'ACKNOWLEDGED','task':task,'conversation':conversation,'pack_id':pack_id}


def status(root,task,conversation):
    db=load(root)
    if task not in db['tasks'] and task not in db.get('artifacts',{}):raise ContractError('Unknown work item')
    session=db.get('conversation_sessions',{}).get(conversation_key(conversation,task),{})
    return {'status':'OK','task':task,'conversation':conversation,'session':session}


def checkpoint(root,task,conversation,objective='',progress='',blockers=None,decisions=None,next_action=''):
    with locked(root):
        db=load(root)
        if task not in db['tasks'] and task not in db.get('artifacts',{}):raise ContractError('Unknown work item')
        key=conversation_key(conversation,task)
        session=db.setdefault('conversation_sessions',{}).setdefault(key,{'baseline':{},'generation':0,'checkpoints':[]})
        if objective:session['objective']=objective
        entry={'progress':progress,'blockers':list(blockers or []),'decisions':list(decisions or []),
               'next_action':next_action,'recorded_at':datetime.now(timezone.utc).isoformat()}
        session['checkpoints'].append(entry)
        save(root,db)
    return {'status':'RECORDED','task':task,'conversation':conversation,'checkpoint':entry}
