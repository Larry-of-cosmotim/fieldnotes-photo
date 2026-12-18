import os
import sqlite3,random,json,csv,sys
from pathlib import Path
def prepare():
 from PIL import Image
 db=sqlite3.connect('file:../album.db?mode=ro',uri=True)
 root=Path(os.environ['PHOTO_ROOT']).expanduser().resolve()
 rows=db.execute("select id,path,event from photos where caption!='' and lower(path) like '%.jp%g' order by id").fetchall()
 random.Random(20261218).shuffle(rows)
 seen=set(); folders=set(); sample=[]
 for i,p,event in rows:
  folder=Path(p).parent
  if folder in folders or event in seen:continue
  try:
   f=(root/p).resolve()
   if not f.is_relative_to(root):continue
   with Image.open(f) as im:im.verify()
  except Exception:continue
  sample.append([i,'tune' if len(sample)<30 else 'test','',''])
  seen.add(event);folders.add(folder)
  if len(sample)==100:break
 assert len(sample)==100,len(sample)
 with open('labels.csv','x') as f:
  w=csv.writer(f);w.writerow(['id','split','scene','tags']);w.writerows(sample)
 print(len(sample),len(seen),len(folders))
def score(path,split):
 rows=[r for r in csv.DictReader(open('labels.csv')) if r['split']==split]
 pred={}
 for line in open(path):
  v=json.loads(line)
  if v['id'] in pred:raise ValueError('duplicate prediction')
  pred[v['id']]=v
 if not rows or any(not r['scene'] or not r['tags'] or r['id'] not in pred for r in rows):raise ValueError('need complete labels and predictions')
 hit=tp=fp=fn=review=0
 for r in rows:
  v=pred[r['id']]
  hit+=v['scene']==r['scene'];review+=v['review']
  a=set(r['tags'].split('|'))-{'-'};b=set(v['tags'])
  tp+=len(a&b);fp+=len(b-a);fn+=len(a-b)
 print(dict(n=len(rows),scene_accuracy=hit/len(rows),precision=tp/(tp+fp) if tp+fp else None,recall=tp/(tp+fn) if tp+fn else None,review=review))
if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 else:score(*sys.argv[1:])
