from intake import *
import tempfile,shutil
from datetime import timezone
C['inbox']='offline-test'
for index in range(1,9):
    for suffix in (f'{index:02}',f'({index})'):
        assert parse(f'Three Car Garage Coyote Flake Republic MO {suffix}.jpg') == (
            ('Three-car garage','coyote','Republic','MO',''),index)
def reject(call):
    try:call()
    except ValueError:return
    raise AssertionError('Must reject invalid data')

for label in ['Three-Car Garage - Creekbed - Springfield MO','Basement Floor - Glacier - Nixa MO','Shop Floor - Arrowhead - Belle MO','Commercial Kitchen - Gravel - Branson MO','Two-Car Garage - Ozark Flake - Kimberling City MO']:
    for ext in ['JPG','png','jpeg','webp']:
        assert parse(label+' - 01.'+ext)[1]==1
assert parse('GARAGE_CREEKBED_Springfield, MO_02 [A1].jpg')[0][-1]=='A1'
reject(lambda:parse('Garage - unspecified - Nixa MO - 1.jpg'))
C['schedule']='06:00'
for month,offset in [(1,-6),(7,-5)]:
    s=slot(datetime(2026,month,12,9,tzinfo=timezone.utc))
    assert s.hour==6 and s.utcoffset()==timedelta(hours=offset)
C['schedule']='as_ready'

def fixture(out):
    files=[]
    for i in [3,1,4,2]:
        f=out/f'Two-Car Garage - Creekbed - Springfield MO - {i:02}.jpg'
        shutil.copyfile(f'gray-flake-garage-floor-springfield-mo-{i}.jpg',f)
        files.append(f)
    uid,meta,items=batch(files,'fixture',600)
    assert uid!=batch(files,'separate',600)[0]
    reject(lambda:batch(files,'fixture',599))
    reject(lambda:batch(files,'',600))
    reject(lambda:batch(files+files,'fixture',600))
    reject(lambda:batch(files[2:],'fixture',600))
    reject(lambda:batch(files+[Path('Garage - Creekbed - Ozark MO - 05.jpg')],'fixture',600))
    assert items[0]==files[1]
    original=[f.read_bytes() for f in items]
    assets=render(items,out,uid+'-creekbed-two-car-garage-springfield-mo')
    assert original==[f.read_bytes() for f in items]
    from PIL import ImageChops,ImageStat
    diff=ImageChops.difference(Image.open(out/'facebook-01.jpg'),Image.open(out/'google-01.jpg'))
    assert ImageStat.Stat(diff.crop((1010,1140,1240,1240))).mean[0]>12
    assert ImageStat.Stat(diff.crop((0,0,950,950))).mean[0]<4
    reject(lambda:render(items,out,'review',branded=True))
    db=tracker(out/'tracking.sqlite')
    db.execute("insert into jobs values(?,?,?,?,?,?,?,'preview',NULL)",(uid,C['client'],meta[0],meta[2]+' MO',meta[1],4,'fixture'))
    db.commit()
    calls=[]
    def fb():
        calls.append('facebook')
        return dict(id='mock',url='mock',timestamp='mock')
    def gbp(post):
        calls.append('google')
        if calls.count('google')==1:raise SafeRetry()
    def site(post):calls.append('website')
    assert deliver(db,uid,fb,gbp,site)==['google']
    assert deliver(db,uid,fb,gbp,site)==[]
    assert deliver(db,uid,fb,gbp,site)==[]
    assert calls==['facebook','google','website','google']
    db.close()
    return uid,meta,assets

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as folder:fixture(Path(folder))
    print('PASS parsing, grouping, quiet period, preservation, logo, DST, independent retries and replay')
