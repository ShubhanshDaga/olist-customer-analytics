"""Run python analyse.py PATH_TO_EXTRACTED_KAGGLE_FOLDER. Local outputs are rebuilt."""
import sqlite3, sys, json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import ttest_ind

here=Path(__file__).resolve().parent
raw=Path(sys.argv[1])
out=here/'results'
out.mkdir(exist_ok=True)
db=sqlite3.connect(':memory:')
tables={'orders':'orders','items':'order_items','customers':'customers','reviews':'order_reviews','products':'products','translation':None}
for table,name in tables.items():
    f='olist_'+name+'_dataset.csv' if name else 'product_category_name_translation.csv'
    pd.read_csv(raw/f).to_sql(table,db,index=False)
db.executescript((here/'sql/analysis.sql').read_text())
def query(name):
    return pd.read_sql('SELECT * FROM '+name,db)
d=query('delivered')
assert d.order_id.is_unique and len(d)==db.execute("SELECT COUNT(*) FROM orders WHERE order_status='delivered'").fetchone()[0]
monthly=query('monthly')
cats=query('categories').sort_values('position')
assert np.isclose(cats.gmv.sum(),d.gmv.sum())
# Flag the upper tail for sensitivity analysis. Preserve actual merchandise totals.
d['large']=d.gmv>d.gmv.quantile(.99)
d['purchased']=pd.to_datetime(d.purchased)
asof=d.purchased.max()+pd.Timedelta(days=1)
r=d.groupby('buyer').agg(last=('purchased','max'),frequency=('order_id','size'),monetary=('gmv','sum'))
r['recency']=(asof-r['last']).dt.days
r['segment']=np.select([r.frequency>=2,r.recency<=90,r.monetary>=r.monetary.quantile(.75)],
                        ['Repeat','Recent single','High-value inactive'],default='Other inactive')
segments=r.groupby('segment').agg(buyers=('last','size'),gmv=('monetary','sum'),median_days=('recency','median')).reset_index()
# Unique active buyers per cohort month. Unobserved future months are not zeros.
a=d[['buyer','month']].drop_duplicates().copy()
a['cohort']=a.groupby('buyer').month.transform('min')
a['age']=pd.to_datetime(a.month).dt.to_period('M').astype(int)-pd.to_datetime(a.cohort).dt.to_period('M').astype(int)
coh=a.groupby(['cohort','age']).size().unstack()
coh=coh.div(coh[0],axis=0)
for col in coh:
    observed=pd.PeriodIndex(coh.index,freq='M')+col<=pd.Period(d.month.max(),freq='M')
    coh.loc[observed,col]=coh.loc[observed,col].fillna(0)
coh.to_csv(out/'retention.csv')
q=d.dropna(subset=['score','late'])
late=q.loc[q.late==1,'score']
early=q.loc[q.late==0,'score']
test=ttest_ind(late,early,equal_var=False)
summary=dict(orders=len(d),customers=len(r),gmv=d.gmv.sum(),reviewed=len(q),late=len(late),
             score_late=late.mean(),score_ontime=early.mean(),p=test.pvalue,ci=list(test.confidence_interval()),
             repeat=int((r.frequency>1).sum()),p99=d.gmv.quantile(.99),
             trimmed_gap=q[~q.large].groupby('late').score.mean().diff().iloc[-1])
print(summary)
print(segments,cats.head(3))
for name,frame in [('monthly',monthly),('categories',cats),('segments',segments),
                   ('ratings',q.groupby('late').score.agg(['mean','size']).reset_index())]:
    frame.to_csv(out/(name+'.csv'),index=False)
(out/'summary.json').write_text(json.dumps(summary,indent=2))
db.close()
