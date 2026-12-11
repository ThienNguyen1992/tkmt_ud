import pandas as pd
df=pd.read_csv('saudi_attrition_raw.csv'); df.columns=[c.strip() for c in df.columns]
for c in ['Attrition','Years_Experience','Years_experience_lastorganization']: df[c]=df[c].str.strip()
o=['Less than 5 years','From 5 to 10 years','From 11 to 15 years','From 16 to 20 years','From 21 to 25 years','From 26 to 30 years','From 31 to 35 years']
a=df.Years_Experience.map(o.index); b=df.Years_experience_lastorganization.map(o.index)
df['y']=(df.Attrition=='Yes').astype(int)
df['gap']=a-b
print(pd.crosstab(a,b,margins=True))
print(df.groupby('gap').y.agg(['mean','count']))
print(df.groupby([a.rename('exp'),b.rename('last')]).y.agg(['mean','count']))
print('last>exp:',(b>a).sum())
