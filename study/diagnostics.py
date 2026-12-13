from collections import Counter
from pathlib import Path
import csv, statistics
P=Path(__file__).resolve().parent
def run():
    rs=list(csv.DictReader((P/'traces.csv').open()))
    main=[r for r in rs if (r['jitter'],r['loss'],r['repeat'])==('48','0','0')]
    with (P/'diagnostics.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['stratum','value','policy','n','early','late_without_all_reports','complete_evidence','median_early_lead','max_early_lead'])
        for key,values in [('all',['all']),('workers',['4','16']),('size',['15','63','255']),('shape',['chain','star','binary','recursive'])]:
            for value in values:
                rows=[r for r in main if key=='all' or r[key]==value]
                for k in ['root','visible','quiet16','balance','joined']:
                    lead=[int(r['truth'])-int(r[k]) for r in rows if int(r[k])<int(r['truth'])]
                    unw=sum(int(r[k])<int(r['last_close']) for r in rows)
                    w.writerow([key,value,k,len(rows),len(lead),unw-len(lead),len(rows)-unw,statistics.median(lead) if lead else '',max(lead,default='')])
if __name__=='__main__':run()
