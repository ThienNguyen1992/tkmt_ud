import pandas as pd, numpy as np
df=pd.read_csv('saudi_attrition_raw.csv')
df.columns=[c.strip() for c in df.columns]
for c in df.select_dtypes(exclude='number').columns:
    df[c]=df[c].str.strip().str.replace(r'\s+',' ',regex=True)
print(df.duplicated(subset=df.columns.drop('ID')).sum(),'dups excl ID')
print(df.ID.is_monotonic_increasing, df.ID.min(), df.ID.max())
df['y']=(df.Attrition=='Yes').astype(int)
print(df.groupby(pd.qcut(df.ID,5))['y'].mean())
for c in df.columns.drop(['ID','Attrition','y','JobTitle','Department']):
    print('\n',c); print(df.groupby(c)['y'].agg(['mean','count']).round(3))
print(pd.crosstab(df.Years_Experience, df.Years_experience_lastorganization))
print(df.Department.value_counts().head(30)); print(df.JobTitle.nunique())
