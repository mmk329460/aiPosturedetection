import time, math, sqlite3, threading
from pathlib import Path
from flask import Flask, render_template, Response, jsonify
import cv2
import mediapipe as mp
app=Flask(__name__)
DB=Path(__file__).with_name('posture.db')
lock=threading.RLock()
state={'status':'Stopped','neck':0,'back':0,'good':0.,'bad':0.,'alerts':0,'baseline':None,'angles':None,'view':None}
running=False
worker=None
frame=None
with sqlite3.connect(DB) as db:
    db.execute('CREATE TABLE IF NOT EXISTS sessions (ended TEXT, good REAL, bad REAL, alerts INTEGER)')
def tilt(a,b,w,h):
    return math.degrees(math.atan2(abs((a.x-b.x)*w),abs((a.y-b.y)*h)))
def monitor():
    global running,frame
    cap=None
    try:
        cap=cv2.VideoCapture(0)
        if not cap.isOpened(): raise RuntimeError('Camera unavailable')
        last=time.monotonic(); bad_since=None; warned=False
        with mp.solutions.pose.Pose(model_complexity=0,min_detection_confidence=.6,min_tracking_confidence=.6) as pose:
            while running:
                ok,img=cap.read()
                if not ok: raise RuntimeError('Camera frame unavailable')
                h,w=img.shape[:2]; result=pose.process(cv2.cvtColor(img,cv2.COLOR_BGR2RGB)); now=time.monotonic(); dt=min(now-last,1); last=now
                with lock:
                    state.update(status='Show your head and both shoulders',angles=None,view=None)
                    if result.pose_landmarks:
                        p=result.pose_landmarks.landmark
                        def visible(*ids): return all(p[i].visibility>.5 for i in ids)
                        def horizontal(a,b): return math.degrees(math.atan2(abs((a.y-b.y)*h),abs((a.x-b.x)*w)))
                        shoulder_width=abs(p[11].x-p[12].x)*w
                        head_width=abs(p[7].x-p[8].x)*w
                        front=visible(7,8,11,12) and shoulder_width>max(20,head_width*1.2)
                        angles=None
                        if front:
                            angles=[horizontal(p[7],p[8]),horizontal(p[11],p[12])]
                            view='Front'
                        else:
                            ids=max([(7,11,23),(8,12,24)],key=lambda ids:min(p[i].visibility for i in ids))
                            if visible(*ids) and shoulder_width<max(25,head_width*1.2):
                                e,sh,hp=[p[i] for i in ids]
                                angles=[tilt(e,sh,w,h),tilt(sh,hp,w,h)]
                                view='Side'
                        if angles is not None:
                            neck,back=angles
                            state.update(neck=round(neck,1),back=round(back,1),angles=angles,view=view)
                            baseline=state['baseline'] or {}
                            n,b=baseline.get(view,[0,0])
                            bad=abs(neck-n)>(12 if front else 15) or abs(back-b)>(10 if front else 12)
                            state['status']='Adjust posture' if bad else 'Good posture'
                            state['bad' if bad else 'good']+=dt
                    if state['status']=='Adjust posture':
                        if bad_since is None: bad_since=now
                        if now-bad_since>=5 and not warned: state['alerts']+=1; warned=True
                    else: bad_since=None; warned=False
                    label=state['status']
                if result.pose_landmarks: mp.solutions.drawing_utils.draw_landmarks(img,result.pose_landmarks,mp.solutions.pose.POSE_CONNECTIONS)
                cv2.putText(img,label,(12,32),cv2.FONT_HERSHEY_SIMPLEX,.7,(0,255,255),2)
                ok,buf=cv2.imencode('.jpg',img)
                if ok:
                    with lock: frame=buf.tobytes()
    except Exception as e:
        with lock: state['status']=str(e)
    finally:
        if cap is not None: cap.release()
        with lock:
            running=False; frame=None; state['angles']=None
            with sqlite3.connect(DB) as db:
                if state['good']+state['bad']>0: db.execute("INSERT INTO sessions VALUES(datetime('now','localtime'),?,?,?)",(state['good'],state['bad'],state['alerts']))
@app.get('/')
def home(): return render_template('index.html')
@app.post('/start')
def start():
    global running,worker
    with lock:
        if worker and worker.is_alive(): return jsonify(ok=False)
        state.update(status='Starting',good=0.,bad=0.,alerts=0,baseline=None,angles=None,neck=0,back=0,view=None)
        running=True; worker=threading.Thread(target=monitor,daemon=True); worker.start()
    return jsonify(ok=True)
@app.post('/stop')
def stop():
    global running
    running=False
    if worker: worker.join(timeout=5)
    with lock:
        if not worker or not worker.is_alive(): state['status']='Stopped'
    return jsonify(ok=True)
@app.post('/calibrate')
def calibrate():
    with lock:
        if not running or state['angles'] is None: return jsonify(ok=False)
        baseline=state['baseline'] or {}
        baseline[state['view']]=state['angles'][:]
        state['baseline']=baseline
    return jsonify(ok=True)
@app.get('/stats')
def stats():
    with lock: return jsonify(**state,running=running)
@app.get('/history')
def history():
    with sqlite3.connect(DB) as db: return jsonify(db.execute('SELECT * FROM sessions ORDER BY rowid DESC LIMIT 30').fetchall())
@app.get('/video')
def video():
    def stream():
        while running:
            with lock: data=frame
            if data: yield b'--frame\r\nContent-Type: image/jpeg\r\n\r\n'+data+b'\r\n'
            time.sleep(.06)
    return Response(stream(),mimetype='multipart/x-mixed-replace; boundary=frame')
if __name__=='__main__': app.run(host='127.0.0.1',port=5000,threaded=True)
