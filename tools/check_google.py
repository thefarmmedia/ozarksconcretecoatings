"""Offline delivery tests. No account or network required."""
from unittest.mock import Mock,patch
import worker as w

photo=w.C['website']+'/project-images/occ-fixture.jpg'
caption='Coyote flake garage floor in Republic, Missouri.'
profile='accounts/123/locations/456'
name=profile+'/localPosts/789'
for bad in ('','   ','NEEDS_REVIEW',None):
    try:w.google_payload(bad,photo)
    except ValueError:pass
    else:raise AssertionError('Invalid caption allowed')

def response(**data):
    result=Mock()
    result.json.return_value=data
    return result

def scenario(results,expected,methods):
    db=w.tracker(':memory:')
    db.execute("INSERT INTO jobs VALUES('job',?,'Garage','Republic MO','coyote',6,'folder','ready',NULL)",(w.C['client'],))
    db.commit()
    fb=Mock(return_value=dict(id='1',url='fixture',timestamp='now',caption='Approved copy'))
    site=Mock(return_value='page')
    writer=Mock(return_value=caption)
    with patch.dict(w.C,profile=profile),patch.dict(w.os.environ,OCC_GOOGLE_ENABLED='yes',OCC_GBP_TOKEN='fixture'),patch.object(w.requests,'request',side_effect=results) as send:
        for errors in expected:
            assert w.deliver_project(db,'job',fb,site,photo,writer)==errors
        assert [call.args[0] for call in send.call_args_list]==methods.split()
        for call in send.call_args_list:
            if call.args[0]=='PATCH':
                assert call.args[1].endswith(name+'?updateMask=summary')
                assert call.kwargs['json']==dict(summary=caption)
    assert fb.call_count==site.call_count==writer.call_count==1
    db.close()

created=response(name=name)
blank=response(name=name,state='PROCESSING',summary=' ')
pending=response(name=name,state='PROCESSING',summary=caption)
live=response(name=name,state='LIVE',**w.google_payload(caption,photo))
failed=['google']
scenario([created,blank,created,pending,live],[failed,[],[]],'POST GET PATCH GET GET')
scenario([created,blank,created,blank],[failed,failed],'POST GET PATCH GET')
scenario([w.requests.Timeout()],[failed,failed],'POST')
scenario([created,w.requests.Timeout(),live],[failed,[]],'POST GET GET')
scenario([created,response(name=name,state='LIVE',summary='Manual edit')],[failed,failed],'POST GET')
scenario([response(name='accounts/123/locations/999/localPosts/789')],[failed,failed],'POST')
print('PASS caption verification, single repair, pending, timeouts, manual edits and location guard')
