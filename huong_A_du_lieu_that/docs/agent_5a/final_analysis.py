import pandas as pd, numpy as np, warnings, sys
warnings.filterwarnings('ignore')
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_validate, cross_val_predict, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.dummy import DummyClassifier
from sklearn.metrics import roc_auc_score, accuracy_score, f1_score, balanced_accuracy_score, confusion_matrix, brier_score_loss
from sklearn.inspection import permutation_importance
sys.stdout.reconfigure(line_buffering=True)
RS=42
# ---------- load & clean ----------
df=pd.read_csv('saudi_attrition_raw.csv')
df.columns=[c.strip() for c in df.columns]
df=df.rename(columns={'Get_ Deserved_Promotion':'Get_Deserved_Promotion','Training_programs_ During_last_three_years':'Training_programs_last3y','Rewards&Wages_Satisfaction':'Rewards_Wages_Satisfaction'})
for c in df.select_dtypes(exclude='number').columns:
    df[c]=df[c].str.strip().str.replace(r'\s+',' ',regex=True)
for c in ['Sector','Department','JobTitle']:
    df[c]=df[c].str.lower()
n0=len(df)
df=df.drop_duplicates(subset=df.columns.drop('ID')).reset_index(drop=True)
print('rows',n0,'-> after dedupe',len(df),'| missing values:',int(df.isna().sum().sum()))
y=(df.Attrition=='Yes').astype(int); print('Attrition=Yes rate: %.4f (n=%d)'%(y.mean(),len(y)))
d2=df.assign(y=y)
print('Attrition rate by ID quintile (ID = row order artefact, dropped):',d2.groupby(pd.qcut(d2.ID,5),observed=True)['y'].mean().round(3).tolist())
# ---------- leakage check on the two experience columns ----------
exp_order=['Less than 5 years','From 5 to 10 years','From 11 to 15 years','From 16 to 20 years','From 21 to 25 years','From 26 to 30 years','From 31 to 35 years']
gap=df.Years_Experience.map(exp_order.index)-df.Years_experience_lastorganization.map(exp_order.index)
print('\n=== LEAKAGE CHECK: total-experience bracket minus experience-at-last-organization bracket ===')
print(d2.assign(gap=gap).groupby('gap').y.agg(['mean','count']).to_string())
print('=> gap>0 means the person worked elsewhere before => Attrition=Yes by definition (%d rows, rate %.3f)'%((gap>0).sum(),y[gap>0].mean()))
print('   Among gap==0 rows with experience brackets equal and >=2 (never switched): Yes rate %.3f (n=%d)'%(y[(gap==0)&(df.Years_Experience.map(exp_order.index)>=2)].mean(),((gap==0)&(df.Years_Experience.map(exp_order.index)>=2)).sum()))
X=df.drop(columns=['ID','Attrition'])
for c in ['Sector','Department','JobTitle']:
    vc=X[c].value_counts(); X[c]=X[c].where(X[c].map(vc)>=20,'other')
ordmaps={
 'Age':['21 to 30','31 to 40','41 to 50','51 to 60'],
 'Years_Experience':exp_order,'Years_experience_lastorganization':exp_order,
 'MonthlySalary':['Less than 5000 SAR','From 5000 to 10000 S.R','From 11000 to 15000 S.R','From 16000 to 20000 S.R','From 21000 to 25000 S.R','From 26000 to 30000 S.R','S.R 31000 - and more'],
 'Training_programs_last3y':['I did not receive any training','From 1 to 3 training programs','From 4 to 6 training programs','From 7 training programs to more'],
 'Academic_degree':['Diploma or secondary',"Bachelor's","Master's",'Ph.D'],
}
for c,o in ordmaps.items(): assert set(X[c])<=set(o),(c,set(X[c])-set(o))
LEAK=['Years_Experience','Years_experience_lastorganization']
def build(cols,scale):
    oc=[c for c in ordmaps if c in cols]; nc=[c for c in ['Allowances'] if c in cols]
    cc=[c for c in cols if c not in oc+nc]
    return ColumnTransformer([
      ('ord',Pipeline([('o',OrdinalEncoder(categories=[ordmaps[c] for c in oc])),('s',StandardScaler() if scale else 'passthrough')]),oc),
      ('num',StandardScaler() if scale else 'passthrough',nc),
      ('cat',OneHotEncoder(handle_unknown='ignore',drop='if_binary' if scale else None),cc)],sparse_threshold=0)
def models(cols):
    return {
     'Baseline(majority)':Pipeline([('p',build(cols,True)),('m',DummyClassifier(strategy='prior'))]),
     'LogReg L2':Pipeline([('p',build(cols,True)),('m',LogisticRegression(C=0.1,max_iter=2000))]),
     'RandomForest':Pipeline([('p',build(cols,False)),('m',RandomForestClassifier(n_estimators=300,min_samples_leaf=3,max_features='sqrt',random_state=RS,n_jobs=-1))]),
     'HistGradBoost':Pipeline([('p',build(cols,False)),('m',HistGradientBoostingClassifier(learning_rate=0.05,max_depth=3,max_iter=150,l2_regularization=1.0,random_state=RS))]),
    }
Xtr_all,Xte_all,ytr,yte=train_test_split(X,y,test_size=0.2,stratify=y,random_state=RS)
print('\ntrain',len(ytr),'test',len(yte))
cv=StratifiedKFold(5,shuffle=True,random_state=RS)

def run(tag,cols):
    print('\n'+'#'*8,tag,'(%d features)'%len(cols),'#'*8)
    Xtr,Xte=Xtr_all[cols],Xte_all[cols]
    print('--- 5-fold CV on TRAIN (mean+-sd) ---')
    cvres={}
    for n,m in models(cols).items():
        r=cross_validate(m,Xtr,ytr,cv=cv,scoring=['roc_auc','accuracy','balanced_accuracy','f1'])
        cvres[n]=r['test_roc_auc'].mean()
        print('%-20s AUC %.3f+-%.3f | Acc %.3f+-%.3f | BalAcc %.3f | F1 %.3f'%(n,r['test_roc_auc'].mean(),r['test_roc_auc'].std(),r['test_accuracy'].mean(),r['test_accuracy'].std(),r['test_balanced_accuracy'].mean(),r['test_f1'].mean()))
    M=models(cols)
    gs=GridSearchCV(M['LogReg L2'],{'m__C':[0.01,0.03,0.1,0.3,1]},cv=cv,scoring='roc_auc').fit(Xtr,ytr)
    gh=GridSearchCV(M['HistGradBoost'],{'m__max_depth':[2,3],'m__learning_rate':[0.03,0.05],'m__max_iter':[100,200]},cv=cv,scoring='roc_auc').fit(Xtr,ytr)
    print('tuned LogReg',gs.best_params_,'CV AUC %.3f'%gs.best_score_)
    print('tuned HistGB',gh.best_params_,'CV AUC %.3f'%gh.best_score_)
    cands={'LogReg':(gs.best_score_,gs.best_estimator_),'HistGB':(gh.best_score_,gh.best_estimator_)}
    best=max(cands,key=lambda k:cands[k][0]); final=cands[best][1]
    print('Selected (by CV AUC on train):',best)
    oof=cross_val_predict(final,Xtr,ytr,cv=cv,method='predict_proba')[:,1]
    ths=np.linspace(.2,.8,61); thr=ths[np.argmax([balanced_accuracy_score(ytr,oof>=t) for t in ths])]
    print('decision threshold from train OOF (max balanced acc): %.2f'%thr)
    final.fit(Xtr,ytr); p=final.predict_proba(Xte)[:,1]; pred=(p>=thr).astype(int)
    print('--- HOLDOUT TEST (n=%d), model=%s ---'%(len(yte),best))
    print('AUC %.3f | Accuracy %.3f | BalAcc %.3f | F1 %.3f | Brier %.3f'%(roc_auc_score(yte,p),accuracy_score(yte,pred),balanced_accuracy_score(yte,pred),f1_score(yte,pred),brier_score_loss(yte,p)))
    print('majority-class accuracy on test: %.3f'%max(yte.mean(),1-yte.mean()))
    tn,fp,fn,tp=confusion_matrix(yte,pred).ravel(); print('confusion TN %d FP %d FN %d TP %d | precision %.3f recall %.3f'%(tn,fp,fn,tp,tp/(tp+fp),tp/(tp+fn)))
    rng=np.random.RandomState(RS); yv=yte.values; aucs=[]
    for _ in range(2000):
        i=rng.randint(0,len(yv),len(yv))
        if yv[i].min()!=yv[i].max(): aucs.append(roc_auc_score(yv[i],p[i]))
    print('Test AUC 95%% bootstrap CI: [%.3f, %.3f]'%tuple(np.percentile(aucs,[2.5,97.5])))
    for n in ['LogReg','HistGB']:
        e=cands[n][1]
        if n!=best: e.fit(Xtr,ytr)
        print('  (ref) %-8s test AUC %.3f'%(n,roc_auc_score(yte,e.predict_proba(Xte)[:,1])))
    print('--- permutation importance on TEST for %s (AUC drop, 30 repeats) ---'%best)
    pi=permutation_importance(final,Xte,yte,scoring='roc_auc',n_repeats=30,random_state=RS)
    imp=pd.DataFrame({'feat':Xte.columns,'mean':pi.importances_mean,'sd':pi.importances_std}).sort_values('mean',ascending=False)
    print(imp.head(12).to_string(index=False,float_format=lambda v:'%.4f'%v))
    other='HistGB' if best=='LogReg' else 'LogReg'
    oe=cands[other][1].fit(Xtr,ytr)
    pi2=permutation_importance(oe,Xte,yte,scoring='roc_auc',n_repeats=30,random_state=RS)
    print('--- permutation importance for %s (test AUC %.3f) ---'%(other,roc_auc_score(yte,oe.predict_proba(Xte)[:,1])))
    print(pd.DataFrame({'feat':Xte.columns,'mean':pi2.importances_mean}).sort_values('mean',ascending=False).head(8).to_string(index=False,float_format=lambda v:'%.4f'%v))
    lr=cands['LogReg'][1].fit(Xtr,ytr)
    co=pd.Series(lr.named_steps['m'].coef_[0],index=lr.named_steps['p'].get_feature_names_out()).sort_values()
    print('--- LogReg standardised coefficients (+ = more likely Attrition=Yes) ---')
    print(pd.concat([co.head(8),co.tail(8)]).round(3).to_string())
    return best,roc_auc_score(yte,p)

allcols=list(X.columns)
run('MAIN MODEL: without the two tautological experience columns',[c for c in allcols if c not in LEAK])
run('REFERENCE ONLY: with all columns (includes the leaky experience columns)',allcols)
