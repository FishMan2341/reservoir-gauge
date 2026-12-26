import json,time,urllib.request,urllib.error
H={'User-Agent':'Mozilla/5.0 (research)'}
def get(u,data=None,tries=4):
    h=dict(H)
    if data is not None: data=json.dumps(data).encode();h['Content-Type']='application/json'
    for k in range(tries):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u,data=data,headers=h),timeout=90).read())
        except urllib.error.HTTPError as e:
            if e.code in(400,401,403,404): raise
            time.sleep(5*(k+1))
        except Exception as e: time.sleep(4*(k+1))
    raise RuntimeError('failed '+u)
