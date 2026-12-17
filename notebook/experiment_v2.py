"""Experiment: leakage-safe breed target encoding + rank-averaged ensemble.

Runs grouped CV on the same data as pipeline.py. Does NOT modify published artifacts.
Goal: decide whether to integrate into the canonical notebook.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.ensemble import HistGradientBoostingClassifier, ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, log_loss, brier_score_loss
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer

SEED = 42
NUMERIC = ['Type','Age','Breed1','Breed2','Gender','Color1','Color2','Color3',
           'MaturitySize','FurLength','Vaccinated','Dewormed','Sterilized',
           'Health','Quantity','Fee','State','VideoAmt','PhotoAmt']
TRAIN='/mnt/data/tmp/opencode/petfinder_external/tabular/train.csv'
TEST='/mnt/data/tmp/opencode/petfinder_data/petfinder-adoption-prediction/test/test.csv'

def ece(y,p,bins=10):
    idx=np.clip(np.digitize(p,np.linspace(0,1,bins+1))-1,0,bins-1); out=0.
    for b in range(bins):
        m=idx==b
        if m.any(): out+=m.mean()*abs(p[m].mean()-y[m].mean())
    return float(out)

def base_features(tr, te):
    def cols(df):
        d=df.Description.fillna('').astype(str)
        return d, df.Name.isna().astype(int).to_numpy()
    td,tn=cols(tr); ed,en=cols(te)
    v=TfidfVectorizer(max_features=4000,ngram_range=(1,2),min_df=3,sublinear_tf=True)
    Xt=v.fit_transform(td); Xe=v.transform(ed)
    svd=TruncatedSVD(n_components=min(16,Xt.shape[1]-1),random_state=SEED)
    Zt=svd.fit_transform(Xt); Ze=svd.transform(Xe)
    def asm(df,Z,nm):
        X=df[NUMERIC].copy()
        for c in NUMERIC: X[c]=pd.to_numeric(X[c],errors='coerce').fillna(X[c].median())
        X['name_missing']=nm
        X['desc_len']=df.Description.fillna('').astype(str).str.len().to_numpy()
        X['desc_words']=df.Description.fillna('').astype(str).str.split().str.len().to_numpy()
        for j in range(Z.shape[1]): X[f'svd_{j}']=Z[:,j]
        return X.to_numpy(np.float32)
    return asm(tr,Zt,tn), asm(te,Ze,en)

def add_breed_te(Xtr, ytr, Xval, tr, val):
    """OOF breed target encoding with smoothing, computed on the fit fold only."""
    key_tr=(tr.Breed1.astype(str)+'_'+tr.Breed2.astype(str)).to_numpy()
    key_va=(val.Breed1.astype(str)+'_'+val.Breed2.astype(str)).to_numpy()
    prior=ytr.mean(); agg=pd.DataFrame({'k':key_tr,'y':ytr}).groupby('k').y.agg(['sum','count'])
    smooth=20.0
    enc=(agg['sum']+smooth*prior)/(agg['count']+smooth)
    mapped = pd.Series(key_va).map(enc).fillna(prior).to_numpy(np.float32)
    return np.column_stack([Xtr, np.full(len(Xtr),prior,np.float32)]), np.column_stack([Xval, mapped])

def add_rescuer_counts(tr, te):
    """Unsupervised transductive count features (no labels)."""
    allp=pd.concat([tr,te],ignore_index=True)
    cnt=allp.RescuerID.value_counts()
    return (tr.RescuerID.map(cnt).to_numpy(float).reshape(-1,1),
            te.RescuerID.map(cnt).to_numpy(float).reshape(-1,1))

def metrics(y,p):
    return dict(auc=round(roc_auc_score(y,p),5),logloss=round(log_loss(y,p,labels=[0,1]),5),
                brier=round(brier_score_loss(y,p),5),ece=round(ece(y,p),5))

def main():
    tr=pd.read_csv(TRAIN); te=pd.read_csv(TEST)
    y=(tr.AdoptionSpeed.to_numpy()>=3).astype(int)
    groups=tr.RescuerID.astype(str).to_numpy()
    cv=StratifiedGroupKFold(n_splits=5,shuffle=True,random_state=SEED)
    rc_tr,rc_te=add_rescuer_counts(tr,te)
    store={k:np.zeros(len(y)) for k in ['base_gb','base_lr','te_gb','te_lr','te_gb_rf','rank_avg']}
    for fold,(fit,val) in enumerate(cv.split(tr,y,groups)):
        A,B=base_features(tr.iloc[fit],tr.iloc[val])
        A=np.column_stack([A,rc_tr[fit]]); B=np.column_stack([B,rc_tr[val]])
        A2,B2=add_breed_te(A,y[fit],B,tr.iloc[fit],tr.iloc[val])

        def fit_gb(X,yy):
            m=HistGradientBoostingClassifier(max_iter=180,learning_rate=.07,max_leaf_nodes=31,
                                             l2_regularization=1.,random_state=SEED); m.fit(X,yy); return m
        def fit_lr(X,yy):
            s=StandardScaler().fit(X); m=LogisticRegression(max_iter=2000,C=.5)
            m.fit(s.transform(X),yy); return lambda Z:m.predict_proba(s.transform(Z))[:,1]
        gb=fit_gb(A,y[fit]); store['base_gb'][val]=gb.predict_proba(B)[:,1]
        lr=fit_lr(A,y[fit]); store['base_lr'][val]=lr(B)
        gb2=fit_gb(A2,y[fit]); p2=gb2.predict_proba(B2)[:,1]; store['te_gb'][val]=p2
        lr2=fit_lr(A2,y[fit]); p3=lr2(B2); store['te_lr'][val]=p3
        rf=ExtraTreesClassifier(n_estimators=300,min_samples_leaf=4,n_jobs=-1,random_state=SEED)
        rf.fit(A2,y[fit]); p4=rf.predict_proba(B2)[:,1]
        store['te_gb_rf'][val]=(rankdata(p2)/len(val)+rankdata(p4)/len(val))/2
        store['rank_avg'][val]=(rankdata(gb.predict_proba(B)[:,1])/len(val)
                                +rankdata(p2)/len(val)+rankdata(p3)/len(val))/3
        print('fold',fold,'base',round(metrics(y[val],store['base_gb'][val])['auc'],4),
              'te',round(metrics(y[val],p2)['auc'],4),
              'rankavg',round(metrics(y[val],store['rank_avg'][val])['auc'],4))
    for k,v in store.items(): print(k,metrics(y,v))

if __name__=='__main__': main()
