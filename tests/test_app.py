import http.client
import json
from pathlib import Path
import sys
import threading
import time
from urllib.request import urlopen

import pytest
from engine.app import make_app, receive_upload


def multipart(video=b'movie-bytes', mode='teaching', boundary='test-boundary'):
    return (f'--{boundary}\r\nContent-Disposition: form-data; name="video"; filename="x.mp4"\r\n'
            'Content-Type: video/mp4\r\n\r\n').encode()+video+(
            f'\r\n--{boundary}\r\nContent-Disposition: form-data; name="mode"\r\n\r\n{mode}'
            f'\r\n--{boundary}--\r\n').encode()


@pytest.fixture
def app(tmp_path):
    (tmp_path/'webapp').mkdir(); (tmp_path/'webapp/index.html').write_text('local app')
    (tmp_path/'teaching/cvs_quiz').mkdir(parents=True)
    (tmp_path/'teaching/cvs_quiz/example.jpg').write_bytes(b'quiz-image')
    def command(run_id, video, mode):
        code = ("from pathlib import Path;import json,time;"
                f"p=Path({str(tmp_path/'runs'/run_id)!r});p.mkdir();"
                "f=(p/'live.jsonl').open('w');f.write('{\"t_video\":0}\\n{\"t_video\":');f.flush();"
                "time.sleep(.6);f.write('1}\\n');f.close();"
                "(p/'summary.json').write_text(json.dumps({'error':None}))")
        return [sys.executable, '-c', code]
    server=make_app(tmp_path,port=0,command_factory=command,gpu='stub')
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    yield server,tmp_path
    for job in server.app_state.jobs.values():job['process'].wait(timeout=5)
    server.shutdown();server.server_close();thread.join()


def request(server,method,path,body=None,headers=None):
    c=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=10)
    c.request(method,path,body=body,headers=headers or {});r=c.getresponse();data=r.read();c.close()
    return r.status,data,dict(r.getheaders())


def test_app_upload_rows_exclusivity_and_complete_lines(app):
    server,root=app
    assert server.server_address[0]=='127.0.0.1'
    assert request(server,'GET','/')[1]==b'local app'
    assert json.loads(request(server,'GET','/api/health')[1])['modules']==['rdv','det','cvs','general']
    body=multipart();headers={'Content-Type':'multipart/form-data; boundary=test-boundary'}
    code,data,_=request(server,'POST','/api/analyze',body,headers);assert code==200
    run=json.loads(data)['run_id'];assert (root/'runs/uploads'/run/'input.mp4').read_bytes()==b'movie-bytes'
    assert request(server,'POST','/api/analyze',body,headers)[0]==409
    deadline=time.monotonic()+5;seen_partial=False
    while time.monotonic()<deadline:
        response=json.loads(request(server,'GET',f'/api/runs/{run}/rows?from=0')[1])
        if response['state']=='running' and response['rows']==[{'t_video':0}]:seen_partial=True
        if response['state']=='done':break
        time.sleep(.02)
    assert seen_partial and response['rows']==[{'t_video':0},{'t_video':1}] and response['next']==2
    assert json.loads(request(server,'GET',f'/api/runs/{run}/rows?from=1')[1])['rows']==[{'t_video':1}]
    assert request(server,'GET',f'/api/runs/{run}/rows?from=-1')[0]==400


def test_readonly_paths_ranges_and_errors(app):
    server,root=app
    assert request(server,'GET','/quiz/example.jpg')[1]==b'quiz-image'
    assert request(server,'GET','/quiz/%2e%2e/%2e%2e/webapp/index.html')[0]==404
    run=root/'runs/existing';run.mkdir(parents=True);(run/'video.mp4').write_bytes(b'0123456789')
    code,data,headers=request(server,'GET','/runs/existing/video.mp4',headers={'Range':'bytes=2-5'})
    assert code==206 and data==b'2345' and headers['Content-Range']=='bytes 2-5/10'
    assert request(server,'GET','/runs/existing/video.mp4',headers={'Range':'bytes=100-'})[0]==416
    assert request(server,'GET','/runs/existing/../../webapp/index.html')[0]==404
    assert request(server,'GET','/api/runs/missing/rows')[0]==404
    assert request(server,'POST','/runs/existing/video.mp4',b'write')[0]==404
    assert (run/'video.mp4').read_bytes()==b'0123456789'
    assert request(server,'POST','/api/analyze',multipart(mode='bad'),{'Content-Type':'multipart/form-data; boundary=test-boundary'})[0]==400
    assert not server.app_state.reserved


def test_streaming_multipart_chunk_boundary_and_unexpected_fields(tmp_path):
    import io
    payload=b'X'*65510+b'\r\n'+b'Y'*100_000
    video,mode=receive_upload(io.BytesIO(multipart(payload)),len(multipart(payload)),
                             'multipart/form-data; boundary=test-boundary',tmp_path)
    assert video.read_bytes()==payload and mode=='teaching'
    with pytest.raises(ValueError,match='boundary'):
        receive_upload(io.BytesIO(b'x'),1,'video/mp4',tmp_path)


def test_subprocess_error_surfaces_last_error_line(app):
    server,root=app
    server.app_state.command_factory=lambda *args:[sys.executable,'-c',"import sys;print('witness failure',flush=True);sys.exit(2)"]
    code,data,_=request(server,'POST','/api/analyze',multipart(),{'Content-Type':'multipart/form-data; boundary=test-boundary'})
    run=json.loads(data)['run_id'];server.app_state.jobs[run]['process'].wait(timeout=5)
    result=json.loads(request(server,'GET',f'/api/runs/{run}/rows')[1])
    assert result['state']=='error' and result['message']=='witness failure' and result['rows']==[]
