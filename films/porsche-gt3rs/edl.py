# the cut, in beats of 0.4 s (150 bpm); frames at 24 fps
B=lambda b:round(b*9.6)
NG=dict(gain=1.35,bloom=.55,bloom_at=140,con=.10,sat=1.12)
DG=dict(bloom=.55,bloom_at=165,con=.12,sat=1.06)
DL=dict(DG,gain=1.2)
E=[ # name, beat in, beat out, clip definition (blue-hour version)
('a01',0,10,dict(shot='k11',a=0,tout='whipL',grade=DL)),
('b1',10,16,dict(burst=[('k19',14),('k02',52),('k16',18),('k07',30),('k13',12),('k18',30),('k15',20),('k09',34),('k23',20),('k17',60),('k10',22),('k05',50)],tin='whipL',tout='push',grade=DG)),
('a02',16,24,dict(shot='k03s',a=0,tin='punch',flash=1,tout='whipR',grade=DL)),
('a03',24,29,dict(shot='k01',a=0,tin='whipR',tout='whipL',grade=DG)),
('a04',29,34,dict(shot='k04',a=0,tin='whipL',tout='push',grade=DG)),
('a05',34,42,dict(shot='k05',a=0,tin='push',tout='push',grade=DG)),
('a06',42,46,dict(shot='k06',a=0,tin='push',tout='whipL',grade=DG)),
('a07',46,52,dict(shot='k07',a=4,tin='whipL',tout='push',grade=DL)),
('a08',52,68,dict(shot='g01',a=0,floor=[(0,.776),(40,.81),(80,.915),(110,1.12)],grade=dict(con=.30,sat=1.15,bloom=.6,bloom_at=150),tin='push',tout='push')),
('a09',68,74,dict(shot='k09',a=0,tin='push',tout='whipL',grade=DL)),
('a10',74,79,dict(shot='k10',a=0,tin='whipL',tout='push',grade=DL)),
('a11',79,83,dict(shot='k13',a=0,speed=.96,tin='push',tout='spin',grade=DG)),
('a12',83,88,dict(shot='k02',a=0,tin='spin',tout='whipR',grade=DG)),
('a13',88,93,dict(shot='k14',a=0,tin='whipR',tout='whipD',grade=dict(DG,gain=1.4))),
('a14',93,96,dict(shot='k15',a=0,tin='whipD',tout='whipU',grade=DG)),
('a15',96,100,dict(shot='k16',a=0,tin='whipU',tout='push',grade=DG)),
('a16',100,108,dict(shot='k17',a=0,tin='push',tout='whipR',grade=dict(DG,gain=1.25))),
('a17',108,113,dict(shot='k18',a=0,tin='whipR',tout='push',grade=dict(DG,gain=1.25))),
('a18',113,116,dict(shot='k19',a=0,tin='push',tout='spin',grade=DG)),
('a19',116,122,dict(shot='k20',a=0,tin='spin',tout='whipL',grade=DG)),
('a20',122,127,dict(shot='k21',a=0,tin='whipL',tout='whipU',grade=DG)),
('a21',127,131,dict(shot='k22',a=0,speed=.95,tin='whipU',tout='push',grade=DG)),
('a22',131,135,dict(shot='k23',a=0,tin='push',tout='whipL',grade=DG)),
('a23',135,140,dict(shot='k24',a=0,tin='whipL',tout='push',grade=DG)),
('a24',140,147,dict(shot='k26',a=0,tin='push',tout='whipR',grade=dict(DG,gain=1.25))),
('a25',147,154,dict(shot='k25',a=0,tin='whipR',tout='push',grade=dict(DG,gain=1.3))),
('a26',154,156.5,dict(shot='k02',a=48,tin='push',tout='whipL',grade=DG)),
('a27',156.5,172,dict(shot='k27',a=0,tin='whipL',tout='push',grade=dict(DG,gain=1.4))),
('b2',172,180,dict(burst=[('k11',70),('k18',12),('k02',20),('g01',118),('k15',14),('k07',18),('k19',20),('k20',30),('k09',44),('k17',68),('k13',24),('k10',30),('k06',20),('k25',56),('g01',128),('k03',60)],tin='push',tout='push',grade=DG)),
('a28',180,196.25,dict(shot='s11i',a=0,speed=143/155,tin='punch',flash=.8)),
]
CUT=[(n,B(a),B(b),d) for n,a,b,d in E];TOTAL=CUT[-1][2];D=TOTAL/24
# voice: (start, end in rep48.wav, time in the film)
V=[(.42,1.39,.6),(1.77,4.24,1.75),(4.88,8.13,6.5),(8.85,9.87,10.05),(10.56,12.28,11.45),(13.33,14.91,13.75),(15.36,16.51,15.65),(16.83,17.49,17.0),(17.75,18.53,17.9),(19.25,20.34,19.0),
(21.0,22.14,20.95),(22.91,24.9,22.9),(25.51,26.87,25.5),(27.78,28.47,27.4),(28.97,29.75,28.4),(30.57,31.18,29.9),(31.45,32.73,30.75),
(33.51,34.15,33.35),(34.42,35.11,34.25),(35.62,36.21,35.4),(36.69,37.42,36.5),(37.69,38.68,37.5),(38.96,40.26,38.8),(41.03,42.03,40.7),(42.73,43.63,42.55),
(44.7,46.23,46.6),(47.08,47.81,48.75),(48.5,49.55,49.85),(50.17,51.23,51.15),(51.95,53.37,52.75),(54.09,55.19,54.5),(56.18,57.11,56.1),(57.54,59.5,57.4),(60.19,61.21,59.7),(61.56,62.52,60.95),
(63.62,64.92,62.75),(65.86,66.81,64.45),(67.43,68.92,65.7),(70.03,71.47,72.5),(71.96,73.5,74.35)]
if __name__=='__main__':
    need={}
    for n,a,b,d in CUT:
        if 'burst' in d:
            for s,f in d['burst']: need.setdefault(s,set()).update(range(f,f+6))
        else: need.setdefault(d['shot'],set()).update(range(d.get('a',0),d.get('a',0)+int((b-a-1)*d.get('speed',1)+1.99)))
        if 'night' in d: need.setdefault('n01',set()).update(range(d['a']+d['night'][1],d['a']+b-a))
    print(TOTAL,D);print({k:(min(v),max(v),len(v)) for k,v in need.items()})
