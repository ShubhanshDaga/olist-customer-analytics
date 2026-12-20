"""Build a portable Power BI project with a self-contained Power Query snapshot."""
import json
from pathlib import Path
import pandas as pd

def build(folder=Path(__file__).parent/'PowerBI'):
    root = Path(folder)
    def save(name, data):
        target = root/name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(json.dumps(data,indent=2,allow_nan=False),encoding='utf8')
    save('Olist.pbip',dict(version='1.0',artifacts=[dict(report=dict(path='Olist.Report'))],settings=dict(enableAutoRecovery=True)))
    save('Olist.Report/definition.pbir',dict(version='4.0',datasetReference=dict(byPath=dict(path='../Olist.SemanticModel'))))
    save('Olist.SemanticModel/definition.pbism',dict(version='1.0',settings={}))
    base=Path(__file__).resolve().parent.parent/'results'
    def read(name):return pd.read_csv(base/(name+'.csv'))
    m=read('monthly').set_index('month')
    seg=read('segments').set_index('segment')
    rev=read('ratings').set_index('late').rename(index={0:'On time',1:'Late'})
    data=pd.concat([m.gmv,seg.buyers,100*m.delayed/m.dated,rev['mean']],axis=1)
    data.columns=['MetricA','MetricB','MetricC','MetricD']
    labels=['Sales', 'Customers', 'Late share', 'Rating']
    cols=[dict(name='GroupLabel',dataType='string',sourceColumn='GroupLabel')]
    measures=[]
    for k,label in zip(data,labels,strict=True):
        cols.append(dict(name=k,dataType='double',sourceColumn=k,isHidden=True))
        measures.append(dict(name=label,expression=f"AVERAGE('Metrics'[{k}])",formatString='#,0.00'))
    schema='GroupLabel=text, '+', '.join(k+'=nullable number' for k in data)
    rows=['{"'+str(d).replace(chr(34),chr(34)*2)+'", '+', '.join('null' if pd.isna(v) else str(round(v,6)) for v in row)+'}' for d,row in data.iterrows()]
    query='#table(type table ['+schema+'], {\n'+',\n'.join(rows)+'\n})'
    table=dict(name='Metrics',columns=cols,measures=measures,partitions=[dict(name='Metrics',mode='import',source=dict(type='m',expression=query.splitlines()))])
    save('Olist.SemanticModel/model.bim',dict(name='Olist',compatibilityLevel=1550,model=dict(culture='en-US',tables=[table])))
    prefix='Olist.Report/definition/'
    url='https://developer.microsoft.com/json-schemas/fabric/item/report/definition/'
    def report(file,kind,ver,**values):
        save(prefix+file,{'$schema':url+kind+'/'+ver+'/schema.json',**values})
    report('version.json','versionMetadata','1.0.0',version='2.0.0')
    report('report.json','report','2.0.0',themeCollection=dict(baseTheme=dict(name='CY24SU10',reportVersionAtImport='5.59',type='SharedResources')))
    pages=[('Sales and buyers', [('Gross merchandise value by purchase month | BRL', [0]), ('Customers by RFM segment', [1])]), ('Delivery performance', [('Late deliveries by month | %', [2]), ('Average review by delivery status | Stars out of five', [3])])]
    names=[f'{i+1:020x}' for i in range(len(pages))]
    report('pages/pages.json','pagesMetadata','1.0.0',pageOrder=names,activePageName=names[0])
    def projection(key,kind='Measure'):
        obj=dict(field={kind:dict(Expression=dict(SourceRef=dict(Entity='Metrics')),Property=key)},queryRef='Metrics.'+key)
        if kind=='Column': obj['active']=True
        return obj
    def lit(v): return dict(expr=dict(Literal=dict(Value=v)))
    for i,(page,charts) in enumerate(pages):
        path='pages/'+names[i]+'/'
        report(path+'page.json','page','1.0.0',name=names[i],displayName=page,displayOption='FitToPage',width=1280,height=720)
        for j,(title,ids) in enumerate(charts):
            name=f'{100+i*2+j:020x}'
            state=dict(Category=dict(projections=[projection('GroupLabel','Column')]),Y=dict(projections=[projection(labels[k]) for k in ids]))
            sort=dict(sort=[dict(field=projection('GroupLabel','Column')['field'],direction='Ascending')])
            chart='lineChart' if j==0 else 'clusteredColumnChart'
            visual=dict(visualType=chart,query=dict(queryState=state,sortDefinition=sort),visualContainerObjects=dict(title=[dict(properties=dict(show=lit('true'),text=lit("'"+title+"'")))]))
            report(path+'visuals/'+name+'/visual.json','visualContainer','2.1.0',name=name,position=dict(x=30,y=20+j*350,z=j,width=1220,height=330,tabOrder=j),visual=visual)

if __name__=='__main__':
    build()
