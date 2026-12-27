"""Rolling daily replay. Run from the project directory."""
import os
os.environ['OMP_NUM_THREADS']='1'
import pandas as pd
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor

def prepare(raw):
    days=pd.date_range('2023-01-01','2025-12-31',name='day')
    assert raw.he.between(1,24).all() and raw.day.isin(days).all()
    def matrix(field):
        return raw.pivot(index='day',columns='he',values=field).reindex(index=days,columns=range(1,25))
    a,p=matrix('mw'),matrix('published')
    spikes=a>1.8*np.maximum(a.shift(1,axis=1),a.shift(-1,axis=1))
    valid=(a.gt(0)&~spikes).all(axis=1)
    X=pd.DataFrame(index=pd.MultiIndex.from_product([days,range(1,25)],names=['day','he']))
    d=X.index.get_level_values(0)
    X['hour']=X.index.get_level_values(1)
    X['weekday']=d.weekday
    X['weekend']=d.weekday>=5
    for f in (np.sin,np.cos):
        X[f.__name__]=f(2*np.pi*d.dayofyear/365.25)
    audit=pd.DataFrame({'actual':valid,'reference':p.gt(0).all(axis=1)})
    for k in (2,3,7):
        audit[f'lag{k}']=valid.shift(k,fill_value=False)
        lag=a.shift(k)
        X[f'he{k}']=lag.to_numpy().ravel()
        for op in ('max','mean','idxmax'):
            X[f'{op}{k}']=np.repeat(getattr(lag.fillna(0),op)(axis=1).values,24)
    return X,a,p,audit

def daily(curves):
    result=pd.DataFrame()
    for name,c in curves.items():
        result[name]=c.max(axis=1)
        result[name+'_he']=c.idxmax(axis=1)
    return result

def scores(r):
    rows={}
    for name in ['weekly','boost','published']:
        m=(r[name]-r.actual).abs()
        h=(r[name+'_he']-r.actual_he).abs()
        rows[name]=[len(m),m.mean(),h.mean(),(h<=1).sum(),(m>=500).sum()]
    return pd.DataFrame.from_dict(rows,orient='index',columns=['days','MAE_MW','MAE_h','within_1h','miss_500MW'])

def main():
    X,a,p,audit=prepare(pd.read_csv('azps.csv',parse_dates=['day']))
    print(audit[~audit.actual])
    audit.to_csv('coverage.csv')
    usable=audit.drop(columns='reference').all(axis=1)
    for name,start,end in [('validation','2024-07-01','2024-12-31'),('test','2025-01-01','2025-12-31')]:
        train=a.index[usable & (a.index<=pd.Timestamp(start)-pd.Timedelta(days=2))]
        test=a.index[usable & (a.index>=start)&(a.index<=end)]
        assert audit.loc[test,'reference'].all()
        print(name,len(train),len(test))
        model=HistGradientBoostingRegressor(max_iter=150,max_leaf_nodes=15,learning_rate=.06,
            l2_regularization=2,early_stopping=False,random_state=42)
        model.fit(X.loc[train],a.loc[train].values.ravel())
        pred=pd.DataFrame(model.predict(X.loc[test]).reshape(-1,24),index=test,columns=a.columns)
        curves=dict(actual=a.loc[test],weekly=a.shift(7).loc[test],boost=pred,published=p.loc[test])
        r=daily(curves)
        r.to_csv(name+'.csv')
        print(scores(r))
        if name=='test':
            pd.concat({k:v.stack() for k,v in curves.items()},axis=1).to_csv('profiles.csv')
            from report import render
            render(r,scores(r))
if __name__=='__main__':
    main()
