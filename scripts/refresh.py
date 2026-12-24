"""Keep stocks, quarterly international migration and annual IRCC targets separate."""
from bs4 import BeautifulSoup
import csv
import datetime as dt
import io
import re
import zipfile
if __package__:
    from .editions import CFG,read,publish,check,hashof
else:
    from editions import CFG,read,publish,check,hashof

IDS={'population':'17100009','types':'17100121','flows':'17100040'}
asylum='asylum claimants, protected persons and related groups'
LABELS={
 'population':['Population'],
 'types':['Total, non-permanent residents','Total, '+asylum,
          *[asylum.capitalize()+' '+s for s in ('with work permit only','with study permit only',
             'with work and study permits','without work or study permits')],
          'Total, permit holders and their family members','Work permit holders only',
          'Study permit holders only','Work and study permit holders','Other'],
 'flows':['Immigrants','Emigrants','Returning emigrants','Net temporary emigration',
          'Net non-permanent residents','Net emigration','Non-permanent residents, inflows',
          'Non-permanent residents, outflows']}
DIMS={'types':'Non-permanent resident types','flows':'Components of population growth'}

def quarter(stamp):
    d=dt.date.fromisoformat(stamp)
    check(d.day==1 and d.month in (1,4,7,10),'quarter boundary changed')
    return d.year*4+(d.month-1)//3

def parse_table(key,raw):
    cube=IDS[key]
    data={}
    seen=set()
    labels=LABELS[key]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        meta=list(csv.reader(io.StringIO(z.read(cube+'_MetaData.csv').decode('utf-8-sig'))))
        end=meta[1][8]
        check(meta[1][1]==cube,'table ID mismatch')
        with z.open(cube+'.csv') as src:
            for r in csv.DictReader(io.TextIOWrapper(src,encoding='utf-8-sig')):
                check(r['UOM']=='Persons' and r['SCALAR_FACTOR']=='units' and r['DECIMALS']=='0','table units changed')
                area=r['GEO']
                date=r['REF_DATE']+('-01' if key=='flows' else '')
                quarter(date)
                col=int(r['COORDINATE'].split('.')[-1])-1 if key in DIMS else 0
                check(0<=col<len(labels) and (key not in DIMS or labels[col]==r[DIMS[key]]),'dimension changed')
                cell=(area,date,col)
                check(cell not in seen,'duplicate table cell')
                seen.add(cell)
                vals=data.setdefault(area,{}).setdefault(date,[None]*len(labels))
                if r['STATUS']=='..' and not r['VALUE'] and key=='flows':
                    continue
                check(not r['STATUS'] and r['VALUE'],'missing or flagged estimate')
                vals[col]=int(r['VALUE'])
                check(key=='flows' or vals[col]>=0,'negative stock')
    check(max(data['Canada'])==end,'table incomplete')
    return data

def parse_plan(raw):
    soup=BeautifulSoup(raw,'html.parser',from_encoding='utf-8')
    text=' '.join(soup.get_text(' ',strip=True).split())
    year=re.search(r'levels targets for (\d{4})',text)[1]
    result={'year':int(year)}
    for key,desc in [('workers','new temporary workers'),('students','new student arrivals'),('permanent','new permanent residents')]:
        values=re.findall(r'([\d,]+) '+desc+' in '+year,text)
        check(len(values)==1,'missing or duplicate IRCC target')
        result[key]=int(values[0].replace(',',''))
        check(result[key]>0,'invalid IRCC target')
    return result

def validate(tables,cfg):
    pop,types,flows=(tables[k] for k in IDS)
    regions=['Canada']+sorted(set(types)-{'Canada'})
    dates=sorted(types['Canada'])
    check(len(regions)>=cfg['minimum_regions'] and dates[0]=='2021-07-01','coverage changed')
    check(len(dates)>=22 and len(pop['Canada'])>=300 and len(flows['Canada'])>=300,'history truncated')
    check(quarter(dates[-1])-quarter(dates[0])+1==len(dates),'quarter gap')
    check(max(pop['Canada'])==dates[-1] and quarter(max(flows['Canada']))==quarter(dates[-1])-1,'table periods not aligned')
    for date in dates:
        for region in regions:
            n=types[region][date]
            check(None not in n and pop[region][date][0]>=n[0],'missing stock')
            check(n[0]==n[1]+n[6] and n[1]==sum(n[2:6]) and n[6]==sum(n[7:]),'resident types inconsistent')
            if date!=dates[-1]:
                f=flows[region][date]
                check(all(f[k]!=None for k in (0,1,2,4,5,6,7)) and f[4]==f[6]-f[7],'quarterly flows inconsistent')
        for table in (pop,types):
            for i,v in enumerate(table['Canada'][date]):
                check(v==sum(table[r][date][i] for r in regions[1:]),'national total mismatch')
    return dict(regions=regions,dates=dates,asof=dates[-1],labels=LABELS,**tables)

def main():
    raw={k:read(CFG[k]) for k in [*IDS,'plan']}
    out=validate({k:parse_table(k,raw[k]) for k in IDS},CFG)
    out.update(plan=parse_plan(raw['plan']),sources={k:CFG[k] for k in raw})
    publish(out,{k:hashof(v) for k,v in raw.items()},CFG['shortcuts'])

if __name__=='__main__':
    main()
