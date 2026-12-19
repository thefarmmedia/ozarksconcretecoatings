import worker as w
from tempfile import TemporaryDirectory
import hashlib
from pathlib import Path
w.C['inbox']='test'
w.os.environ['OCC_CLEAN_INPUT']='confirmed'
photos={str(i):Path(f'gray-flake-garage-floor-springfield-mo-{i}.jpg').read_bytes() for i in range(1,5)}
items=[dict(id=k,name=f'Garage - Creekbed - Springfield MO - 0{k}.jpg',mimeType='image/jpeg',size=len(v),md5Checksum=hashlib.md5(v,usedforsecurity=False).hexdigest()) for k,v in photos.items()]
w.groups=lambda:[('fixture',items,'Clean test')]
w.drive=lambda route,**kwargs:photos[route.split('/')[-1]]
with TemporaryDirectory() as folder:
    root=Path(folder)
    w.scan(root,0)
    w.scan(root,599)
    assert not list(root.rglob('facebook*'))
    items.reverse()
    w.scan(root,600)
    w.scan(root,1800)
    assert len(list(root.rglob('facebook*')))==4
    db=w.tracker(root/'ledger.sqlite')
    assert db.execute('select count(*) from jobs').fetchone()==(1,)
    db.close()
    w.groups=lambda:[('branded',items,'Watermarked - example')]
    w.scan(root,2000)
    w.scan(root,2600)
    branded=next(p for p in root.rglob('facebook-01.jpg') if p.read_bytes()==photos['1']).parent
    assert all((branded/f'facebook-{i:02}.jpg').read_bytes()==photos[str(i)] for i in range(1,5))
    assert not list(branded.glob('google-*')) and not list(branded.glob('*.webp'))
assert len(w.facebook_payload('preview',list(photos))['attached_media'])==4
assert w.google_payload('Preview',w.C['website']+'/project-images/occ-fixture.jpg')['media'][0]['sourceUrl'].endswith('occ-fixture.jpg')
print('PASS simulated Drive poll, 4 downloads, debounce, replay and social payload shapes')
