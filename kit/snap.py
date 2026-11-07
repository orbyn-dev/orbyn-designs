import json,subprocess,sys,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m=json.load(open(R+'/out/previews_meta.json'))
names=sys.argv[2:] or list(m)
W=int(sys.argv[1])
for k in names:
    v=m[k]; w=W if not v['phone'] else 300; h=int(w*(v['h']+v['gut'])/v['w'])
    subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome","--headless=new","--disable-gpu","--hide-scrollbars","--force-device-scale-factor=1","--run-all-compositor-stages-before-draw","--virtual-time-budget=1500","--window-size=%d,%d"%(w,h),"--screenshot="+R+"/cs/%s.png"%k,"file://"+R+"/out/previews/%s.html"%k],capture_output=True,timeout=60)
    print(k)
