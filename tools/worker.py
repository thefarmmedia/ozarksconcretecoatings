"""Read-only Google Drive scanner and private review queue. No public publishing."""
from intake import *
from collections import defaultdict

def drive(route,**params):
    r=requests.get('https://www.googleapis.com/drive/v3/'+route,params=params,
        headers={'Authorization':'Bearer '+os.environ['OCC_DRIVE_TOKEN']},timeout=45)
    r.raise_for_status()
    return r.content if params.get('alt')=='media' else r.json()

def children(parent):
    token=None
    while True:
        page=drive('files',q=f"'{parent}' in parents and trashed = false",pageSize=500,pageToken=token,
                   fields='nextPageToken,incompleteSearch,files(id,name,mimeType,version,size,md5Checksum)')
        require(not page.get('incompleteSearch'),'Incomplete Drive listing')
        yield from page['files']
        token=page.get('nextPageToken')
        if not token:break

def groups():
    require(all(C.get(k) for k in ['drive','root','inbox']),'Missing Drive settings')
    require(drive('about',fields='user(emailAddress)')['user']['emailAddress']==C['drive'],'Wrong account')
    folder=drive('files/'+C['inbox'],fields='name,parents,trashed')
    require(folder['name']=='01 - New Projects' and folder['parents']==[C['root']] and not folder['trashed'],'Wrong inbox')
    loose=defaultdict(list)
    for item in children(C['inbox']):
        if item['mimeType']=='application/vnd.google-apps.folder':
            if item['name'].upper().startswith('OCC-TEST-'):continue
            yield item['id'],list(children(item['id'])),item['name']
        else:
            try:tag=parse(item['name'])[0][-1]
            except ValueError:tag=''
            loose[tag].append(item)
    for tag,items in loose.items():yield ('job-'+tag if tag else ''),items,''

def scan(home,now):
    home=home.resolve()
    require(not home.is_relative_to(Path.cwd()),'Private state must be outside the website')
    home.mkdir(exist_ok=True,parents=True)
    db=tracker(home/'ledger.sqlite')
    db.execute('CREATE TABLE IF NOT EXISTS observed (folder TEXT PRIMARY KEY, fingerprint TEXT, since INTEGER, status TEXT)')
    for folder,items,label in groups():
        if not items:continue
        fingerprint=hashlib.sha256(json.dumps([label,sorted(items,key=lambda x:x['id'])],sort_keys=True).encode()).hexdigest()
        old=db.execute('SELECT fingerprint,since,status FROM observed WHERE folder=?',(folder,)).fetchone()
        if not old or old[0]!=fingerprint:
            with db:db.execute('INSERT OR REPLACE INTO observed VALUES(?,?,?,?)',(folder,fingerprint,now,'waiting'))
            continue
        if old[2]!='waiting' or now-old[1]<600:continue
        try:
            require(folder,'Use one folder per installation or include [job-id]')
            require(all(re.fullmatch(r"[A-Za-z0-9 ._',|()\[\]–—-]{1,180}",x['name']) and x['mimeType'] in ('image/jpeg','image/png','image/webp') and 0<int(x['size'])<=40000000 for x in items),'Check filenames and image types')
            uid,meta,files=batch([Path(x['name']) for x in items],folder,now-old[1])
            require(not db.execute('SELECT 1 FROM jobs WHERE id=?',(uid,)).fetchone(),'Changed job needs review')
            target=home/uid/fingerprint
            target.mkdir(exist_ok=True,parents=True)
            byname={x['name']:x for x in items}
            originals=[]
            for i,path in enumerate(files,1):
                item=byname[path.name]
                raw=drive('files/'+item['id'],alt='media')
                require(hashlib.md5(raw,usedforsecurity=False).hexdigest()==item['md5Checksum'],'File changed while reading')
                dest=target/(str(i)+path.suffix)
                if dest.exists():require(dest.read_bytes()==raw,'Existing original differs')
                else:dest.write_bytes(raw)
                originals.append(dest)
            kind,color,city,state,_=meta
            # Unknown watermark provenance always stays private for inspection.
            status='review branding'
            if re.match(r'^\s*watermarked\b',label,re.I):
                # Retain the branded Facebook originals and isolate any cropped derivatives.
                for i,source in enumerate(originals,1):
                    with Image.open(source) as image:
                        require(image.format in ('JPEG','PNG','WEBP') and not getattr(image,'is_animated',False),'Review image')
                        image.verify()
                    dest=target/f'facebook-{i:02}{source.suffix}'
                    if not dest.exists():dest.write_bytes(source.read_bytes())
                    require(dest.read_bytes()==source.read_bytes(),'Check staged Facebook copy')
                status='facebook preview only - clean originals required'
                from occ_crop import stage_crops
                base=slug(f'{color} flake {kind} {city} {state}')
                if stage_crops(originals,target/'crop-review',base):
                    status='cropped copies ready for review'
            elif os.getenv('OCC_CLEAN_INPUT')=='confirmed':
                render(originals,target,slug(f'{uid} {color} {kind} {city} {state}'))
                status='prepared'
            with db:
                db.execute('INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?,NULL)',(uid,C['client'],kind,city+' '+state,color,len(files),folder,status))
            if status!='prepared':print('Review original photos for existing branding',uid)
        except (ValueError,OSError,KeyError) as err:
            status='needs review'
            print('Needs review',folder,str(err) if isinstance(err,ValueError) else type(err).__name__)
        with db:db.execute('UPDATE observed SET status=? WHERE folder=?',(status,folder))
    db.close()

def facebook_payload(caption,ids,place=None):
    require(ids and len(ids)==len(set(ids)) and all(str(i).isdigit() for i in ids),'Missing or duplicate staged photos')
    payload=dict(message=caption,attached_media=[dict(media_fbid=str(i)) for i in ids])
    if place:payload['place']=place
    return payload

def google_payload(summary,photo):
    require(isinstance(summary,str) and 1 <= len(summary.strip()) <= 1500
            and re.search('[a-zA-Z]',summary) and 'NEEDS_REVIEW' not in summary.upper(),'Missing or invalid Google caption')
    summary=summary.strip()
    require(photo.startswith(C['website']+'/project-images/occ-') and photo.endswith('.jpg') and '..' not in photo,'Use a clean OCC hosted JPEG')
    require(not re.search(r'#|\d{3}',summary),'Check GBP text')
    return dict(languageCode='en-US',topicType='STANDARD',summary=summary,
        callToAction=dict(actionType='CALL'),media=[dict(sourceUrl=photo)])

def verified_google_post(db,uid,summary,photo,request):
    """Called through deliver. Persist the receipt before any read or correction."""
    payload=google_payload(summary,photo)
    profile=C.get('profile')
    require(profile and re.fullmatch(r'accounts/\d+/locations/\d+',profile),'Verify the Google location first')
    collection=profile+'/localPosts'
    def create():
        result=request('POST',collection,payload)
        return dict(name=result['name'],payload=payload)
    receipt=once(db,uid,'google-create',create)
    name=receipt['name']
    require(receipt['payload']==payload and re.fullmatch(collection+r'/[A-Za-z0-9_-]+',name),
            'Google receipt belongs to another location or different content')
    def read_back():
        try:
            post=request('GET',name,None)
        except (requests.Timeout,requests.ConnectionError) as exc:
            raise SafeRetry('Retry read only') from exc
        require(post.get('name')==name and post.get('state') in ('PROCESSING','LIVE'),
                'Unexpected Google post or moderation state')
        return post
    post=read_back()
    if not (post.get('summary') or '').strip():
        def repair():
            request('PATCH',name+'?updateMask=summary',dict(summary=payload['summary']))
            return name
        once(db,uid,'google-repair',repair)
        post=read_back()
    require(' '.join((post.get('summary') or '').split())==' '.join(payload['summary'].split()),
            'Google saved an empty or different caption')
    if post['state']=='PROCESSING':
        raise SafeRetry('Pending Google moderation')
    require(post.get('media') and post.get('callToAction',{}).get('actionType')=='CALL',
            'Google photo or call button missing')
    return dict(name=name,state='LIVE',url=post.get('searchUrl'),verified=True)

def deliver_project(db,uid,facebook,website,photo,caption_writer=generate):
    """Opt-in API path. No browser actions and no reposts during moderation."""
    require(os.getenv('OCC_GOOGLE_ENABLED')=='yes' and os.getenv('OCC_GBP_TOKEN')
            and re.fullmatch(r'accounts/\d+/locations/\d+',C.get('profile') or ''),'Google publishing is paused')
    require(db.execute('SELECT 1 FROM jobs WHERE id=? AND client=?',(uid,C['client'])).fetchone(),'Unknown OCC job')
    def request(method,path,body):
        response=requests.request(method,'https://mybusiness.googleapis.com/v4/'+path,
            headers={'Authorization':'Bearer '+os.environ['OCC_GBP_TOKEN']},
            json=body,timeout=30,allow_redirects=False)
        response.raise_for_status()
        return response.json()
    def google(receipt):
        require(receipt.get('caption'),'Missing confirmed Facebook caption')
        row=db.execute('SELECT project,finish,location FROM jobs WHERE id=? AND client=?',
                       (uid,C['client'])).fetchone()
        require(row,'Unknown OCC job')
        kind,key,location=row
        city,state=location.rsplit(' ',1)
        meta=(kind,key,city,state,'')
        summary=once(db,uid,'google-copy',lambda:caption_writer(meta,receipt['caption']))
        return verified_google_post(db,uid,summary,photo,request)
    return deliver(db,uid,facebook,google,website)

if __name__=='__main__':
    scan(Path(os.environ['OCC_PRIVATE_STATE']),int(time.time()))
