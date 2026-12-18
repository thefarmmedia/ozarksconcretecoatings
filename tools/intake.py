"""OCC batch preparation. Run from the site root. Keep private state outside the site."""
import hashlib,json,os,re,sqlite3,sys,time,subprocess
from pathlib import Path
from datetime import datetime,timedelta
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps
import requests

C=json.loads(Path('tools/occ.json').read_text(encoding='utf8'))
for name in ('drive','root','inbox'):
    C[name]=os.getenv('OCC_'+name.upper(), C[name])
def slug(s):
    return re.sub('[^a-z0-9]+','-',s.lower()).strip('-')

colors={slug(s):s for s in re.findall('data-name="([^"]+)"',Path('colors.html').read_text(encoding='utf8'))}
for sw in Path().glob('visualizer-swatch-*.webp'):
    key=sw.stem[18:]
    colors.setdefault(key,key.replace('-',' ').title())

def require(ok,reason):
    if not ok: raise ValueError(reason)

def parse(name):
    require(Path(name).suffix.lower() in ['.jpg','.jpeg','.png','.webp'],'Unsupported format')
    s=Path(name).stem.replace('–','-').replace('—','-').strip()
    job=re.search(r'\s*\[([A-Za-z0-9_-]{1,48})\]$',s)
    if job:s=s[:job.start()]
    # Explorer adds a parenthesized index when renaming multiple files.
    s=re.sub(r'\s*\((\d{1,4})\)\s*$',r' \1',s)
    s=re.sub(r'[_|]+',' - ',s)
    m=re.fullmatch(r'(.+)\s*-\s*([a-zA-Z ]+?)\s*-\s*([a-zA-Z .\']+?)[, .]+([A-Za-z]{2})\s*[-. ]+\s*(\d{1,4})',s.strip())
    if not m:
        m=re.fullmatch(r'((?:\w+[ -]car +)?(?:garage|shop|basement|commercial kitchen|commercial|patio|walkway)(?: floor)?)'
                       r'\s+([a-z ]+? flake)\s+([a-z .\x27]+?)[, ]+([a-z]{2})\s+(\d{1,4})',s.strip(),re.I)
    require(m,'Missing or ambiguous filename fields')
    kind,finish,city,state,seq=m.groups()
    kind=slug(kind).replace('-',' ')
    require(re.fullmatch(r'(?:(?:one|two|three|four|[1-9]) car )?(?:garage|shop|basement|commercial kitchen|commercial|patio|walkway)(?: floor)?',kind),'Unknown project type')
    kind=kind.removesuffix(' floor').replace(' car ','-car ').capitalize()
    city=' '.join(city.split()).title()
    state=state.upper()
    color=slug(finish).removesuffix('-flake')
    require(color in colors and state in C['states'] and int(seq)>0 and 1<len(city)<60,'Check location, color or sequence')
    return (kind,color,city,state,job[1] if job else ''),int(seq)

def batch(files,folder,quiet):
    require(quiet>=600,'Uploads still active')
    rows=[(*parse(f.name),f) for f in files]
    require(len({r[0] for r in rows})==1,'Conflicting or missing fields')
    meta=rows[0][0]
    require(folder or meta[-1],'Ambiguous job identity')
    require(sorted(r[1] for r in rows)==list(range(1,len(rows)+1)),'Check featured photo, gaps or duplicates')
    ordered=[r[2] for r in sorted(rows,key=lambda r:r[1])]
    require(C['inbox'],'Configure OCC_INBOX')
    identity=hashlib.sha256((C['inbox']+'|'+(folder or meta[-1])).encode()).hexdigest()[:16]
    return identity,meta,ordered

def render(files,out,base,clean=None,branded=False):
    require(not branded or (clean and len(clean)==len(files)),'Clean originals required for review')
    logo=Image.open(C['logo']).convert('RGBA')
    out.mkdir(parents=True,exist_ok=True)
    assets=[]
    for i,source in enumerate(clean or files,1):
        with Image.open(source) as raw:
            require(raw.format in ('JPEG','PNG','WEBP') and not getattr(raw,'is_animated',False),'Invalid photo')
            im=ImageOps.exif_transpose(raw).convert('RGB')
        fb=out/f'facebook-{i:02}.jpg'
        if branded:
            fb=fb.with_suffix(files[i-1].suffix)
            fb.write_bytes(files[i-1].read_bytes())
        else:
            width=round(im.width*.18)
            mark=logo.resize((width,round(width*logo.height/logo.width)),Image.Resampling.LANCZOS)
            x,y=im.width-width-round(.03*im.width),im.height-mark.height-round(.03*im.height)
            require(y>=0,'Check crop')
            branded_copy=im.copy()
            branded_copy.paste(mark,(x,y),mark.getchannel('A').point(lambda a:round(.9*a)))
            branded_copy.save(fb,quality=95,subsampling=0)
        im.thumbnail((1600,1600),Image.Resampling.LANCZOS)
        im.save(out/f'google-{i:02}.jpg',quality=94)
        path=out/f'occ-{base}-{i:02}.webp'
        im.save(path,quality=88)
        im.thumbnail((560,1600),Image.Resampling.LANCZOS)
        im.save(path.with_stem(path.stem+'-small'),quality=84)
        assets.append(path)
    return assets

def generate(meta,facebook=None):
    kind,key,city,state,_=meta
    prompt=C['style']+(' Adapt the confirmed Facebook post for Google Business Profile. Include service, finish, city, state and an invitation. No phone, emoji or hashtags.' if facebook else ' Facebook installation post, 75 to 150 words, 4 to 6 hashtags. Begin with the service, type, city, full state and flake color in one sentence. Include the supplied phone.')
    data=dict(business=C['client'],project=kind,finish=colors[key],city=city,state=C['states'][state],phone=C['phone'] if not facebook else None,post=facebook)
    r=requests.post('https://api.openai.com/v1/responses',headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY']},json=dict(model=os.environ['OCC_MODEL'],store=False,instructions=prompt,input=json.dumps(data)),timeout=50)
    r.raise_for_status()
    text=next(c['text'] for item in r.json()['output'] for c in item.get('content',[]) if c['type']=='output_text')
    lead=text if facebook else re.split('[!?.]',text)[0]
    require(all(v.lower() in lead.lower() for v in (city,colors[key],C['states'][state],kind.split()[-1])) and re.search('floor|coating|epoxy',lead,re.I),'Check opening')
    require(not re.search(r'https?:|www\.|\*\*|\$|warrant|sq\.? ft',text,re.I),'Review claims')
    if facebook:require(not re.search(r'#|\d{3}|[\U0001F000-\U0001FFFF]',text),'GBP copy')
    else:require(C['phone'] in text and 'free estimate' in text.lower() and 4<=text.count('#')<=6 and 75<=len(text.split())<=150,'Facebook copy')
    return text

def project(uid,meta,assets,overview,source=None):
    kind,key,city,state,_=meta
    catalog=Path('tools/projects.json')
    d=json.loads(catalog.read_text(encoding='utf-8-sig'))
    service=next(v for k,v in C['services'].items() if k in kind.lower())
    area=slug(city+' '+state)
    finish=colors[key]+' Flake'
    base=slug(f'{finish} {kind} {city} {state} {uid}')
    title=f'{kind} floor coating in {city}, {state} featuring {finish}'
    require(not any(p['slug'].endswith(uid) for p in d['projects']),'Already imported')
    d['colors'].setdefault(key,dict(label=finish,title=finish+' | Installed floors in the Ozarks',description=f'Explore completed {finish} projects by Ozarks Concrete Coatings, starting in {city}, {state}.',body=f'See {finish} across a full floor in {city}. Open a project for additional views.',advice='Compare the floor in different lighting and ask to see a sample in your space before choosing a blend.'))
    photos=[]
    for i,path in enumerate(assets,1):
        for f in [path,path.with_stem(path.stem+'-small')]:
            dest=Path('project-images')/f.name
            if dest.exists():require(dest.read_bytes()==f.read_bytes(),'Conflicting asset')
            else:dest.write_bytes(f.read_bytes())
        photos.append(['project-images/'+path.name,f'{kind} floor with {finish} in {city}, {state}, view {i}'])
    p=dict(slug=base,title=title,description=f'See {len(photos)} installation views of this {kind.lower()} floor in {city}, {state}, finished with {finish} by '+C['client']+'.',city=city,state=state,cityPage=area if Path(area+'.html').exists() else 'service-areas',service=kind+' floor coatings',servicePage=service,type=kind,color=key,body=overview,detail=f'When comparing {finish} for your own {kind.lower()}, look at the full floor from the entrance as well as the pattern up close.',photos=photos,source=source)
    if service in ['garage-floors','basement-floors']:p['also']=['residential']
    d['projects'].insert(0,p)
    catalog.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    subprocess.run([sys.executable,'tools/publish.py'],check=True)
    return 'project-'+base+'.html'

def tracker(path):
    db=sqlite3.connect(path)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, client TEXT, project TEXT, location TEXT, finish TEXT, count INTEGER, drive TEXT, status TEXT, completed TEXT);
    CREATE TABLE IF NOT EXISTS actions(job TEXT, target TEXT, status TEXT, result TEXT, error TEXT, updated TEXT, PRIMARY KEY(job,target));
    """)
    return db

def once(db,uid,target,fn):
    with db:
        db.execute('BEGIN IMMEDIATE')
        row=db.execute('SELECT status,result FROM actions WHERE job=? AND target=?',(uid,target)).fetchone()
        if row and row[0]=='done':return json.loads(row[1])
        require(not row or row[0]=='retry','Reconcile uncertain delivery first')
        db.execute("INSERT OR REPLACE INTO actions VALUES(?,?,'pending',NULL,NULL,datetime('now'))",(uid,target))
    try:
        result=fn()
        payload=json.dumps(result)
    except Exception as exc:
        with db:db.execute("UPDATE actions SET status=?,error=? WHERE job=? AND target=?",('retry' if isinstance(exc,SafeRetry) else 'review',type(exc).__name__,uid,target))
        raise
    with db:db.execute("UPDATE actions SET status='done',result=?,updated=datetime('now') WHERE job=? AND target=?",(payload,uid,target))
    return result

class SafeRetry(Exception):pass

def deliver(db,uid,fb,gbp,web):
    receipt=once(db,uid,'facebook',fb)
    require(all(receipt.get(k) for k in ('id','url','timestamp')),'Unconfirmed Facebook post')
    errors=[]
    for name,action in [('google',gbp),('website',web)]:
        try:once(db,uid,name,lambda:action(receipt))
        except Exception:errors.append(name)
    if not errors:
        with db:db.execute("UPDATE jobs SET status='complete',completed=datetime('now') WHERE id=?",(uid,))
    return errors

def slot(now,previous=None):
    when=max(now,previous+timedelta(minutes=C['spacing_minutes'])) if previous else now
    if C['schedule']=='06:00':
        local=when.astimezone(ZoneInfo('America/Chicago'))
        six=local.replace(hour=6,minute=0,second=0,microsecond=0)
        return six if six>=local else six+timedelta(days=1)
    return when
