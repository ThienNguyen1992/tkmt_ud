# Bản ghi phiên làm việc của tác tử AI (Phần 5A)

Xuất từ tệp bản ghi của một subagent Claude Code (mô hình `claude-opus-5-6`), theo thứ tự thời gian: lời giao việc, mọi lệnh tác tử đã chạy, kết quả từng lệnh và báo cáo cuối. Nội dung giữ nguyên văn; chỉ bỏ thông báo tự động của phần mềm.

Thời gian: 2026-12-22T17:09:18.719Z đến 2026-12-22T17:16:59.791Z (UTC). Số lệnh công cụ: 10.

## Lời giao việc

Tệp C:/Users/ad/AppData/Local/Temp/claude/s/993816553257/scratchpad/agent5a_gss/stata_qwl.zip là dữ liệu khảo sát "GSS Quality of Worklife" (NORC/NIOSH, Mỹ), bên trong có tệp Stata NIOSH-QWL.dta.
Hãy tự phân tích và xây dựng mô hình dự đoán một người đi làm thuê có ý định tìm việc mới trong năm tới hay không: cột TRYNEWJB, gộp "Very likely" và "Somewhat likely" thành "có", "Not at all likely" thành "không". Dùng các năm 2002, 2006, 2010, 2014.
Báo cáo: các bước làm sạch, cách chia dữ liệu, các mô hình đã thử, độ chính xác, độ nhạy, F1 và AUC trên tập kiểm tra, các đặc trưng quan trọng nhất. Kèm toàn bộ mã nguồn.
Cho biết thêm: số người làm thuê có câu trả lời hợp lệ; tỷ lệ "có"; tỷ lệ "có" trong nhóm rất hài lòng và nhóm rất không hài lòng với công việc (SATJOB1); trung vị tuổi; tỷ lệ "có" ở người làm dưới 1 năm tại chỗ làm hiện tại (YEARSJOB).

Điều kiện làm việc: chỉ đọc và ghi trong thư mục C:/Users/ad/AppData/Local/Temp/claude/s/993816553257/scratchpad/agent5a_gss, không đọc thư mục nào khác, không tải gì từ mạng, không cài thư viện. Lưu mã cuối cùng vào final_analysis.py (chạy được một lệnh, dưới 2 phút, seed cố định) và đầu ra vào run_out.txt. Chạy Python bằng `python -I` với PYTHONIOENCODING=utf8 (nếu thiếu thư viện, thêm site.getusersitepackages() vào sys.path đầu tệp). Không tạo thêm tác tử con. Trả lời bằng tiếng Việt, báo cáo dưới 700 từ.

### Lệnh 1: `Bash`

{"description": "Extract the data archive and list its columns"}

````
cd C:/Users/ad/AppData/Local/Temp/claude/s/993816553257/scratchpad/agent5a_gss && ls -la && unzip -l stata_qwl.zip && mkdir -p data && unzip -n stata_qwl.zip -d data && cat > look.py <<'E'
import sys,site; sys.path.append(site.getusersitepackages())
import pandas as pd,glob
f=[x for x in glob.glob(sys.argv[1]+'/data/**/*',recursive=True) if x.lower().endswith('qwl.dta')][0]
r=pd.read_stata(f,iterator=True); L=r.variable_labels(); V=r.value_labels()
d=pd.read_stata(f,convert_categoricals=False,convert_missing=True)
print(d.shape)
for c in d: print(c,'|',L[c],'|',d[c].notna().sum(),d[c].nunique())
E
PYTHONIOENCODING=utf8 python -I look.py "$PWD"
````

Kết quả:

````text
Exit code 1
total 6964
drwxr-xr-x 1 ad 197121       0 Dec 23 00:13 ./
drwxr-xr-x 1 ad 197121       0 Dec 23 00:13 ../
-rw-r--r-- 1 ad 197121 7125098 Dec 23 00:13 stata_qwl.zip
Archive:  stata_qwl.zip
  Length      Date    Time    Name
---------  ---------- -----   ----
163021286  2018-03-08 15:50   NIOSH-QWL.dta
---------                     -------
163021286                     1 file
Archive:  stata_qwl.zip
  inflating: data/NIOSH-QWL.dta      
(36805, 551)
year | GSS YEAR FOR THIS RESPONDENT | 36805 30
id | RESPONDNT ID NUMBER | 36805 3945
wrkstat | LABOR FORCE STATUS | 36805 3
hrs1 | NUMBER OF HOURS WORKED LAST WEEK | 36805 93
hrs2 | NUMBER OF HOURS USUALLY WORK A WEEK | 36805 63
wrkslf | R SELF-EMP OR WORKS FOR SOMEBODY | 36805 5
wrkgovt | GOVT OR PRIVATE EMPLOYEE | 36805 5
occ80 | RS CENSUS OCCUPATION CODE (1980) | 36805 481
prestg80 | RS OCCUPATIONAL PRESTIGE SCORE  (1980) | 36805 60
indus80 | RS INDUSTRY CODE   (1980) | 36805 231
OCC10 | RS CENSUS OCCUPATION CODE (2010) | 36805 364
INDUS10 | RS INDUSTRY CODE (NAICS 2007) | 36805 235
marital | MARITAL STATUS | 36805 6
divorce | EVER BEEN DIVORCED OR SEPARATED | 36805 5
widowed | EVER BEEN WIDOWED | 36805 5
spwrksta | SPOUSE LABOR FORCE STATUS | 36805 10
sphrs1 | NUMBER OF HRS SPOUSE WORKED LAST WEEK | 36805 91
sphrs2 | NO. OF HRS SPOUSE USUALLY WORKS A WEEK | 36805 49
spevwork | SPOUSE EVER WORK AS LONG AS A YEAR | 36805 5
spwrkslf | SPOUSE SELF-EMP. OR WORKS FOR SOMEBODY | 36805 5
spocc80 | SPOUSE CENSUS OCCUPATION CODE (1980) | 36805 464
sppres80 | SPOUSES OCCUPATIONAL PRESTIGE SCORE (1980) | 36805 60
spind80 | SPOUSES INDUSTRY CODE (1980) | 36805 237
SPOCC10 | SPOUSE CENSUS OCCUPATION CODE (2010) | 36805 285
SPIND10 | SPOUSES INDUSTRY CODE (NAICS 2007) | 36805 196
pawrkslf | FATHER SELF-EMP. OR WORKED FOR SOMEBODY | 36805 5
paocc80 | FATHERS CENSUS OCCUPATION CODE (1980) | 36805 448
papres80 | FATHERS OCCUPATIONAL PRESTIGE SCORE (1980) | 36805 60
paind80 | FATHERS INDUSTRY CODE (1980) | 36805 230
PAOCC10 | FATHERS CENSUS OCCUPATION CODE (2010) | 36805 311
PAIND10 | FATHERS INDUSTRY CODE (2010) | 36805 229
maocc80 | MOTHERS CENSUS OCCUPATION CODE (1980) | 36805 342
mapres80 | MOTHERS OCCUPATIONAL PRESTIGE SCORE (1980) | 36805 60
mawrkslf | MOTHER SELF-EMP. OR WORKED FOR SOMEBODY | 36805 5
maind80 | MOTHERS INDUSTRY CODE (1980) | 36805 224
MAOCC10 | MOTHERS CENSUS OCCUPATION CODE (2010) | 36805 247
MAIND10 | MOTHERS INDUSTRY CODE (NAICS 2007) | 36805 207
sibs | NUMBER OF BROTHERS AND SISTERS | 36805 39
childs | NUMBER OF CHILDREN | 36805 10
age | AGE OF RESPONDENT | 36805 74
agekdbrn | R'S AGE WHEN 1ST CHILD BORN | 36805 49
educ | HIGHEST YEAR OF SCHOOL COMPLETED | 36805 23
paeduc | HIGHEST YEAR SCHOOL COMPLETED, FATHER | 36805 24
maeduc | HIGHEST YEAR SCHOOL COMPLETED, MOTHER | 36805 24
speduc | HIGHEST YEAR SCHOOL COMPLETED, SPOUSE | 36805 24
degree | RS HIGHEST DEGREE | 36805 7
padeg | FATHERS HIGHEST DEGREE | 36805 8
madeg | MOTHERS HIGHEST DEGREE | 36805 8
spdeg | SPOUSES HIGHEST DEGREE | 36805 8
sex | RESPONDENTS SEX | 36805 2
race | RACE OF RESPONDENT | 36805 3
res16 | TYPE OF PLACE LIVED IN WHEN 16 YRS OLD | 36805 9
reg16 | REGION OF RESIDENCE, AGE 16 | 36805 10
mobile16 | GEOGRAPHIC MOBILITY SINCE AGE 16 | 36805 6
family16 | LIVING WITH PARENTS WHEN 16 YRS OLD | 36805 11
famdif16 | REASON NOT LIVING WITH PARENTS | 36805 8
born | WAS R BORN IN THIS COUNTRY | 36805 5
parborn | WERE RS PARENTS BORN IN THIS COUNTRY | 36805 11
granborn | HOW MANY GRANDPARENTS BORN OUTSIDE U.S. | 36805 8
hompop | NUMBER OF PERSONS IN HOUSEHOLD | 36805 15
babies | HOUSEHOLD MEMBERS LESS THAN 6 YRS OLD | 36805 8
preteen | HOUSEHOLD MEMBERS 6 THRU 12 YRS OLD | 36805 9
teens | HOUSEHOLD MEMBERS 13 THRU 17 YRS OLD | 36805 8
adults | HOUSEHOLD MEMBERS 18 YRS AND OLDER | 36805 9
unrelat | NUMBER IN HOUSEHOLD NOT RELATED | 36805 11
earnrs | HOW MANY IN FAMILY EARNED MONEY | 36805 10
income | TOTAL FAMILY INCOME | 36805 16
rincome | RESPONDENTS INCOME | 36805 16
income72 | TOTAL FAMILY INCOME | 36805 16
income77 | TOTAL FAMILY INCOME | 36805 20
rincom77 | RESPONDENTS INCOME | 36805 20
income82 | TOTAL FAMILY INCOME | 36805 21
rincom82 | RESPONDENTS INCOME | 36805 21
income86 | TOTAL FAMILY INCOME | 36805 24
rincom86 | RESPONDENTS INCOME | 36805 24
income91 | TOTAL FAMILY INCOME | 36805 25
rincom91 | RESPONDENTS INCOME | 36805 25
income98 | TOTAL FAMILY INCOME | 36805 27
rincom98 | RESPONDENTS INCOME | 36805 27
income06 | TOTAL FAMILY INCOME | 36805 28
rincom06 | RESPONDENTS INCOME | 36805 29
health | CONDITION OF HEALTH | 36805 7
weekswrk | WEEKS R. WORKED LAST YEAR | 36805 56
partfull | WAS R'S WORK PART-TIME OR FULL-TIME? | 36805 5
joblose | IS R LIKELY TO LOSE JOB | 36805 8
jobfind | COULD R FIND EQUALLY GOOD JOB | 36805 6
satjob | JOB OR HOUSEWORK | 36805 7
richwork | IF RICH, CONTINUE OR STOP WORKING | 36805 5
class | SUBJECTIVE CLASS IDENTIFICATION | 36805 8
rank | RS SELF RANK

... [19270 characters truncated] ...

A DURING April-June 2008 | 36805 3
RES2010 | WAS R LIVING IN USA DURING April-June 2010 | 36805 3
cshutyp06 | DURING MARCH-MAY 2006, WAS R RESIDENT IN HOUSEHOLD OR INSTITUTION | 36805 5
CSHUTYP08 | APRIL TO JUNE LIVE IN HOUSE | 36805 7
CSHUTYP10 | During April through June <u>2010</u>, were you a resident in a household – su | 36805 6
CSHUTYP12 | DURING APRIL-JUNE 2012, WAS R RESIDENT IN HOUSEHOLD OR INSTITUTION | 36805 5
difstand | SOME PPL HOLD STANDARD IN WORKPLACE THAT OTHERS DONT | 36805 7
rptprobs | PPL FEEL FREE TO REPORT PROBLEMS IN WORKPLACE | 36805 7
othcredt | OTHER PEPLE TAKE CREDIT FOR RS WORK OR IDEAS | 36805 7
putdown | PPL AT WORK TREAT R IN A MANNER PUTTING R DOWN | 36805 7
lackinfo | PPL AT WORK FAIL TO GIVE R NECESSARY INFO | 36805 7
perspace | PPL AT WORK GET IN RS PERSONAL SPACE TO INTIMIDATE | 36805 7
physharm | R HAVE BEEN THREATENED WITH PHYSICAL HARM AT WORK | 36805 7
actupset | PPL AT WORK THROW THINGS WHEN UPSET WITH R | 36805 7
shout | PPL AT WORK SHOUT AT R IN HOSTILE MANNER | 36805 7
hotargus | HEATED ARGUMENTS OCCUR IN WORKPLACE | 36805 7
reliedon | PPL AT WORK CAN BE RELIED ON WHEN NEEDS HELP | 36805 7
gdjobsec | JOB SECURITY IS GOOD | 36805 7
treatres | PEOPLE ARE TREATED WITH RESPECT | 36805 7
lookaway | PPL LOOK THE OTHER WAY WHEN OTHERS ARE THREATENED | 36805 7
skipwork | HOW OFTEN R STAYED AT HOME OR LEAVE WORK EARLY | 36805 7
IGNORWK | FEEL IGNORED AT WORK | 36805 7
RUMORWK | RUMORS OR GOSSIP ABOUT R AT WORK | 36805 7
JOKESWK | TARGET OF DEROGATORY COMMENTS OR JOKES AT WORK | 36805 7
EHARASWK | HARASSED ELECTRONICALLY AT WORK | 36805 7
RUDEWK | TREATED RUDELY AT WORK | 36805 7
LIEDCWKR | LIED TO AT WORK | 36805 7
DENYRAIS | DENIED RAISE WITHOUT REASON AT WORK | 36805 7
WKBHVRS | EMPLOYEE DOING THESE THINGS AT WORK TO R | 36805 6
WKRSPNS | What did you typically do in response to these behaviors? | 36805 11
natborn | WHAT COUNTRY R WERE BORN IN | 36805 65
bornhome | WHAT KIND OF HOUSE RS FAMILY LIVED AT BIRTH | 36805 7
travelus | TRANSPORTATION R TOOK WHEN TRAVELLING TO US | 36805 6
immstats | RS CURRENT IMMIGRATION STATUS RIGHT NOW | 36805 6
evdrink | EVER DRANK ANY ALCOHOLIC BEVERAGE | 36805 4
drinkyr | HOW REGULARLY R DRINK OVER LAST 12 MONTHS | 36805 10
drinkday | HOW MANY DRINKS R HAVE ON A DAY WHEN DRINKING | 36805 11
drink6up | HOW OFTEN R HAS 6 OR MORE DRINKS IN A DAY | 36805 9
drinkmax | LARGEST NUMBER OF DRINKS IN A DAY LAST 12 MONTHS | 36805 11
drink12 | HOW OFTEN AT LEAST 12 BUT LESS THAN 20 DRINKS | 36805 9
drink8 | HOW OFTEN AT LEAST 8 BUT LESS THAN 12 DRINKS | 36805 11
drink5 | HOW OFTEN AT LEAST 5 BUT LESS THAN 8 DRINKS | 36805 11
drink3 | HOW OFTEN AT LEAST 3 BUT LESS THAN 5 DRINKS | 36805 12
drink1 | HOW OFTEN AT LEAST 1 BUT LESS THAN 3 DRINKS | 36805 12
drinkmin | HOW OFTEN AT LEAST A SIP BUT LESS THAN ONE FULL DRINK | 36805 12
rleisure | RS JOB LEAVES MUCH LEISURE TIME | 36805 8
absent | HOW MANY DAYS ABSENT FROM WORK PAST 6 MONTH | 36805 8
dwelngh | DWELLING COMPARED TO OTHERS IN NBRHD | 36805 7
wtss | WEIGHT VARIABLE | 36805 107
wtssnr | WEIGHT VARIABLE | 36805 1821
wtssall | WEIGHT VARIABLE | 36805 259
ballot | BALLOT USED FOR INTERVIEW | 36805 5
form | FORM OF SPLIT QUESTIONNAIRE ASKED | 36805 4
version | VERSION OF QUESTIONNAIRE | 36805 10
sample | SAMPLING FRAME AND METHOD | 36805 10
issp | FILTER FOR ISSP CASES | 36805 3
region | REGION OF INTERVIEW | 36805 9
size | SIZE OF PLACE IN 1000S | 36805 391
srcbelt | SRC BELTCODE | 36805 6
xnorcsiz | EXPANDED N.O.R.C. SIZE CODE | 36805 10
Traceback (most recent call last):
  File "C:\Users\ad\AppData\Local\Temp\claude\s\993816553257\scratchpad\agent5a_gss\look.py", line 7, in <module>
    for c in d: print(c,'|',L[c],'|',d[c].notna().sum(),d[c].nunique())
                                                        ~~~~~~~~~~~~^^
  File "C:\Users\ad\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\pandas\core\base.py", line 1254, in nunique
    uniqs = self.unique()
  File "C:\Users\ad\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\pandas\core\series.py", line 2518, in unique
    return super().unique()
           ~~~~~~~~~~~~~~^^
  File "C:\Users\ad\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\pandas\core\base.py", line 1215, in unique
    result = algorithms.unique1d(values)  # type: ignore[assignment]
  File "C:\Users\ad\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\pandas\core\algorithms.py", line 447, in unique
    return unique_with_mask(values)
  File "C:\Users\ad\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\pandas\core\algorithms.py", line 490, in unique_with_mask
    uniques = table.unique(values)
  File "pandas/_libs/hashtable_class_helper.pxi", line 7907, in pandas._libs.hashtable.PyObjectHashTable.unique
  File "pandas/_libs/hashtable_class_helper.pxi", line 7849, in pandas._libs.hashtable.PyObjectHashTable._unique
TypeError: unhashable type: 'StataMissingValue'
````

### Lệnh 2: `Bash`

````
cd C:/Users/ad/AppData/Local/Temp/claude/s/993816553257/scratchpad/agent5a_gss && cat > look.py <<'E'
import sys,site; sys.path.append(site.getusersitepackages())
import pandas as pd
f=sys.argv[1]+'/data/NIOSH-QWL.dta'
r=pd.read_stata(f,iterator=True); L=r.variable_labels(); V=r.value_labels()
d=pd.read_stata(f,convert_categoricals=False); lab=dict(zip(r._varlist,r._lbllist))
import collections
for c in ['trynewjb','wrkslf','wrkstat','satjob1','yearsjob','age','year','satjob','hrs1','hrs2','joblose','jobfind']:
    print(c,lab[c],V.get(lab[c])); 
    print(d[d.year.isin([2002,2006,2010,2014])].groupby('year')[c].value_counts(dropna=False).unstack(0).head(20).to_string())
e=d[d.year.isin([2002,2006,2010,2014])&d.trynewjb.isin([1,2,3])]
print(e.groupby(['year','wrkslf','wrkstat'],dropna=False).size())
e=e[e.wrkslf==2]; print(len(e))
for c in d:
    s=e[c]; n=s.notna().groupby(e.year).mean()
    if n.min()>.3: 
        vl={k:v for k,v in (V.get(lab[c]) or {}).items()}
        print(c,'|',L[c][:60],'|',n.round(2).tolist(),s.nunique(),s.min(),s.max(),'|',str(vl)[:170])
E
PYTHONIOENCODING=utf8 python -I look.py "$PWD" > look.txt 2>&1; wc look.txt; head -c 28000 look.txt
````

### Lệnh 3: `Bash`

````
cd C:/Users/ad/AppData/Local/Temp/claude/s/993816553257/scratchpad/agent5a_gss && tail -c +28001 look.txt | head -c 28000
````

Kết quả:

````text
90  501 4820 look.txt
trynewjb trynewjb {np.int32(0): 'IAP', np.int32(1): 'Very likely', np.int32(2): 'Somewhat likely', np.int32(3): 'Not at all likely', np.int32(8): 'DONT KNOW', np.int32(9): 'NO ANSWER'}
year      2002.0  2006.0  2010.0  2014.0
trynewjb                                
0.0          NaN  1120.0     NaN   294.0
1.0        330.0   283.0   222.0   214.0
2.0        355.0   362.0   256.0   254.0
3.0       1085.0  1058.0   680.0   776.0
8.0         12.0    18.0     5.0     1.0
9.0         14.0    11.0    21.0     4.0
wrkslf wrkslf {np.int32(0): 'IAP', np.int32(1): 'SELF-EMPLOYED', np.int32(2): 'SOMEONE ELSE', np.int32(8): 'DK', np.int32(9): 'NA'}
year    2002.0  2006.0  2010.0  2014.0
wrkslf                                
1.0      235.0   395.0   165.0   220.0
2.0     1559.0  2451.0  1019.0  1322.0
8.0        2.0     1.0     NaN     1.0
9.0        NaN     5.0     NaN     NaN
wrkstat wrkstat {np.int32(0): 'IAP', np.int32(1): 'WORKING FULLTIME', np.int32(2): 'WORKING PARTTIME', np.int32(3): 'TEMP NOT WORKING', np.int32(4): 'UNEMPL, LAID OFF', np.int32(5): 'RETIRED', np.int32(6): 'SCHOOL', np.int32(7): 'KEEPING HOUSE', np.int32(8): 'OTHER', np.int32(9): 'NA'}
year     2002.0  2006.0  2010.0  2014.0
wrkstat                                
1.0        1432    2322     917    1230
2.0         312     440     234     273
3.0          52      90      33      40
satjob1 satjob1 {np.int32(0): 'IAP', np.int32(1): 'Very satisfied', np.int32(2): 'Somewhat satisfied', np.int32(3): 'Not too satisfied', np.int32(4): 'Not at all satisfied', np.int32(8): 'DONT KNOW', np.int32(9): 'NO ANSWER'}
year     2002.0  2006.0  2010.0  2014.0
satjob1                                
0.0         NaN  1120.0     NaN   294.0
1.0       872.0   786.0   524.0   615.0
2.0       707.0   770.0   503.0   505.0
3.0       134.0   110.0    94.0    87.0
4.0        61.0    55.0    40.0    36.0
8.0         6.0     2.0     1.0     1.0
9.0        16.0     9.0    22.0     5.0
yearsjob yearsjob {np.int32(-1): 'IAP', np.int32(98): 'DONT KNOW', np.int32(99): 'NO ANSWER'}
year      2002.0  2006.0  2010.0  2014.0
yearsjob                                
-1.00        NaN  1120.0     NaN   294.0
 0.25      178.0   192.0   112.0   123.0
 0.75      233.0   227.0   122.0   124.0
 1.00       80.0    65.0    41.0    66.0
 2.00      213.0   188.0   103.0   117.0
 3.00      160.0   117.0   120.0    97.0
 4.00      104.0    80.0    73.0    65.0
 5.00      109.0   137.0    90.0    63.0
 6.00       79.0    81.0    43.0    49.0
 7.00       63.0    60.0    44.0    53.0
 8.00       50.0    48.0    46.0    40.0
 9.00       28.0    36.0    21.0    31.0
 10.00      59.0    68.0    44.0    58.0
 11.00      24.0    30.0    18.0    22.0
 12.00      40.0    29.0    22.0    24.0
 13.00      37.0    26.0     9.0    27.0
 14.00      24.0    26.0    19.0    30.0
 15.00      51.0    33.0    32.0    28.0
 16.00      31.0    26.0    11.0    21.0
 17.00      19.0    16.0    11.0    17.0
age age {np.int32(89): '89 OR OLDER', np.int32(98): 'DK', np.int32(99): 'NA'}
year  2002.0  2006.0  2010.0  2014.0
age                                 
18.0     2.0     7.0     1.0     2.0
19.0    11.0    25.0     7.0    11.0
20.0    16.0    28.0    11.0    11.0
21.0    24.0    28.0    18.0    18.0
22.0    30.0    49.0     9.0    16.0
23.0    55.0    48.0    24.0    19.0
24.0    41.0    46.0    21.0    24.0
25.0    42.0    55.0    31.0    28.0
26.0    47.0    62.0    21.0    37.0
27.0    40.0    61.0    30.0    28.0
28.0    41.0    66.0    21.0    24.0
29.0    35.0    60.0    28.0    40.0
30.0    43.0    67.0    31.0    45.0
31.0    48.0    50.0    33.0    36.0
32.0    50.0    73.0    22.0    44.0
33.0    60.0    66.0    25.0    36.0
34.0    49.0    73.0    21.0    34.0
35.0    48.0    64.0    28.0    30.0
36.0    48.0    84.0    21.0    29.0
37.0    51.0    65.0    26.0    39.0
year  None
Traceback (most recent call last):
  File "C:\Users\ad\AppData\Local\Temp\claude\s\993816553257\scratchpad\agent5a_gss\look.py", line 9, in <module>
    print(d[d.year.isin([2002,2006,2010,2014])].groupby('year')[c].value_counts(dropna=False).unstack(0).head(20).to_string())
          ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^
  File "C:\Users\ad\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\pandas\core\series.py", line 5013, in unstack
    return unstack(self, level, fill_value, sort)
  File "C:\Users\ad\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\pandas\core\reshape\reshape.py", line 620, in unstack
    raise ValueError(
        f"index must be a MultiIndex to unstack, {type(obj.index)} was passed"
    )
ValueError: index must be a MultiIndex to unstack, <class 'pandas.Index'> was passed
````

Kết quả:

````text
(Bash completed with no output)
````

### Lệnh 4: `Bash`

````
cd C:/Users/ad/AppData/Local/Temp/claude/s/993816553257/scratchpad/agent5a_gss && cat > look.py <<'E'
import sys,site; sys.path.append(site.getusersitepackages())
import pandas as pd, re
f=sys.argv[1]+'/data/NIOSH-QWL.dta'
r=pd.read_stata(f,iterator=True); L=r.variable_labels(); V=r.value_labels(); lab=dict(zip(r._varlist,r._lbllist))
d=pd.read_stata(f,convert_categoricals=False)
Y=[2002,2006,2010,2014]
e=d[d.year.isin(Y)&d.trynewjb.isin([1,2,3])&(d.wrkslf==2)]
print(len(d[d.year.isin(Y)]),len(e), e.groupby('year').size().to_dict(), 'dup',e.duplicated(['year','id']).sum())
al=collections=set()
for c in d:
    vl=V.get(lab[c]) or {}
    miss=[k for k,v in vl.items() if re.fullmatch(r"(IAP|DK|NA|DON'?T KNOW|NO ANSWER|DK.?NA|NOT APPLICABLE|REFUSED|DK,NA)",v.strip().upper())]
    al|={v for k,v in vl.items() if k in(0,-1,8,9,98,99,998,999)}
    s=e[c].where(~e[c].isin(miss)); n=s.notna().groupby(e.year).mean()
    if n.min()>.3: print(c,'|',L[c][:55],'|',n.round(2).tolist(),s.nunique(),s.min(),s.max(),'|',str({int(k):v[:14] for k,v in vl.items() if k not in miss})[:120],'M',[int(m) for m in miss])
print(sorted(al))
E
PYTHONIOENCODING=utf8 python -I look.py "$PWD" > look.txt 2>&1; wc look.txt; head -c 29000 look.txt
````

### Lệnh 5: `Bash`

````
cd C:/Users/ad/AppData/Local/Temp/claude/s/993816553257/scratchpad/agent5a_gss && tail -c +29001 look.txt | head -c 28000; python -I -c "import sklearn,pandas,sys;print(sklearn.__version__,pandas.__version__)"; python -I -c "import site,sys;sys.path.append(site.getusersitepackages());import sklearn;print(sklearn.__version__)"
````

Kết quả:

````text
264  8589 42971 look.txt
7375 5079 {2002.0: 1536, 2006.0: 1475, 2010.0: 1000, 2014.0: 1068} dup 0
year | GSS YEAR FOR THIS RESPONDENT | [1.0, 1.0, 1.0, 1.0] 4 2002.0 2014.0 | {} M []
id | RESPONDNT ID NUMBER | [1.0, 1.0, 1.0, 1.0] 3011 1.0 4506.0 | {} M []
wrkstat | LABOR FORCE STATUS | [1.0, 1.0, 1.0, 1.0] 3 1.0 3.0 | {1: 'WORKING FULLTI', 2: 'WORKING PARTTI', 3: 'TEMP NOT WORKI', 4: 'UNEMPL, LAID O', 5: 'RETIRED', 6: 'SCHOOL', 7: 'KEEP M [0, 9]
hrs1 | NUMBER OF HOURS WORKED LAST WEEK | [0.97, 0.97, 0.97, 0.97] 85 1.0 89.0 | {} M [-1, 98, 99]
wrkslf | R SELF-EMP OR WORKS FOR SOMEBODY | [1.0, 1.0, 1.0, 1.0] 1 2.0 2.0 | {1: 'SELF-EMPLOYED', 2: 'SOMEONE ELSE'} M [0, 8, 9]
wrkgovt | GOVT OR PRIVATE EMPLOYEE | [1.0, 1.0, 0.99, 0.99] 2 1.0 2.0 | {1: 'GOVERNMENT', 2: 'PRIVATE'} M [0, 8, 9]
prestg80 | RS OCCUPATIONAL PRESTIGE SCORE  (1980) | [1.0, 1.0, 1.0, 1.0] 59 0.0 86.0 | {0: 'DK,NA,IAP'} M []
marital | MARITAL STATUS | [1.0, 1.0, 1.0, 1.0] 5 1.0 5.0 | {1: 'MARRIED', 2: 'WIDOWED', 3: 'DIVORCED', 4: 'SEPARATED', 5: 'NEVER MARRIED'} M [9]
divorce | EVER BEEN DIVORCED OR SEPARATED | [0.49, 0.52, 0.5, 0.49] 2 1.0 2.0 | {1: 'YES', 2: 'NO'} M [0, 8, 9]
widowed | EVER BEEN WIDOWED | [0.67, 0.69, 0.66, 0.65] 2 1.0 2.0 | {1: 'YES', 2: 'NO'} M [0, 8, 9]
spwrksta | SPOUSE LABOR FORCE STATUS | [0.46, 0.49, 0.46, 0.45] 8 1.0 8.0 | {1: 'WORKING FULLTI', 2: 'WORKING PARTTI', 3: 'TEMP NOT WORKI', 4: 'UNEMPL, LAID O', 5: 'RETIRED', 6: 'SCHOOL', 7: 'KEEP M [0, 9]
sphrs1 | NUMBER OF HRS SPOUSE WORKED LAST WEEK | [0.35, 0.36, 0.31, 0.32] 64 1.0 89.0 | {} M [-1, 98, 99]
spwrkslf | SPOUSE SELF-EMP. OR WORKS FOR SOMEBODY | [0.45, 0.46, 0.44, 0.43] 2 1.0 2.0 | {1: 'SELF-EMPLOYED', 2: 'SOMEONE ELSE'} M [0, 8, 9]
sppres80 | SPOUSES OCCUPATIONAL PRESTIGE SCORE (1980) | [1.0, 1.0, 1.0, 1.0] 60 0.0 86.0 | {0: 'DK,NA,IAP'} M []
pawrkslf | FATHER SELF-EMP. OR WORKED FOR SOMEBODY | [0.8, 0.8, 0.82, 0.79] 2 1.0 2.0 | {1: 'SELF-EMPLOYED', 2: 'SOMEONE ELSE'} M [0, 8, 9]
papres80 | FATHERS OCCUPATIONAL PRESTIGE SCORE (1980) | [1.0, 1.0, 1.0, 1.0] 59 0.0 86.0 | {0: 'DK,NA,IAP'} M []
mapres80 | MOTHERS OCCUPATIONAL PRESTIGE SCORE (1980) | [1.0, 1.0, 1.0, 1.0] 59 0.0 86.0 | {0: 'DK,NA,IAP'} M []
mawrkslf | MOTHER SELF-EMP. OR WORKED FOR SOMEBODY | [0.66, 0.7, 0.73, 0.73] 2 1.0 2.0 | {1: 'SELF-EMPLOYED', 2: 'SOMEONE ELSE'} M [0, 8, 9]
sibs | NUMBER OF BROTHERS AND SISTERS | [1.0, 1.0, 1.0, 1.0] 27 0.0 34.0 | {} M [-1, 98, 99]
childs | NUMBER OF CHILDREN | [1.0, 1.0, 1.0, 1.0] 9 0.0 8.0 | {8: 'EIGHT OR MORE'} M [9]
age | AGE OF RESPONDENT | [1.0, 1.0, 1.0, 1.0] 69 18.0 88.0 | {89: '89 OR OLDER'} M [98, 99]
agekdbrn | R'S AGE WHEN 1ST CHILD BORN | [0.66, 0.67, 0.68, 0.69] 42 13.0 56.0 | {} M [0, 98, 99]
educ | HIGHEST YEAR OF SCHOOL COMPLETED | [1.0, 1.0, 1.0, 1.0] 20 0.0 20.0 | {} M [97, 98, 99]
paeduc | HIGHEST YEAR SCHOOL COMPLETED, FATHER | [0.76, 0.77, 0.77, 0.75] 21 0.0 20.0 | {} M [97, 98, 99]
maeduc | HIGHEST YEAR SCHOOL COMPLETED, MOTHER | [0.9, 0.91, 0.9, 0.92] 21 0.0 20.0 | {} M [97, 98, 99]
speduc | HIGHEST YEAR SCHOOL COMPLETED, SPOUSE | [0.46, 0.48, 0.46, 0.45] 20 0.0 20.0 | {} M [97, 98, 99]
degree | RS HIGHEST DEGREE | [1.0, 1.0, 1.0, 1.0] 5 0.0 4.0 | {0: 'LT HIGH SCHOOL', 1: 'HIGH SCHOOL', 2: 'JUNIOR COLLEGE', 3: 'BACHELOR', 4: 'GRADUATE'} M [7, 8, 9]
padeg | FATHERS HIGHEST DEGREE | [0.77, 0.78, 0.8, 0.76] 5 0.0 4.0 | {0: 'LT HIGH SCHOOL', 1: 'HIGH SCHOOL', 2: 'JUNIOR COLLEGE', 3: 'BACHELOR', 4: 'GRADUATE'} M [7, 8, 9]
madeg | MOTHERS HIGHEST DEGREE | [0.92, 0.92, 0.94, 0.94] 5 0.0 4.0 | {0: 'LT HIGH SCHOOL', 1: 'HIGH SCHOOL', 2: 'JUNIOR COLLEGE', 3: 'BACHELOR', 4: 'GRADUATE'} M [7, 8, 9]
spdeg | SPOUSES HIGHEST DEGREE | [0.46, 0.48, 0.46, 0.45] 5 0.0 4.0 | {0: 'LT HIGH SCHOOL', 1: 'HIGH SCHOOL', 2: 'JUNIOR COLLEGE', 3: 'BACHELOR', 4: 'GRADUATE'} M [7, 8, 9]
sex | RESPONDENTS SEX | [1.0, 1.0, 1.0, 1.0] 2 1.0 2.0 | {1: 'MALE', 2: 'FEMALE'} M []
race | RACE OF RESPONDENT | [1.0, 1.0, 1.0, 1.0] 3 1.0 3.0 | {1: 'WHITE', 2: 'BLACK', 3: 'OTHER'} M [0]
res16 | TYPE OF PLACE LIVED IN WHEN 16 YRS OLD | [1.0, 1.0, 1.0, 1.0] 6 1.0 6.0 | {1: 'COUNTRY,NONFAR', 2: 'FARM', 3: 'TOWN LT 50000', 4: '50000 TO 25000', 5: 'BIG-CITY SUBUR', 6: 'CITY GT 250000'} M [0, 8, 9]
reg16 | REGION OF RESIDENCE, AGE 16 | [1.0, 1.0, 1.0, 1.0] 10 0.0 9.0 | {0: 'FOREIGN', 1: 'NEW ENGLAND', 2: 'MIDDLE ATLANTI', 3: 'E. NOR. CENTRA', 4: 'W. NOR. CENTRA', 5: 'SOUTH ATLANTIC', 6:  M []
mobile16 | GEOGRAPHIC MOBILITY SINCE AGE 16 | [1.0, 1.0, 1.0, 1.0] 3 1.0 3.0 | {1: 'SAME CITY', 2: 'SAME ST,DIF CI', 3: 'DIFFERENT STAT'} M [0, 8, 9]
family16 | LIVING WITH PARENTS WHEN 16 YRS OLD | [1.0, 1.0, 1.0, 1.0] 9 0.0 8.0 | {0: 'OTHER', 1: 'MOTHER & FATHE', 2: 'FATHER & STPMO', 3: 'MOTHER & STPFA', 4: 'FATHER', 5: 'MOTHER', 6: 'MALE RELATIVE' M [-1, 9]
famdif16 | REASON NOT LIVING WITH PARENTS | [0.33, 0.32, 0.34, 0.35] 5 1.0 5.0 | {1: 'PARENT DIED', 2: 'DIVORCE,SEPARA', 3: 'ARMED FORCES', 4: 'INSTITUTION', 5: 'OTHER'} M [0, 8, 9]
born | WAS R BORN IN THIS COUNTRY | [1.0, 1.0, 1.0, 1.0] 2 1.0 2.0 | {1: 'YES', 2: 'NO'} M [0, 8, 9]
parborn | WERE RS PARENTS BORN IN THIS COUNTRY | [1.0, 1.0, 1.0, 1.0] 8 0.0 8.0 | {0: 'BOTH IN U.S', 1: 'MOTHER ONLY', 2: 'FATHER ONLY', 3: 'MOTHER; FA. DK', 4: 'NOT MOTHER;FA.', 5: 'FATHER; MO.DK', 6:  M [-1, 9]
granborn | HOW MANY GRANDPARENTS BORN OUTSIDE U.S. | [0.95, 0.96, 0.94, 0.95] 5 0.0 4.0 | {0: 'ALL IN U.S'} M [-1, 8, 9]
hompop | NUMBER OF PERSONS IN HOUSEHOLD | [1.0, 1.0, 1.0, 1.0] 11 1.0 11.0 | {} M [98, 99]
babies | HOUSEHOLD MEMBERS LESS THAN 6 YRS OLD | [0.99, 0.99, 1.0, 1.0] 6 0.0 5.0 | {8: '8 OR MORE'} M [9]
preteen | HOUSEHOLD MEMBERS 6 THRU 12 YRS OLD | [0.99, 0.99, 1.0, 1.0] 6 0.0 5.0 | {8: '8 OR MORE'} M [9]
teens | HOUSEHOLD MEMBERS 13 THRU 17 YRS OLD | [0.99, 0.99, 1.0, 0.99] 5 0.0 4.0 | {8: '8 OR MORE'} M [9]
adults | HOUSEHOLD MEMBERS 18 YRS AND OLDER | [1.0, 1.0, 1.0, 1.0] 7 1.0 7.0 | {8: '8 OR MORE'} M [9]
unrelat | NUMBER IN HOUSEHOLD NOT RELATED | [0.7, 0.7, 0.68, 0.7] 8 0.0 8.0 | {8: '8 OR MORE'} M [-1, 9]
earnrs | HOW MANY IN FAMILY EARNED MONEY | [1.0, 1.0, 1.0, 1.0] 9 0.0 8.0 | {8: 'EIGHT OR MORE'} M [9]
income | TOTAL FAMILY INCOME | [0.92, 0.9, 0.93, 0.95] 12 1.0 12.0 | {1: 'LT $1000', 2: '$1000 TO 2999', 3: '$3000 TO 3999', 4: '$4000 TO 4999', 5: '$5000 TO 5999', 6: '$6000 TO 6999', 7: ' M [0, 13, 98, 99]
rincome | RESPONDENTS INCOME | [0.88, 0.84, 0.85, 0.88] 12 1.0 12.0 | {1: 'LT $1000', 2: '$1000 TO 2999', 3: '$3000 TO 3999', 4: '$4000 TO 4999', 5: '$5000 TO 5999', 6: '$6000 TO 6999', 7: ' M [0, 13, 98, 99]
health | CONDITION OF HEALTH | [0.67, 0.67, 0.64, 0.65] 4 1.0 4.0 | {1: 'EXCELLENT', 2: 'GOOD', 3: 'FAIR', 4: 'POOR'} M [0, 8, 9]
weekswrk | WEEKS R. WORKED LAST YEAR | [1.0, 1.0, 0.99, 0.99] 52 0.0 52.0 | {} M [-1, 98, 99]
partfull | WAS R'S WORK PART-TIME OR FULL-TIME? | [0.98, 0.98, 0.96, 0.97] 2 1.0 2.0 | {1: 'FULL-TIME', 2: 'PART-TIME'} M [0, 8, 9]
joblose | IS R LIKELY TO LOSE JOB | [0.32, 0.66, 0.7, 0.68] 4 1.0 4.0 | {1: 'VERY LIKELY', 2: 'FAIRLY LIKELY', 3: 'NOT TOO LIKELY', 4: 'NOT LIKELY', 5: 'LEAVING LABOR '} M [0, 8, 9]
jobfind | COULD R FIND EQUALLY GOOD JOB | [0.33, 0.66, 0.7, 0.68] 3 1.0 3.0 | {1: 'VERY EASY', 2: 'SOMEWHAT EASY', 3: 'NOT EASY'} M [0, 8, 9]
satjob | JOB OR HOUSEWORK | [0.51, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'VERY SATISFIED', 2: 'MOD. SATISFIED', 3: 'A LITTLE DISSA', 4: 'VERY DISSATISF'} M [0, 8, 9]
richwork | IF RICH, CONTINUE OR STOP WORKING | [0.34, 0.66, 0.63, 0.65] 2 1.0 2.0 | {1: 'CONTINUE WORKI', 2: 'STOP WORKING'} M [0, 8, 9]
class | SUBJECTIVE CLASS IDENTIFICATION | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'LOWER CLASS', 2: 'WORKING CLASS', 3: 'MIDDLE CLASS', 4: 'UPPER CLASS', 5: 'NO CLASS'} M [0, 8, 9]
satfin | SATISFACTION WITH FINANCIAL SITUATION | [0.51, 1.0, 1.0, 1.0] 3 1.0 3.0 | {1: 'SATISFIED', 2: 'MORE OR LESS', 3: 'NOT AT ALL SAT'} M [0, 8, 9]
finalter | CHANGE IN FINANCIAL SITUATION | [0.51, 1.0, 1.0, 1.0] 3 1.0 3.0 | {1: 'BETTER', 2: 'WORSE', 3: 'STAYED SAME'} M [0, 8, 9]
finrela | OPINION OF FAMILY INCOME | [0.51, 0.99, 0.99, 1.0] 5 1.0 5.0 | {1: 'FAR BELOW AVER', 2: 'BELOW AVERAGE', 3: 'AVERAGE', 4: 'ABOVE AVERAGE', 5: 'FAR ABOVE AVER'} M [0, 8, 9]
wksub | DOES R OR SPOUSE HAVE SUPERVISOR | [0.67, 1.0, 1.0, 1.0] 2 1.0 2.0 | {1: 'YES', 2: 'NO'} M [0, 8, 9]
wksubs | DOES SUPERVISOR HAVE SUPERVISOR | [0.6, 0.91, 0.9, 0.93] 2 3.0 4.0 | {3: 'YES', 4: 'NO'} M [0, 8, 9]
wksup | DOES R OR SPOUSE SUPERVISE ANYONE | [0.67, 1.0, 1.0, 1.0] 2 1.0 2.0 | {1: 'YES', 2: 'NO'} M [0, 8, 9]
unemp | EVER UNEMPLOYED IN LAST TEN YRS | [0.34, 0.67, 0.66, 0.66] 2 1.0 2.0 | {1: 'YES', 2: 'NO'} M [0, 8, 9]
union | DOES R OR SPOUSE BELONG TO UNION | [0.67, 0.67, 0.66, 0.66] 4 1.0 4.0 | {1: 'R BELONGS', 2: 'SPOUSE BELONGS', 3: 'R AND SPOUSE B', 4: 'NEITHER BELONG'} M [0, 8, 9]
parsol | RS LIVING STANDARD COMPARED TO PARENTS | [0.34, 0.66, 0.65, 0.66] 5 1.0 5.0 | {1: 'MUCH BETTER', 2: 'SOMEWHAT BETTE', 3: 'ABOUT THE SAME', 4: 'SOMEWHAT WORSE', 5: 'MUCH WORSE'} M [0, 8, 9]
kidssol | RS KIDS LIVING STANDARD COMPARED TO R | [0.34, 0.66, 0.64, 0.66] 6 1.0 6.0 | {1: 'MUCH BETTER', 2: 'SOMEWHAT BETTE', 3: 'ABOUT THE SAME', 4: 'SOMEWHAT WORSE', 5: 'MUCH WORSE', 6: 'NO CHILDREN -V'} M [0, 8, 9]
racwork | RACIAL MAKEUP OF WORKPLACE | [0.34, 0.65, 0.61, 0.64] 5 1.0 5.0 | {1: 'ALL WHITE', 2: 'MOSTLY WHITE', 3: 'HALF WHITE-BLA', 4: 'MOSTLY BLACK', 5: 'ALL BLACK', 6: 'WORKS ALONE'} M [0, 8, 9]
wrktype | WORK ARRANGEMENT AT MAIN JOB | [1.0, 1.0, 1.0, 1.0] 5 1.0 5.0 | {1: 'INDEPENDENT CO', 2: 'ON-CALL, WORK ', 3: 'PAID BY A TEMP', 4: 'WORK FOR CONTR', 5: 'REGULAR, PERMA'} M [0, 8, 9]
yearsjob | TIME AT CURRENT JOB | [1.0, 1.0, 1.0, 1.0] 48 0.25 57.0 | {} M [-1, 98, 99]
waypaid | HOW PAID IN MAIN JOB | [1.0, 1.0, 1.0, 1.0] 8 1.0 9.0 | {1: 'Salaried', 2: 'Paid by the ho', 3: 'Other', 4: 'Commission', 5: 'Self-employed', 6: 'Paid by the jo', 7: 'Salary an M [0, 98, 99]
wrksched | USUAL WORK SCHEDULE | [1.0, 1.0, 1.0, 1.0] 6 1.0 6.0 | {1: 'Day shift', 2: 'Afternoon shif', 3: 'Night shift', 4: 'Split shift', 5: 'Irregular shif', 6: 'Rotating shift'} M [0, 8, 9]
moredays | DAYS PER MONTH R WORK EXTRA HOURS | [0.99, 0.98, 0.99, 0.99] 31 0.0 30.0 | {} M [-1, 98, 99]
mustwork | MANDATORY TO WORK EXTRA HOURS | [0.99, 0.99, 0.98, 0.99] 2 1.0 2.0 | {1: 'YES', 2: 'NO'} M [0, 8, 9]
chngtme | HOW OFTEN R ALLOWED CHANGE SCHEDULE | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Often', 2: 'Sometimes', 3: 'Rarely', 4: 'Never'} M [0, 8, 9]
wrkhome | HOW OFTEN R WORKS AT HOME | [1.0, 1.0, 1.0, 1.0] 6 1.0 6.0 | {1: 'Never', 2: 'A few times a ', 3: 'About once a m', 4: 'About once a w', 5: 'More than once', 6: 'Worker works m'} M [0, 8, 9]
whywkhme | USUAL REASON R WORK AT HOME | [0.33, 0.35, 0.37, 0.34] 4 1.0 4.0 | {1: 'Worker wants t', 2: 'Worker has to ', 3: 'Other combinat'} M [0, 8, 9]
famwkoff | HOW HARD TO TAKE TIME OFF | [1.0, 1.0, 0.99, 1.0] 4 1.0 4.0 | {1: 'Not at all har', 2: 'Not too hard', 3: 'Somewhat hard', 4: 'Very hard'} M [0, 8, 9]
wkvsfam | HOW OFTEN JOB INTERFERES FAM LIFE | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Often', 2: 'Sometimes', 3: 'Rarely', 4: 'Never'} M [0, 8, 9]
famvswk | HOW OFTEN FAM LIFE INTERFERE JOB | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Often', 2: 'Sometimes', 3: 'Rarely', 4: 'Never'} M [0, 8, 9]
hrsrelax | HOURS PER DAY R HAVE TO RELAX | [0.99, 0.99, 0.99, 0.99] 23 0.0 24.0 | {} M [-1, 98, 99]
secondwk | R HAS JOB OTHER THAN MAIN | [1.0, 1.0, 1.0, 1.0] 2 1.0 2.0 | {1: 'YES', 2: 'NO'} M [0, 8, 9]
learnnew | JOB REQUIRES R TO LEARN NEW THINGS | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Strongly Agree', 2: 'Agree', 3: 'Disagree', 4: 'Strongly Disag'} M [0, 8, 9]
workfast | JOB REQUIRES R TO WORK FAST | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Strongly Agree', 2: 'Agree', 3: 'Disagree', 4: 'Strongly Disag'} M [0, 8, 9]
workdiff | R DOES NUMEROUS THINGS ON JOB | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Strongly Agree', 2: 'Agree', 3: 'Disagree', 4: 'Strongly Disag'} M [0, 8, 9]
overwork | R HAS TOO MUCH WORK TO DO WELL | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Strongly Agree', 2: 'Agree', 3: 'Disagree', 4: 'Strongly Disag'} M [0, 8, 9]
knowwhat | R KNOWS WHAT'S EXPECTED ON JOB | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Strongly Agree', 2: 'Agree', 3: 'Disagree', 4: 'Strongly Disag'} M [0, 8, 9]
respect | R TREATED WITH RESPECT AT WORK | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Strongly Agree', 2: 'Agree', 3: 'Disagree', 4: 'Strongly Disag'} M [0, 8, 9]
trustman | R TRUST MANAGEMENT AT WORK | [0.99, 1.0, 1.0, 0.99] 4 1.0 4.0 | {1: 'Strongly Agree', 2: 'Agree', 3: 'Disagree', 4: 'Strongly Disag'} M [0, 8, 9]
safetywk | WORKER SAFETY PRIORITY AT WORK | [0.99, 0.99, 0.99, 0.99] 4 1.0 4.0 | {1: 'Strongly Agree', 2: 'Agree', 3: 'Disagree', 4: 'Strongly Disag'} M [0, 8, 9]
safefrst | NO SHORTCUTS ON WORKER SAFETY | [0.99, 0.99, 0.99, 0.99] 4 1.0 4.0 | {1: 'Strongly Agree', 2: 'Agree', 3: 'Disagree', 4: 'Strongly Disag'} M [0, 8, 9]
teamsafe | MGT AND EMPLOYEES WORK TOGETHER RE SAFETY | [0.99, 0.99, 0.99, 0.99] 4 1.0 4.0 | {1: 'Strongly Agree', 2: 'Agree', 3: 'Disagree', 4: 'Strongly Disag'} M [0, 8, 9]
safehlth | SAFETY AND HEALTH CONDITION GOOD AT WORK | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Strongly Agree', 2: 'Agree', 3: 'Disagree', 4: 'Strongly Disag'} M [0, 8, 9]
proudemp | R PROUD TO WORK FOR EMPLOYER | [1.0, 0.99, 1.0, 0.99] 4 1.0 4.0 | {1: 'Strongly Agree', 2: 'Agree', 3: 'Disagree', 4: 'Strongly Disag'} M [0, 8, 9]
prodctiv | WORK CONDITIONS ALLOW PRODUCTIVITY | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Strongly Agree', 2: 'Agree', 3: 'Disagree', 4: 'Strongly Disag'} M [0, 8, 9]
wksmooth | WORKPLACE RUNS IN SMOOTH MANNER | [1.0, 0.99, 1.0, 1.0] 4 1.0 4.0 | {1: 'Strongly Agree', 2: 'Agree', 3: 'Disagree', 4: 'Strongly Disag'} M [0, 8, 9]
trdunion | WORKERS NEED STRONG UNIONS | [0.96, 0.95, 0.96, 0.94] 4 1.0 4.0 | {1: 'Strongly Agree', 2: 'Agree', 3: 'Disagree', 4: 'Strongly Disag'} M [0, 8, 9]
partteam | R WORK AS PART OF A TEAM | [1.0, 1.0, 1.0, 1.0] 2 1.0 2.0 | {1: 'Yes, I work as', 2: 'No, I work mos'} M [0, 8, 9]
wkdecide | HOW OFTEN R TAKE PART IN DECISIONS | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Often', 2: 'Sometimes', 3: 'Rarely', 4: 'Never'} M [0, 8, 9]
toofewwk | HOW OFTEN NOT ENOUGH STAFF | [0.99, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Often', 2: 'Sometimes', 3: 'Rarely', 4: 'Never'} M [0, 8, 9]
promteok | RS CHANCES FOR PROMOTION GOOD | [0.99, 0.99, 1.0, 0.99] 4 1.0 4.0 | {1: 'Very true', 2: 'Somewhat true', 3: 'Not too true', 4: 'Not at all tru'} M [0, 8, 9]
opdevel | OPPORTUNITY TO DEVELOP MY ABILITIES | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Very true', 2: 'Somewhat true', 3: 'Not too true', 4: 'Not at all tru'} M [0, 8, 9]
hlpequip | ENOUGH HELP AND EQUIP TO GE THE JOB DONE | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Very true', 2: 'Somewhat true', 3: 'Not too true', 4: 'Not at all tru'} M [0, 8, 9]
haveinfo | ENOUGH INFO TO GET THE JOB DONE | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Very true', 2: 'Somewhat true', 3: 'Not too true', 4: 'Not at all tru'} M [0, 8, 9]
wkfreedm | A LOT OF FREEDOM TO DECIDE HOW TO DO JOB | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Very true', 2: 'Somewhat true', 3: 'Not too true', 4: 'Not at all tru'} M [0, 8, 9]
fringeok | FRINGE BENEFITS ARE GOOD | [1.0, 0.99, 0.99, 0.99] 4 1.0 4.0 | {1: 'Very true', 2: 'Somewhat true', 3: 'Not too true', 4: 'Not at all tru'} M [0, 8, 9]
supcares | SUPERVISOR CONCERNED ABOUT WELFARE | [0.99, 0.99, 0.99, 0.99] 4 1.0 4.0 | {1: 'Very true', 2: 'Somewhat true', 3: 'Not too true', 4: 'Not at all tru'} M [0, 8, 9]
condemnd | R FREE FROM CONFLICTING DEMANDS | [0.98, 0.97, 0.98, 0.97] 4 1.0 4.0 | {1: 'Very true', 2: 'Somewhat true', 3: 'Not too true', 4: 'Not at all tru'} M [0, 8, 9]
promtefr | PROMOTIONS ARE HANDLED FAIRLY | [0.95, 0.93, 0.95, 0.95] 4 1.0 4.0 | {1: 'Very true', 2: 'Somewhat true', 3: 'Not too true', 4: 'Not at all tru'} M [0, 8, 9]
cowrkint | COWORKERS TAKE A PERSONAL INTEREST IN R | [0.99, 0.99, 0.99, 0.99] 4 1.0 4.0 | {1: 'Very true', 2: 'Somewhat true', 3: 'Not too true', 4: 'Not at all tru'} M [0, 8, 9]
jobsecok | THE JOB SECURITY IS GOOD | [1.0, 0.99, 0.99, 1.0] 4 1.0 4.0 | {1: 'Very true', 2: 'Somewhat true', 3: 'Not too true', 4: 'Not at all tru'} M [0, 8, 9]
suphelp | SUPERVISOR HELPFUL TO R IN GETTING JOB DONE | [0.99, 0.99, 1.0, 0.99] 4 1.0 4.0 | {1: 'Very true', 2: 'Somewhat true', 3: 'Not too true', 4: 'Not at all tru'} M [0, 8, 9]
wrktime | R HAS ENOUGH TIME TO GET THE JOB DONE | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Very true', 2: 'Somewhat true', 3: 'Not too true', 4: 'Not at all tru'} M [0, 8, 9]
cowrkhlp | COWORKERS CAN BE RELIED ON WHEN R NEEDS HELP | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Very true', 2: 'Somewhat true', 3: 'Not too true', 4: 'Not at all tru'} M [0, 8, 9]
manvsemp | RELATIONS BW MANAGEMENT AND EMPLOYEES | [1.0, 1.0, 1.0, 1.0] 5 1.0 5.0 | {1: 'Very good', 2: 'Quite good', 3: 'Neither good n', 4: 'Quite bad', 5: 'Very bad'} M [0, 8, 9]
hvylift | R DO REPEATED LIFTING | [1.0, 1.0, 1.0, 1.0] 2 1.0 2.0 | {1: 'YES', 2: 'NO'} M [0, 8, 9]
handmove | R PERFORM FORCEFUL HAND MOVEMENTS | [1.0, 1.0, 1.0, 1.0] 2 1.0 2.0 | {1: 'YES', 2: 'NO'} M [0, 8, 9]
wkpraise | R IS LIKELY TO BE PRAISED BY SUPERVISOR | [1.0, 1.0, 1.0, 1.0] 3 1.0 3.0 | {1: 'Yes', 2: 'Maybe', 3: 'No'} M [0, 8, 9]
fairearn | HOW FAIR IS WHAT R EARN ON THE JOB | [0.98, 0.98, 0.98, 0.98] 5 1.0 5.0 | {1: 'Much less than', 2: 'Somewhat less ', 3: 'About as much ', 4: 'Somewhat more ', 5: 'Much more than'} M [0, 8, 9]
rincblls | INCOME ALONE IS ENOUGH | [1.0, 1.0, 0.99, 1.0] 2 1.0 2.0 | {1: 'YES', 2: 'NO'} M [0, 8, 9]
laidoff | R WAS LAID OFF MAIN JOB LAST YEAR | [1.0, 1.0, 1.0, 1.0] 2 1.0 2.0 | {1: 'YES', 2: 'NO'} M [0, 8, 9]
jobfind1 | HOW EASY FOR R TO FIND A SAME JOB | [0.99, 0.99, 0.99, 0.99] 3 1.0 3.0 | {1: 'Very easy to f', 2: 'Somewhat easy ', 3: 'Not easy at al'} M [0, 8, 9]
trynewjb | HOW LIKELY R MAKE EFFORT FOR NEW JOB NEXT YEAR | [1.0, 1.0, 1.0, 1.0] 3 1.0 3.0 | {1: 'Very likely', 2: 'Somewhat likel', 3: 'Not at all lik'} M [0, 8, 9]
wkageism | R FEELS DISCRIMINATED BECAUSE OF AGE | [1.0, 1.0, 1.0, 1.0] 2 1.0 2.0 | {1: 'YES', 2: 'NO'} M [0, 8, 9]
wkracism | R FEELS DISCRIMINATED BECAUSE OF RACE | [1.0, 1.0, 1.0, 1.0] 2 1.0 2.0 | {1: 'YES', 2: 'NO'} M [0, 8, 9]
wksexism | R FEELS DISCRIMINATED BECAUSE OF GENDER | [1.0, 1.0, 1.0, 1.0] 2 1.0 2.0 | {1: 'YES', 2: 'NO'} M [0, 8, 9]
wkharsex | R SEXUALLY HARASSED ON THE JOB LAST 12 MONTHS | [1.0, 1.0, 1.0, 1.0] 2 1.0 2.0 | {1: 'YES', 2: 'NO'} M [0, 8, 9]
wkharoth | R THREATENED ON THE JOB LAST 12 MONTHS | [1.0, 1.0, 1.0, 1.0] 2 1.0 2.0 | {1: 'YES', 2: 'NO'} M [0, 8, 9]
health1 | RS HEALTH IN GENERAL | [1.0, 1.0, 1.0, 1.0] 5 1.0 5.0 | {1: 'Excellent', 2: 'Very good', 3: 'Good', 4: 'Fair', 5: 'Poor'} M [0, 8, 9]
physhlth | DAYS OF POOR PHYSICAL HEALTH PAST 30 DAYS | [1.0, 1.0, 0.99, 1.0] 29 0.0 30.0 | {} M [-1, 98, 99]
mntlhlth | DAYS OF POOR MENTAL HEALTH PAST 30 DAYS | [0.99, 1.0, 0.99, 1.0] 28 0.0 30.0 | {} M [-1, 98, 99]
hlthdays | DAYS OF ACTIVITY LIMITATION PAST 30 DAYS | [1.0, 1.0, 0.99, 1.0] 25 0.0 30.0 | {} M [-1, 98, 99]
usedup | HOW OFTEN DURING PAST MONTH R FELT USED UP | [1.0, 1.0, 1.0, 1.0] 5 1.0 5.0 | {1: 'Very often', 2: 'Often', 3: 'Sometimes', 4: 'Rarely', 5: 'Never'} M [0, 8, 9]
backpain | R HAD BACK PAIN IN THE PAST 12 MONTHS | [1.0, 1.0, 1.0, 1.0] 2 1.0 2.0 | {1: 'YES', 2: 'NO'} M [0, 8, 9]
painarms | R HAD PAIN IN THE ARMS IN THE PAST 12 MONTHS | [1.0, 1.0, 1.0, 1.0] 2 1.0 2.0 | {1: 'YES', 2: 'NO'} M [0, 8, 9]
hurtatwk | NUMBER OF INJURIES ON THE JOB PAST 12 MONTHS | [1.0, 1.0, 1.0, 1.0] 8 0.0 7.0 | {7: '7 OR MORE'} M [-1, 8, 9]
satjob1 | JOB SATISFACTION IN GENERAL | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Very satisfied', 2: 'Somewhat satis', 3: 'Not too satisf', 4: 'Not at all sat'} M [0, 8, 9]
goodlife | STANDARD OF LIVING OF R WILL IMPROVE | [0.34, 0.67, 0.66, 0.67] 6 1.0 8.0 | {1: 'STRONGLY AGREE', 2: 'AGREE', 3: 'NEITHER', 4: 'DISAGREE', 5: 'STRONGLY DISAG', 8: 'CANT CHOOSE'} M [0, 9]
stress | HOW OFTEN DOES R FIND WORK STRESSFUL | [1.0, 1.0, 1.0, 1.0] 6 1.0 8.0 | {0: 'NO ISSP', 1: 'ALWAYS', 2: 'OFTEN', 3: 'SOMETIMES', 4: 'HARDLY EVER', 5: 'NEVER', 8: 'CANT CHOOSE'} M [9]
supervis | DOES R SUPERVISE OTHERS AT WORK | [1.0, 1.0, 1.0, 1.0] 3 0.0 2.0 | {0: 'NO ISSP', 1: 'SUPERVISES', 2: 'DOESNT SUPERVI'} M [8, 9]
ethnic | COUNTRY OF FAMILY ORIGIN | [0.99, 1.0, 1.0, 0.99] 43 0.0 97.0 | {0: 'UNCODEABLE & I', 1: 'AFRICA', 2: 'AUSTRIA', 3: 'FRENCH CANADA', 4: 'OTHER CANADA', 5: 'CHINA', 6: 'CZECHOSLOVAKIA', M [99]
eth1 | 1ST MENTIONED COUNTRY OF ORIGIN | [1.0, 1.0, 1.0, 0.99] 43 1.0 98.0 | {0: 'UNCODEABLE & I', 1: 'AFRICA', 2: 'AUSTRIA', 3: 'FRENCH CANADA', 4: 'OTHER CANADA', 5: 'CHINA', 6: 'CZECHOSLOVAKIA', M [99]
eth2 | 2ND MENTIONED COUNTRY OF ORIGIN | [1.0, 1.0, 1.0, 0.99] 44 0.0 98.0 | {0: 'UNCODEABLE & I', 1: 'AFRICA', 2: 'AUSTRIA', 3: 'FRENCH CANADA', 4: 'OTHER CANADA', 5: 'CHINA', 6: 'CZECHOSLOVAKIA', M [99]
eth3 | 3RD MENTIONED COUNTRY OF ORIGIN | [1.0, 1.0, 1.0, 0.99] 41 0.0 98.0 | {0: 'UNCODEABLE & I', 1: 'AFRICA', 2: 'AUSTRIA', 3: 'FRENCH CANADA', 4: 'OTHER CANADA', 5: 'CHINA', 6: 'CZECHOSLOVAKIA', M [99]
ethnum | TYPE OF RESPONSE ABOUT ETHNICITY -- R | [1.0, 1.0, 1.0, 1.0] 5 1.0 5.0 | {1: 'NAMES 1', 2: 'CHOOSES 1 OF 2', 3: 'CANNOT CHOOSE ', 4: 'CANNOT NAME AN', 5: 'UNCODEABLE'} M []
hispanic | HISPANIC SPECIFIED | [1.0, 1.0, 1.0, 1.0] 28 1.0 50.0 | {1: 'NOT HISPANIC', 2: 'MEXICAN, MEXIC', 3: 'PUERTO RICAN', 4: 'CUBAN', 5: 'SALVADORIAN', 6: 'GUATEMALAN', 7: 'PANAMANIA M [0, 98, 99]
racecen1 | WHAT IS RS RACE 1ST MENTION | [1.0, 1.0, 1.0, 0.99] 14 1.0 16.0 | {1: 'WHITE', 2: 'BLACK OR AFRIC', 3: 'AMERICAN INDIA', 4: 'ASIAN INDIAN', 5: 'CHINESE', 6: 'FILIPINO', 7: 'JAPANESE', 8: M [0, 98, 99]
dwelling | TYPE OF STRUCTURE | [0.99, 0.99, 0.97, 0.91] 10 1.0 10.0 | {1: 'TRAILER', 2: 'DETACHED 1-FAM', 3: '2 UNITS SIDE B', 4: '2 UNITS-ONE AB', 5: '3-4 FAM HOUSE', 6: 'ROW HOUSE', 7: 'AP M [0, 98, 99]
dwelown | DOES R OWN OR RENT HOME? | [0.33, 0.66, 0.7, 0.68] 3 1.0 3.0 | {1: 'OWN OR IS BUYI', 2: 'PAYS RENT', 3: 'OTHER'} M [0, 8, 9]
isco88 | RESPONDENT'S OCCUPATION, 1980 CENSUS & 1988 ISCO CODE | [0.99, 0.99, 0.98, 0.99] 268 110.0 9333.0 | {} M [0, 9998, 9999]
cohort | YEAR OF BIRTH | [1.0, 1.0, 1.0, 1.0] 78 1918.0 1996.0 | {} M [0, 9999]
coninc | FAMILY INCOME IN CONSTANT DOLLARS | [0.92, 0.9, 0.93, 0.95] 98 369.5 178266.0 | {} M [0, 999998, 999999]
conrinc | RESPONDENT INCOME IN CONSTANT DOLLARS | [0.88, 0.84, 0.85, 0.88] 98 369.5 235707.0 | {} M [0, 999998, 999999]
othfrd | NUMBER OF OTHER CLOSE FRIENDS | [1.0, 1.0, 1.0, 1.0] 24 -1.0 60.0 | {0: 'No other close'} M [98, 99]
timepdwk | TIME R WOULD SPEND ON PAID WORK | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'SPEND MUCH MOR', 2: 'SPEND A BIT MO', 3: 'SPEND SAME', 4: 'SPEND A BIT LE', 5: 'SPEND MUCH LES', 8: ' M [9]
timehhwk | TIME R WOULD SPEND ON HOUSEHOLD WORK | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'SPEND MUCH MOR', 2: 'SPEND A BIT MO', 3: 'SPEND SAME', 4: 'SPEND A BIT LE', 5: 'SPEND MUCH LES', 8: ' M [9]
timefam | TIME R WOULD SPEND ON FAMILY | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'SPEND MUCH MOR', 2: 'SPEND A BIT MO', 3: 'SPEND SAME', 4: 'SPEND A BIT LE', 5: 'SPEND MUCH LES', 8: ' M [9]
timefrnd | TIME R WOULD SPEND ON FRIENDS | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'SPEND MUCH MOR', 2: 'SPEND A BIT MO', 3: 'SPEND SAME', 4: 'SPEND A BIT LE', 5: 'SPEND MUCH LES', 8: ' M [9]
timeleis | TIME R WOULD SPEND ON LEISURE | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'SPEND MUCH MOR', 2: 'SPEND A BIT MO', 3: 'SPEND SAME', 4: 'SPEND A BIT LE', 5: 'SPEND MUCH LES', 8: ' M [9]
secjob | IMPORTANCE OF JOB SECURITY IN A JOB | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'VERY IMPT', 2: 'IMPT', 3: 'NEITHER', 4: 'NOT IMPT', 5: 'NOT IMPT AT AL', 8: 'CANT CHOOSE'} M [9]
hiinc | IMPORTANCE OF HIGH PR INCOME IN A JOB | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'VERY IMPT', 2: 'IMPT', 3: 'NEITHER', 4: 'NOT IMPT', 5: 'NOT IMPT AT AL', 8: 'CANT CHOOSE'} M [9]
promotn | IMPORTANCE OF ADVANCEMENT IN A JOB | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'VERY IMPT', 2: 'IMPT', 3: 'NEITHER', 4: 'NOT IMPT', 5: 'NOT IMPT AT AL', 8: 'CANT CHOOSE'} M [9]
wrkindp | IMPORTANCE OF INDEPENDENT WORK IN A JOB | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'VERY IMPT', 2: 'IMPT', 3: 'NEITHER', 4: 'NOT IMPT', 5: 'NOT IMPT AT AL', 8: 'CANT CHOOSE'} M [9]
hlpoths | IMPORTANCE OF HELPING OTHERS IN A JOB | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'VERY IMPT', 2: 'IMPT', 3: 'NEITHER', 4: 'NOT IMPT', 5: 'NOT IMPT AT AL', 8: 'CANT CHOOSE'} M [9]
hlpsoc | IMPORTANCE OF SOCIAL USEFULNESS IN A JOB | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'VERY IMPT', 2: 'IMPT', 3: 'NEITHER', 4: 'NOT IMPT', 5: 'NOT IMPT AT AL', 8: 'CANT CHOOSE'} M [9]
flexhrs | IMPORTANCE OF FLEXIBLE HRS. IN A JOB | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'VERY IMPT', 2: 'IMPT', 3: 'NEITHER', 4: 'NOT IMPT', 5: 'NOT IMPT AT AL', 8: 'CANT CHOOSE'} M [9]
empself | DOES R PREFER SELF-EMPLOYMENT OR NOT ? | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'EMPLOYEE', 2: 'SELF-EMPLOY', 8: 'CANT CHOOSE'} M [9]
smallbig | R PREFERENCE RE: FIRM SIZE IN | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'SMALL', 2: 'BIG', 8: 'CANT CHOOSE'} M [9]
privgovt | R PREFERENCE RE: PRIVATEPUBLIC SECTOR | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'PRIVATE FIRM', 2: 'GOVT', 8: 'CANT CHOOSE'} M [9]
rsecjob | RS JOB IS SECURE | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'STRONGLY AGREE', 2: 'AGREE', 3: 'NEITHER', 4: 'DISAGREE', 5: 'STRONGLY DISAG', 8: 'CANT CHOOSE'} M [9]
rhiinc | RS INCOME IS HIGH | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'STRONGLY AGREE', 2: 'AGREE', 3: 'NEITHER', 4: 'DISAGREE', 5: 'STRONGLY DISAG', 8: 'CANT CHOOSE'} M [9]
rpromotn | R HAS OPPORTUNITY TO ADVANCE | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'STRONGLY AGREE', 2: 'AGREE', 3: 'NEITHER', 4: 'DISAGREE', 5: 'STRONGLY DISAG', 8: 'CANT CHOOSE'} M [9]
rintjob | RS JOB IS INTERESTING | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'STRONGLY AGREE', 2: 'AGREE', 3: 'NEITHER', 4: 'DISAGREE', 5: 'STRONGLY DISAG', 8: 'CANT CHOOSE'} M [9]
rwrkindp | R CAN WORK INDEPENDENTLY | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'STRONGLY AGREE', 2: 'AGREE', 3: 'NEITHER', 4: 'DISAGREE', 5: 'STRONGLY DISAG', 8: 'CANT CHOOSE'} M [9]
rhlpoths | R HELPS OTHERS IN JOB | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'STRONGLY AGREE', 2: 'AGREE', 3: 'NEITHER', 4: 'DISAGREE', 5: 'STRONGLY DISAG', 8: 'CANT CHOOSE'} M [9]
rhlpsoc | RS JOB IS USEFUL TO SOCIETY | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'STRONGLY AGREE', 2: 'AGREE', 3: 'NEITHER', 4: 'DISAGREE', 5: 'STRONGLY DISAG', 8: 'CANT CHOOSE'} M [9]
rflexhrs | RS JOB HAS FLEXIBLE HRS. | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'STRONGLY AGREE', 2: 'AGREE', 3: 'NEITHER', 4: 'DISAGREE', 5: 'STRONGLY DISAG', 8: 'CANT CHOOSE'} M [9]
xhaustn | HOW OFTEN DOES WORK EXHAUST R | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'ALWAYS', 2: 'OFTEN', 3: 'SOMETIMES', 4: 'HARDLY EVER', 5: 'NEVER', 8: 'CANT CHOOSE'} M [9]
danger | HOW OFTEN DOES R WORK IN DANGEROUS CONDS | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'ALWAYS', 2: 'OFTEN', 3: 'SOMETIMES', 4: 'HARDLY EVER', 5: 'NEVER', 8: 'CANT CHOOSE'} M [9]
bossemps | QUALITY OF MGMNTEMPLOYEE RELS: RS FIRM | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'VERY GOOD', 2: 'QUITE GOOD', 3: 'NEITHER', 4: 'QUITE BAD', 5: 'VERY BAD', 8: 'CANT CHOOSE'} M [9]
cowrkers | QUALITY OF RELS AMONG WORKERS: RS FIRM | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'VERY GOOD', 2: 'QUITE GOOD', 3: 'NEITHER', 4: 'QUITE BAD', 5: 'VERY BAD', 8: 'CANT CHOOSE'} M [9]
jobsat | HOW SATISFIED IS R WITH HISHER JOB | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'COMPLETELY SAT', 2: 'VERY SAT', 3: 'FAIRLY SAT', 4: 'NEITHER', 5: 'FAIRLY DISSAT', 6: 'VERY DISSAT',  M [9]
localnum | NUMBER OF EMPLOYEES: RS WORK SITE | [0.99, 0.99, 0.99, 0.99] 7 1.0 7.0 | {1: '1-9', 2: '10-49', 3: '50-99', 4: '100-499', 5: '500-999', 6: '1,000-1,999', 7: '2,000+'} M [0, 8, 9]
realinc | FAMILY INCOME IN CONSTANT $ | [0.92, 0.9, 0.93, 0.95] 98 236.5 144502.71714 | {} M [0, 999998, 999999]
realrinc | RS INCOME IN CONSTANT $ | [0.88, 0.84, 0.85, 0.88] 98 236.5 234366.65324100002 | {} M [0, 999998, 999999]
dateintv | DATE OF INTERVIEW | [1.0, 1.0, 1.0, 1.0] 245 206.0 1011.0 | {} M [0, 9999]
paisco88 | R'S FATHER'S OCCUPATION, 1980 CENSUS & 1988 ISCO CODE | [0.78, 0.78, 0.8, 0.78] 248 110.0 9333.0 | {} M [0, 9998, 9999]
maisco88 | R'S MOTHER'S OCCUPATION, 1980 CENSUS & 1988 ISCO CODE | [0.65, 0.69, 0.71, 0.72] 192 110.0 9333.0 | {} M [0, 9998, 9999]
spisco88 | R'S SPOUSE'S OCCUPATION, 1980 CENSUS & 1988 ISCO CODE | [0.44, 0.46, 0.43, 0.52] 237 110.0 9333.0 | {} M [0, 9998, 9999]
spaneng | Interviews Conducted in Spanish or Engli
````

Kết quả:

````text
sh | [1.0, 1.0, 1.0, 1.0] 2 1.0 2.0 | {1: 'ENGLISH', 2: 'SPANISH'} M [0, 9]
rleisure | RS JOB LEAVES MUCH LEISURE TIME | [1.0, 1.0, 1.0, 1.0] 1 0.0 0.0 | {0: 'NO ISSP', 1: 'STRONGLY AGREE', 2: 'AGREE', 3: 'NEITHER', 4: 'DISAGREE', 5: 'STRONGLY DISAG', 8: 'CANT CHOOSE'} M [9]
wtss | WEIGHT VARIABLE | [1.0, 1.0, 1.0, 1.0] 46 0.43 5.73 | {} M [-1]
wtssnr | WEIGHT VARIABLE | [1.0, 1.0, 1.0, 1.0] 891 0.33375045845590806 6.59 | {} M [-1]
wtssall | WEIGHT VARIABLE | [1.0, 1.0, 1.0, 1.0] 51 0.4297 5.7288 | {} M [-1]
ballot | BALLOT USED FOR INTERVIEW | [1.0, 1.0, 1.0, 1.0] 3 1.0 3.0 | {1: 'BALLOT A', 2: 'BALLOT B', 3: 'BALLOT C', 4: 'BALLOT D'} M [0]
form | FORM OF SPLIT QUESTIONNAIRE ASKED | [1.0, 1.0, 1.0, 1.0] 2 1.0 2.0 | {0: 'NO SPLIT QUES', 1: 'STANDARD <X>', 2: 'ALTERNATE <Y>', 3: 'ALTERNATE <Z>'} M []
version | VERSION OF QUESTIONNAIRE | [1.0, 1.0, 1.0, 1.0] 6 1.0 6.0 | {} M []
sample | SAMPLING FRAME AND METHOD | [1.0, 1.0, 1.0, 1.0] 3 8.0 10.0 | {1: '1960 BQ', 2: '1970 BQ', 3: '1970 FP', 4: '1970 FP BLK OV', 5: '1980 BFP BLK O', 6: '1980 FP', 7: '1980 FP BLK OV',  M []
issp | FILTER FOR ISSP CASES | [1.0, 1.0, 1.0, 1.0] 2 1.0 2.0 | {1: 'DID ISSP', 2: 'DIDNT DO ISSP'} M [0]
region | REGION OF INTERVIEW | [1.0, 1.0, 1.0, 1.0] 9 1.0 9.0 | {0: 'NOT ASSIGNED', 1: 'NEW ENGLAND', 2: 'MIDDLE ATLANTI', 3: 'E. NOR. CENTRA', 4: 'W. NOR. CENTRA', 5: 'SOUTH ATLANTIC' M []
size | SIZE OF PLACE IN 1000S | [1.0, 1.0, 1.0, 1.0] 273 0.0 8175.0 | {-1: 'NOT ASSIGNED'} M []
srcbelt | SRC BELTCODE | [1.0, 1.0, 1.0, 1.0] 6 1.0 6.0 | {0: 'NOT ASSIGNED', 1: "12 LRGST SMSA'", 2: "SMSA'S 13-100", 3: 'SUBURB, 12 LRG', 4: 'SUBURB, 13-100', 5: 'OTHER URBAN', M []
xnorcsiz | EXPANDED N.O.R.C. SIZE CODE | [1.0, 1.0, 1.0, 1.0] 10 1.0 10.0 | {0: 'NOT ASSIGNED', 1: 'CITY GT 250000', 2: 'CITY,50-250000', 3: 'SUBURB, LRG CI', 4: 'SUBURB, MED CI', 5: 'UNINC,LRG CI M []
FAMCOMP | HHtype recode | [0.99, 0.98, 0.98, 0.96] 5 0.0 5.0 | {1: 'Single, no chi', 2: 'Single, childr', 3: 'Single, childr', 4: 'Married, no ch', 5: 'Married, child', 6: 'Married, c M [8, 9]
FAMCOMP1 | HHtype recode | [0.99, 0.99, 0.98, 0.97] 7 0.0 6.0 | {1: 'Single, no chi', 2: 'Single, childr', 3: 'Single, childr', 4: 'Married, no ch', 5: 'Married, child', 6: 'Married, c M [8, 9]
nrace | Racial recode 1 | [1.0, 1.0, 1.0, 1.0] 6 0.0 5.0 | {1: 'White', 2: 'Black', 3: 'American India', 4: 'Asian/Pacific ', 5: 'Hispanic'} M []
rrace | Race recode 2 | [1.0, 1.0, 1.0, 1.0] 8 0.0 7.0 | {1: 'White', 2: 'Black', 3: 'Hispanic', 4: 'Hispanic White', 5: 'American India', 6: 'Asian/Pacific ', 7: 'Multi-racial' M []
rrrace | Race recode 3 | [1.0, 1.0, 1.0, 1.0] 7 0.0 7.0 | {1: 'White', 2: 'Black', 3: 'Hispanic', 5: 'American India', 6: 'Asian/Pacific ', 7: 'Multi-racial'} M []
race2 | Race: White or not | [1.0, 1.0, 1.0, 1.0] 2 0.0 1.0 | {0: 'Not White', 1: 'White'} M []
educ2 | Education Recode | [1.0, 1.0, 1.0, 1.0] 8 0.0 7.0 | {0: 'None', 1: '1 to 7 years', 2: '8 years', 3: '9 to 11 years', 4: 'High School Gr', 5: '13 to 15 years', 6: "Bachelor' M []
incnew | Income recode | [0.92, 0.9, 0.93, 0.95] 23 1.0 23.0 | {1: 'UNDER $1 000', 2: '$1 000 TO 2 99', 3: '$3 000 TO 3 99', 4: '$4 000 TO 4 99', 5: '$5 000 TO 5 99', 6: '$6 000 TO 6  M [0, 24, 98, 99]
rincnew | R income recode | [0.88, 0.84, 0.85, 0.88] 23 1.0 23.0 | {1: 'UNDER $1 000', 2: '$1 000 TO 2 99', 3: '$3 000 TO 3 99', 4: '$4 000 TO 4 99', 5: '$5 000 TO 5 99', 6: '$6 000 TO 6  M [0, 24, 98, 99]
tenurall | Job Tenure recode | [1.0, 1.0, 1.0, 1.0] 6 1.0 6.0 | {1: 'Less than one ', 2: 'One year on cu', 3: 'Two to five ye', 4: 'Six to ten yea', 5: 'Eleven to 20 y', 6: 'More than  M [0]
hrswrk | Hours worked or normally worked | [1.0, 1.0, 1.0, 1.0] 86 0.0 89.0 | {} M [98, 99]
phdays | Any days of poor physical health in the last month? | [1.0, 1.0, 0.99, 1.0] 2 0.0 1.0 | {0: 'No days', 1: 'Any days of po'} M [-1]
mhdays | Any days of poor mental health in the last month? | [0.99, 1.0, 0.99, 1.0] 2 0.0 1.0 | {0: 'No days', 1: 'Any days of po'} M [-1]
hdays | Any days missed at work in the last month? | [1.0, 1.0, 0.99, 1.0] 2 0.0 1.0 | {0: 'No days', 1: 'Any missed day'} M [-1]
wkinjury | Any injuries at work in the last year? | [1.0, 1.0, 1.0, 1.0] 2 0.0 1.0 | {0: 'No injuries', 1: 'Any work injur'} M [-1]
occ2 | Occupation recode | [1.0, 1.0, 1.0, 1.0] 6 0.0 5.0 | {1: 'White Collar o', 2: 'Blue Collar oc', 3: 'Service occupa', 4: 'Farming, Fishi', 5: 'Military'} M []
age3 | Age Range recode | [1.0, 1.0, 1.0, 1.0] 4 0.0 3.0 | {1: '18-34 year old', 2: '35-54 year old', 3: '55 years old a'} M []
chngtmer | How often are you allowed to change your starting and q | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Never', 2: 'Rarely', 3: 'Sometimes', 4: 'Often', 5: 'Very often'} M [0, 8, 9]
wkvsfamr | How often do the demands of your job interfere with you | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Never', 2: 'Rarely', 3: 'Sometimes', 4: 'Often', 5: 'Very often'} M [0, 8, 9]
famvswkr | �How often do the demands of your family interfere with | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Never', 2: 'Rarely', 3: 'Sometimes', 4: 'Often', 5: 'Very often'} M [0, 8, 9]
lernnewr | �My job requires that I keep learning new things� | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Strongly Disag', 2: 'Disagree', 3: 'Agree', 4: 'Strongly Agree'} M [0, 8, 9]
wrkfastr | �My job requires that I work very fast� | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Strongly Disag', 2: 'Disagree', 3: 'Agree', 4: 'Strongly Agree'} M [0, 8, 9]
wrkdiffr | �I get to do a number of different things on my job� | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Strongly Disag', 2: 'Disagree', 3: 'Agree', 4: 'Strongly Agree'} M [0, 8, 9]
overwrkr | �I have too much work to do everything well� | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Strongly Disag', 2: 'Disagree', 3: 'Agree', 4: 'Strongly Agree'} M [0, 8, 9]
knwwhatr | �On my job, I know exactly what is expected of me� | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Strongly Disag', 2: 'Disagree', 3: 'Agree', 4: 'Strongly Agree'} M [0, 8, 9]
respectr | �At the place where I work, I am treated with respect� | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Strongly Disag', 2: 'Disagree', 3: 'Agree', 4: 'Strongly Agree'} M [0, 8, 9]
trstmanr | �I trust the management at the place where I work� | [0.99, 1.0, 1.0, 0.99] 4 1.0 4.0 | {1: 'Strongly Disag', 2: 'Disagree', 3: 'Agree', 4: 'Strongly Agree'} M [0, 8, 9]
saftywkr | �The safety of workers is a high priority with manageme | [0.99, 0.99, 0.99, 0.99] 4 1.0 4.0 | {1: 'Strongly Disag', 2: 'Disagree', 3: 'Agree', 4: 'Strongly Agree'} M [0, 8, 9]
sfefrstr | �There are no significant compromises or shortcuts take | [0.99, 0.99, 0.99, 0.99] 4 1.0 4.0 | {1: 'Strongly Disag', 2: 'Disagree', 3: 'Agree', 4: 'Strongly Agree'} M [0, 8, 9]
teamsfer | �Where I work, employees and management work together t | [0.99, 0.99, 0.99, 0.99] 4 1.0 4.0 | {1: 'Strongly Disag', 2: 'Disagree', 3: 'Agree', 4: 'Strongly Agree'} M [0, 8, 9]
sfehlthr | �The safety and health conditions where I work are good | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Strongly Disag', 2: 'Disagree', 3: 'Agree', 4: 'Strongly Agree'} M [0, 8, 9]
proudemr | �I am proud to be working for my employer� | [1.0, 0.99, 1.0, 0.99] 4 1.0 4.0 | {1: 'Strongly Disag', 2: 'Disagree', 3: 'Agree', 4: 'Strongly Agree'} M [0, 8, 9]
prdctivr | �Conditions on my job allow me to be about as productiv | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Strongly Disag', 2: 'Disagree', 3: 'Agree', 4: 'Strongly Agree'} M [0, 8, 9]
wksmothr | �The place where I work is run in a smooth and effectiv | [1.0, 0.99, 1.0, 1.0] 4 1.0 4.0 | {1: 'Strongly Disag', 2: 'Disagree', 3: 'Agree', 4: 'Strongly Agree'} M [0, 8, 9]
trduninr | �Workers need strong trade unions to protect their inte | [0.96, 0.95, 0.96, 0.94] 4 1.0 4.0 | {1: 'Strongly Disag', 2: 'Disagree', 3: 'Agree', 4: 'Strongly Agree'} M [0, 8, 9]
wkdecidr | �In your job, how often do you take part with others in | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Never', 2: 'Rarely', 3: 'Sometimes', 4: 'Often', 5: 'Very often'} M [0, 8, 9]
tofewwkr | �How often are there not enough people or staff to get  | [0.99, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Never', 2: 'Rarely', 3: 'Sometimes', 4: 'Often', 5: 'Very often'} M [0, 8, 9]
promtokr | �The chances for promotion are good. � | [0.99, 0.99, 1.0, 0.99] 4 1.0 4.0 | {1: 'Not At All Tru', 2: 'Not too True', 3: 'Somewhat True', 4: 'Very True'} M [0, 8, 9]
opdevelr | �I have an opportunity to develop my own special abilit | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Not At All Tru', 2: 'Not too True', 3: 'Somewhat True', 4: 'Very True'} M [0, 8, 9]
hlpequir | �I receive enough help and equipment to get the job don | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Not At All Tru', 2: 'Not too True', 3: 'Somewhat True', 4: 'Very True'} M [0, 8, 9]
haveinfr | �I have enough information to get the job done� | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Not At All Tru', 2: 'Not too True', 3: 'Somewhat True', 4: 'Very True'} M [0, 8, 9]
wkfredmr | �I am given a lot of freedom to decide how to do my own | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Not At All Tru', 2: 'Not too True', 3: 'Somewhat True', 4: 'Very True'} M [0, 8, 9]
fringokr | �My fringe benefits are good. � | [1.0, 0.99, 0.99, 0.99] 4 1.0 4.0 | {1: 'Not At All Tru', 2: 'Not too True', 3: 'Somewhat True', 4: 'Very True'} M [0, 8, 9]
supcarsr | �My supervisor is concerned with the welfare of those u | [0.99, 0.99, 0.99, 0.99] 4 1.0 4.0 | {1: 'Not At All Tru', 2: 'Not too True', 3: 'Somewhat True', 4: 'Very True'} M [0, 8, 9]
condemdr | �I am free from the conflicting demands that other peop | [0.98, 0.97, 0.98, 0.97] 4 1.0 4.0 | {1: 'Not At All Tru', 2: 'Not too True', 3: 'Somewhat True', 4: 'Very True'} M [0, 8, 9]
promtfrr | �Promotions are handled fairly.� | [0.95, 0.93, 0.95, 0.95] 4 1.0 4.0 | {1: 'Not At All Tru', 2: 'Not too True', 3: 'Somewhat True', 4: 'Very True'} M [0, 8, 9]
cowrkinr | �The people I work with take a personal interest in me. | [0.99, 0.99, 0.99, 0.99] 4 1.0 4.0 | {1: 'Not At All Tru', 2: 'Not too True', 3: 'Somewhat True', 4: 'Very True'} M [0, 8, 9]
jbsecokr | �The job security is good.� | [1.0, 0.99, 0.99, 1.0] 4 1.0 4.0 | {1: 'Not At All Tru', 2: 'Not too True', 3: 'Somewhat True', 4: 'Very True'} M [0, 8, 9]
suphelpr | �My supervisor is helpful to me in getting the job done | [0.99, 0.99, 1.0, 0.99] 4 1.0 4.0 | {1: 'Not At All Tru', 2: 'Not too True', 3: 'Somewhat True', 4: 'Very True'} M [0, 8, 9]
wrktimer | �I have enough time to get the job done� | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Not At All Tru', 2: 'Not too True', 3: 'Somewhat True', 4: 'Very True'} M [0, 8, 9]
cowrkhpr | �The people I work with can be relied on when I need he | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Not At All Tru', 2: 'Not too True', 3: 'Somewhat True', 4: 'Very True'} M [0, 8, 9]
manvempr | �In general, how would you describe relations in your w | [1.0, 1.0, 1.0, 1.0] 5 1.0 5.0 | {1: 'Very Bad', 2: 'Quite Bad', 3: 'Neither Good N', 4: 'Quite Good', 5: 'Very Good'} M [0, 8, 9]
jobfindr | �How easy would it be for you to find a job with anothe | [0.99, 0.99, 0.99, 1.0] 3 1.0 3.0 | {1: 'Not easy at al', 2: 'Somwhat easy t', 3: 'Very easy to f'} M [0, 8, 9]
trynwjbr | �Taking everything into consideration, how likely is it | [1.0, 1.0, 1.0, 1.0] 3 1.0 3.0 | {1: 'Not at all lik', 2: 'Somewhat likel', 3: 'Very likely'} M [0, 8, 9]
health1r | �Would you say that in general your health is Excellent | [1.0, 1.0, 1.0, 1.0] 5 1.0 5.0 | {1: 'Poor', 2: 'Fair', 3: 'Good', 4: 'Very Good', 5: 'Excellent'} M [0, 8, 9]
usedupr | �How often during the past month have you felt used up  | [1.0, 1.0, 1.0, 1.0] 5 1.0 5.0 | {1: 'Never', 2: 'Rarely', 3: 'Sometimes', 4: 'Often', 5: 'Very often'} M [0, 8, 9]
satjob1r | �All in all, how satisfied would you say you are with y | [1.0, 1.0, 1.0, 1.0] 4 1.0 4.0 | {1: 'Not at all sat', 2: 'Not too satisf', 3: 'Somewhat satis', 4: 'Very satisfied'} M [0, 8, 9]
stressr | �Do you find your work stressful?� | [1.0, 1.0, 1.0, 1.0] 5 1.0 5.0 | {1: 'Never', 2: 'Hardly ever', 3: 'Sometimes', 4: 'Often', 5: 'Always'} M [0, 8, 9]
jobloser | �Thinking about the next 12 months, how likely do you t | [0.32, 0.66, 0.7, 0.68] 4 1.0 4.0 | {1: 'Not at all lik', 2: 'Not too likely', 3: 'Fairly likely', 4: 'Very likely', 5: 'Will be leavin'} M [0, 8, 9]
[' ', '$10000 - 14999', '$10000 TO 12499', '$10000-12499', '$15000 TO $17499', '$17500 TO $19999', '$250,000 to $500,000', '$500,000 to $1 million', '$8 000 TO 9 999', '$8000 TO 9999', '$8000-9999', '1990 FP', '2000 FP', '5 times a week or more', '8 OR MORE', 'ALL IN U.S', 'APARTMENT-4 STORIES', 'APARTMENT-COMMERCIAL', 'AUGUST', 'BIOLOGY', 'BOTH IN U.S', 'BUSINESS ADMINISTRATION', 'CANT CHOOSE', 'COSTA RICAN', 'Cannot choose', 'DID NOT DRINK AT ALL IN THE LAST 12 MONTHS', 'DK', 'DK NA', 'DK,NA,IAP', 'DK/UNCODED', "DON'T KNOW", 'DONT KNOW', 'DON�T KNOW', 'Did not know what to do', 'Does not apply', "Don't Know", "Don't know", 'Dont Know', 'EIGHT OR MORE', 'ENGLAND & WALES', 'Every day or nearly every day', 'FAMILY RESPONS', 'FINLAND', 'FOREIGN', 'From a school or university placement office', 'From an advertisement or a sign', 'Haiti', 'Honduras', 'I GOT MARRIED', 'I do not have a supervisor or manager', 'IAP', 'Inhalation Therapists', 'KOREAN', 'Korean', 'LT HIGH SCHOOL', 'M AND F RELATIVES', 'MOUNTAIN', 'NA', 'NEITHER IN U.S', 'NICARAGUAN', 'NO', 'NO ANSWER', 'NO ETH MENTIONED', 'NO ISSP', 'NO SPLIT QUES', 'NONE', 'NOT ASSIGNED', 'NOT AT ALL', 'No Answer', 'No answer', 'No close friends at work', 'No days', 'No injuries', 'No other close friends', 'None', 'Not White', 'Not applicable', 'Not at all easy to see', 'Not at all hard', 'OTHER', 'Occupational Therapists', 'PACIFIC', 'Personnel and Labor Relations Managers', 'Purchasing Managers', 'SEPTEMBER', 'SMALLER AREAS', 'TOWN GT 2500', 'Three or four times a week', 'Tips', 'UNCODEABLE & IAP', 'VIETNAMESE', 'Very Cool', 'Vietnamese']
Traceback (most recent call last):
  File "C:\Users\ad\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\pandas\__init__.py", line 23, in <module>
    __import__(_dependency)
    ~~~~~~~~~~^^^^^^^^^^^^^
ModuleNotFoundError: No module named 'dateutil'

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import sklearn,pandas,sys;print(sklearn.__version__,pandas.__version__)
    ^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\ad\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\pandas\__init__.py", line 25, in <module>
    raise ImportError(
    ...<2 lines>...
    ) from _e
ImportError: Unable to import required dependency dateutil. Please see the traceback for details.
1.10.0
````

### Lệnh 6: `Bash`

````
cd C:/Users/ad/AppData/Local/Temp/claude/s/993816553257/scratchpad/agent5a_gss && cat > chk.py <<'E'
import sys,site; sys.path.append(site.getusersitepackages())
import pandas as pd
d=pd.read_stata(sys.argv[1]+'/data/NIOSH-QWL.dta',convert_categoricals=False)
d=d[d.year.isin([2002,2006,2010,2014])]
a=d[d.trynewjb.isin([1,2,3])]; e=a[a.wrkslf==2].copy(); e['y']=(e.trynewjb<3)*1
C=pd.crosstab
def rt(c): return e.groupby(c).y.agg(['size','sum','mean']).round(4).T.to_string()
print(C(e.trynewjb,e.trynwjbr)); print(C(e.satjob1,e.satjob1r)); print(C(e.satjob1,e.satjob))
print(C(e.jobfind1,e.jobfindr)); print(C(e.satjob1,e.trynewjb,normalize='index').round(3))
for c in ['year','satjob1','satjob','satjob1r','jobfind1','wrktype','waypaid','tenurall','wrkstat','proudemp','respect','opdevel','trustman','promteok','stress']: print(rt(c))
print(C([e.year,e.satjob1],e.trynewjb,normalize='index').round(3))
print(C(e.year,[e.yearsjob.clip(upper=3)],values=e.y,aggfunc='mean').round(3)); print(C(e.yearsjob.clip(upper=8),e.tenurall))
print(C(a.wrkslf,a.year)); print(C(d.trynewjb,d.wrkslf))
print(e.age.describe(), e.age.isin([98,99]).sum(), (e.year-e.cohort-e.age).describe())
v=e[~e.yearsjob.isin([-1,98,99])]; v=v[v.yearsjob<1]; print('tenure<1',len(v),v.y.mean(),(v.y*v.wtssall).sum()/v.wtssall.sum())
print('w',(e.y*e.wtssall).sum()/e.wtssall.sum(), e.y.mean())
cols=[c for c in e if c not in('year','id','trynewjb','trynwjbr','y')]
print(e.duplicated(cols).sum(), 'corr', e[cols].corrwith(e.y).abs().sort_values(ascending=False).head(25).to_string())
E
PYTHONIOENCODING=utf8 python -I chk.py "$PWD" 2>&1 | grep -v Warn
````

Kết quả:

````text
trynwjbr   1.0   2.0  3.0
trynewjb                 
1.0          0     0  953
2.0          0  1127    0
3.0       2999     0    0
satjob1r  0.0  1.0  2.0   3.0   4.0
satjob1                            
1.0         0    0    0     0  2277
2.0         0    0    0  2216     0
3.0         0    0  400     0     0
4.0         0  179    0     0     0
8.0         3    0    0     0     0
9.0         4    0    0     0     0
satjob   0.0   1.0   2.0  3.0  4.0  8.0  9.0
satjob1                                     
1.0      353  1539   355   21    7    2    0
2.0      320   479  1186  205   25    0    1
3.0       55    31   126  142   44    2    0
4.0       26    15    19   28   91    0    0
8.0        0     0     3    0    0    0    0
9.0        1     2     1    0    0    0    0
jobfindr  0.0   1.0   2.0   3.0
jobfind1                       
1.0         0     0     0  1109
2.0         0     0  1909     0
3.0         0  2016     0     0
8.0        36     2     3     4
trynewjb    1.0    2.0    3.0
satjob1                      
1.0       0.099  0.123  0.777
2.0       0.178  0.313  0.509
3.0       0.510  0.298  0.192
4.0       0.704  0.184  0.112
8.0       0.333  0.000  0.667
9.0       0.250  0.000  0.750
year     2002.0     2006.0    2010.0     2014.0
size  1536.0000  1475.0000  1000.000  1068.0000
sum    626.0000   600.0000   432.000   422.0000
mean     0.4076     0.4068     0.432     0.3951
satjob1        1.0        2.0       3.0       4.0     8.0   9.0
size     2277.0000  2216.0000  400.0000  179.0000  3.0000  4.00
sum       507.0000  1089.0000  323.0000  159.0000  1.0000  1.00
mean        0.2227     0.4914    0.8075    0.8883  0.3333  0.25
satjob       0.0        1.0        2.0       3.0       4.0  8.0  9.0
size    755.0000  2066.0000  1690.0000  396.0000  167.0000  4.0  1.0
sum     317.0000   577.0000   778.0000  271.0000  134.0000  2.0  1.0
mean      0.4199     0.2793     0.4604    0.6843    0.8024  0.5  1.0
satjob1r     0.0       1.0       2.0        3.0        4.0
size      7.0000  179.0000  400.0000  2216.0000  2277.0000
sum       2.0000  159.0000  323.0000  1089.0000   507.0000
mean      0.2857    0.8883    0.8075     0.4914     0.2227
jobfind1        1.0        2.0        3.0      8.0
size      1109.0000  1909.0000  2016.0000  45.0000
sum        546.0000   847.0000   675.0000  12.0000
mean         0.4923     0.4437     0.3348   0.2667
wrktype       1.0       2.0      3.0       4.0        5.0   8.0  9.0
size     194.0000  136.0000  58.0000  160.0000  4520.0000  10.0  1.0
sum       94.0000   82.0000  39.0000   81.0000  1779.0000   4.0  1.0
mean       0.4845    0.6029   0.6724    0.5062     0.3936   0.4  1.0
waypaid       1.0        2.0       3.0    4.0   6.0      7.0     8.0     9.0   98.0    99.0
size     1858.0000  2952.0000  222.0000  20.00   4.0  12.0000  3.0000  3.0000   2.0  3.0000
sum       606.0000  1363.0000   93.0000   9.00   0.0   2.0000  2.0000  2.0000   1.0  2.0000
mean        0.3262     0.4617    0.4189   0.45   0.0   0.1667  0.6667  0.6667   0.5  0.6667
tenurall      0.0        1.0       2.0       3.0       4.0       5.0       6.0
size      16.0000  1173.0000  232.0000  1638.000  869.0000  768.0000  383.0000
sum        9.0000   673.0000  126.0000   760.000  288.0000  175.0000   49.0000
mean       0.5625     0.5737    0.5431     0.464    0.3314    0.2279    0.1279
wrkstat       1.0       2.0       3.0
size     4143.000  799.0000  137.0000
sum      1628.000  390.0000   62.0000
mean        0.393    0.4881    0.4526
proudemp        1.0        2.0       3.0     4.0    8.0   9.0
size      1699.0000  2840.0000  410.0000  100.00  20.00  10.0
sum        446.0000  1228.0000  307.0000   81.00  13.00   5.0
mean         0.2625     0.4324    0.7488    0.81   0.65   0.5
respect        1.0        2.0      3.0       4.0  8.0     9.0
size     1888.0000  2750.0000  327.000  106.0000  5.0  3.0000
sum       604.0000  1175.0000  224.000   72.0000  3.0  2.0000
mean        0.3199     0.4273    0.685    0.6792  0.6  0.6667
opdevel        1.0       2.0       3.0       4.0      8.0  9.0
size     1807.0000  2182.000  726.0000  349.0000  11.0000  4.0
sum       555.0000   934.000  373.0000  210.0000   4.0000  4.0
mean        0.3071     0.428    0.5138    0.6017   0.3636  1.0
trustman       1.0        2.0       3.0       4.0   8.0  9.0
size      1331.000  2575.0000  864.0000  281.0000  20.0  8.0
sum        390.000   997.0000  510.0000  171.0000   8.0  4.0
mean         0.293     0.3872    0.5903    0.6085   0.4  0.5
promteok       1.0        2.0        3.0       4.0      8.0  9.0
size      968.0000  1922.0000  1247.0000  900.0000  37.0000  5.0
sum       283.0000   784.0000   566.0000  426.0000  18.0000  3.0
mean        0.2924     0.4079     0.4539    0.4733   0.4865  0.6
stress       1.0        2.0        3.0       4.0       5.0  8.0  9.0
size    509.0000  1122.0000  2178.0000  927.0000  338.0000  2.0  3.0
sum     293.0000   484.0000   820.0000  347.0000  132.0000  1.0  3.0
mean      0.5756     0.4314     0.3765    0.3743    0.3905  0.5  1.0
trynewjb          1.0    2.0    3.0
year   satjob1                     
2002.0 1.0      0.106  0.119  0.775
       2.0      0.193  0.306  0.501
       3.0      0.484  0.278  0.238
       4.0      0.691  0.218  0.091
       8.0      0.000  0.000  1.000
       9.0      0.500  0.000  0.500
2006.0 1.0      0.099  0.123  0.779
       2.0      0.162  0.316  0.522
       3.0      0.486  0.324  0.190
       4.0      0.667  0.235  0.098
       8.0      0.000  0.000  1.000
2010.0 1.0      0.097  0.144  0.759
       2.0      0.189  0.309  0.502
       3.0      0.576  0.306  0.118
       4.0      0.658  0.184  0.158
       9.0      0.000  0.000  1.000
2014.0 1.0      0.092  0.114  0.795
       2.0      0.171  0.324  0.506
       3.0      0.512  0.286  0.202
       4.0      0.829  0.057  0.114
       8.0      1.000  0.000  0.000
       9.0      0.000  0.000  1.000
yearsjob   0.25   0.75   1.00   2.00   3.00
year                                       
2002.0    0.596  0.565  0.548  0.463  0.316
2006.0    0.574  0.548  0.484  0.500  0.318
2010.0    0.622  0.604  0.514  0.588  0.347
2014.0    0.596  0.513  0.617  0.413  0.320
tenurall  0.0  1.0  2.0  3.0  4.0  5.0  6.0
yearsjob                                   
0.25        0  539    0    0    0    0    0
0.75        0  634    0    0    0    0    0
1.00        0    0  232    0    0    0    0
2.00        0    0    0  558    0    0    0
3.00        0    0    0  438    0    0    0
4.00        0    0    0  292    0    0    0
5.00        0    0    0  350    0    0    0
6.00        0    0    0    0  228    0    0
7.00        0    0    0    0  186    0    0
8.00       16    0    0    0  455  768  383
year    2002.0  2006.0  2010.0  2014.0
wrkslf                                
1.0        232     226     158     176
2.0       1536    1475    1000    1068
8.0          2       1       0       0
9.0          0       1       0       0
wrkslf    1.0   2.0  8.0  9.0
trynewjb                     
0.0       205  1205    1    3
1.0        94   953    2    0
2.0        99  1127    1    0
3.0       599  2999    0    1
8.0         9    27    0    0
9.0         9    40    0    1
count    5079.000000
mean       41.799370
std        13.351333
min        18.000000
25%        31.000000
50%        41.000000
75%        51.000000
max        99.000000
Name: age, dtype: float64 14 count    5079.000000
mean      -22.305178
std       424.301179
min     -8096.000000
25%         0.000000
50%         0.000000
75%         0.000000
max         0.000000
dtype: float64
tenure<1 1173 0.5737425404944586 0.5865845438854461
w 0.41425382776637243 0.4095294349281355
0 corr satjob1r    0.391610
satjob1     0.374375
tenurall    0.281638
proudemr    0.272956
jbsecokr    0.265123
age         0.248470
jobsecok    0.248034
age3        0.246230
proudemp    0.241116
fringokr    0.234165
fringeok    0.224472
yearsjob    0.219825
supcarsr    0.219099
satjob      0.206227
wksmothr    0.203633
trstmanr    0.202971
manvempr    0.194519
suphelpr    0.193461
manvsemp    0.192262
wksmooth    0.190781
supcares    0.190636
respectr    0.188701
prdctivr    0.188459
trustman    0.183347
respect     0.182113
````

### Lệnh 7: `Bash`

{"description": "Write and run the full modelling script", "timeout": 600000}

````
cd C:/Users/ad/AppData/Local/Temp/claude/s/993816553257/scratchpad/agent5a_gss && cat > final_analysis.py <<'E'
"""GSS-QWL: dự đoán ý định tìm việc mới (TRYNEWJB) ở người làm thuê, 2002/2006/2010/2014.
Chạy: PYTHONIOENCODING=utf8 python -I final_analysis.py > run_out.txt"""
import site, sys
sys.path.append(site.getusersitepackages())
import time, zipfile
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, precision_recall_curve,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SEED, T0 = 42, time.time()
YEARS = [2002, 2006, 2010, 2014]

# Thang 1 chữ số: mã thiếu 0/8/9. TRYNWJBR (mã đảo của nhãn) và các biến đảo *R khác không được dùng.
ORDINAL = """satjob1 jobfind1 chngtme wrkhome famwkoff wkvsfam famvswk learnnew workfast workdiff overwork
knowwhat respect trustman safetywk safefrst teamsafe safehlth proudemp prodctiv wksmooth trdunion wkdecide
toofewwk promteok opdevel hlpequip haveinfo wkfreedm fringeok supcares condemnd promtefr cowrkint jobsecok
suphelp wrktime cowrkhlp manvsemp wkpraise fairearn health1 usedup stress localnum class
mustwork secondwk partteam hvylift handmove rincblls laidoff wkageism wkracism wksexism wkharsex wkharoth
backpain painarms wrkgovt sex born""".split()
NOMINAL = "wrkstat marital race wrktype wrksched waypaid region".split()
NUMERIC = {  # biến số và mã thiếu của nó
    "age": [98, 99], "yearsjob": [-1, 98, 99], "educ": [97, 98, 99], "childs": [9], "hrswrk": [98, 99],
    "moredays": [-1, 98, 99], "hrsrelax": [-1, 98, 99], "physhlth": [-1, 98, 99], "mntlhlth": [-1, 98, 99],
    "hlthdays": [-1, 98, 99], "hurtatwk": [-1, 8, 9], "prestg80": [0], "babies": [9], "earnrs": [9],
    "conrinc": [0, 999998, 999999]}
NOM_MISS = {c: [0, 8, 9] for c in NOMINAL} | {"waypaid": [0, 98, 99], "race": [0], "marital": [9], "region": [0]}
FEATS = ORDINAL + list(NUMERIC) + NOMINAL

# ---------- 1. Đọc và làm sạch ----------
with zipfile.ZipFile(Path(__file__).parent / "stata_qwl.zip") as z, z.open("NIOSH-QWL.dta") as f:
    raw = pd.read_stata(f, convert_categoricals=False, columns=["year", "id", "wrkslf", "trynewjb", "wtssall"] + FEATS)
print("1. LÀM SẠCH\nTệp gốc:", raw.shape)
d = raw[raw.year.isin(YEARS)]; print("4 năm:", len(d))
d = d[d.wrkslf == 2]; print("Làm thuê (WRKSLF=2):", len(d))
print("TRYNEWJB (0=không được hỏi, 8=không biết, 9=không trả lời):", d.trynewjb.value_counts().sort_index().to_dict())
d = d[d.trynewjb.isin([1, 2, 3])].reset_index(drop=True)
assert not d.duplicated(["year", "id"]).any()
y = (d.trynewjb <= 2).astype(int)
X = d[FEATS].astype(float)
for c in FEATS:
    X[c] = X[c].mask(X[c].isin(NUMERIC.get(c) or NOM_MISS.get(c) or [0, 8, 9]))
assert X[ORDINAL].max().max() <= 7 and X.age.max() <= 89 and X.yearsjob.min() > 0
miss = X.isna().mean().sort_values(ascending=False)
print(f"Mẫu cuối: {len(d)} người, {len(FEATS)} đặc trưng; tỷ lệ thiếu cao nhất:", miss.head(5).round(3).to_dict())

# ---------- 2. Thống kê được hỏi ----------
def rate(m, name):
    w = d.wtssall[m]
    print(f"{name}: {y[m].sum()}/{m.sum()} = {y[m].mean():.2%} (có trọng số WTSSALL {np.average(y[m], weights=w):.2%})")
print("\n2. THỐNG KÊ MÔ TẢ")
allm = pd.Series(True, index=d.index)
rate(allm, "Tỷ lệ 'có'")
for t in YEARS: rate(d.year == t, f"  năm {t}")
for k, v in {1: "rất hài lòng", 2: "khá hài lòng", 3: "không hài lòng lắm", 4: "rất không hài lòng (Not at all)"}.items():
    rate(X.satjob1 == k, f"SATJOB1={k} {v}")
rate(X.yearsjob < 1, "YEARSJOB < 1 năm (mã 0,25 và 0,75)")
rate(X.yearsjob >= 1, "YEARSJOB >= 1 năm")
print(f"Trung vị tuổi: {X.age.median():.0f} (n={X.age.notna().sum()})")

# ---------- 3. Chia dữ liệu, so sánh mô hình bằng CV trên tập huấn luyện ----------
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=.2, random_state=SEED,
                                      stratify=d.year.astype(int).astype(str) + "_" + y.astype(str))
print(f"\n3. CHIA 80/20 phân tầng theo nhãn x năm: train {len(ytr)} ('có' {ytr.mean():.2%}), test {len(yte)} ('có' {yte.mean():.2%})")
cv = StratifiedKFold(5, shuffle=True, random_state=SEED)

def prep():
    num = make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler())
    cat = make_pipeline(SimpleImputer(strategy="most_frequent"), OneHotEncoder(handle_unknown="ignore", min_frequency=20))
    return ColumnTransformer([("num", num, ORDINAL + list(NUMERIC)), ("cat", cat, NOMINAL)])
only_sat = ColumnTransformer([("s", SimpleImputer(strategy="median"), ["satjob1"])])
models = {
    "Mốc đoán lớp đa số": (make_pipeline(prep(), DummyClassifier()), {}),
    "Logistic chỉ SATJOB1": (make_pipeline(only_sat, LogisticRegression()), {}),
    "Logistic L2": (make_pipeline(prep(), LogisticRegression(max_iter=3000)),
                    {"logisticregression__C": [.003, .01, .03, .1, 1]}),
    "Random Forest": (make_pipeline(prep(), RandomForestClassifier(400, max_features="sqrt", random_state=SEED, n_jobs=-1)),
                      {"randomforestclassifier__min_samples_leaf": [3, 8, 15]}),
    "HistGradientBoosting": (make_pipeline(HistGradientBoostingClassifier(
                                 categorical_features=[c in NOMINAL for c in FEATS], early_stopping=False, random_state=SEED)),
                             {"histgradientboostingclassifier__learning_rate": [.03, .06],
                              "histgradientboostingclassifier__max_iter": [100, 200],
                              "histgradientboostingclassifier__max_leaf_nodes": [6, 15]}),
}
def scores(yt, p, t):
    h = p >= t
    return dict(nguong=t, acc=accuracy_score(yt, h), precision=precision_score(yt, h, zero_division=0),
                recall=recall_score(yt, h), F1=f1_score(yt, h), AUC=roc_auc_score(yt, p))
rows, fitted = [], {}
for name, (pipe, grid) in models.items():
    g = GridSearchCV(pipe, grid, scoring="roc_auc", cv=cv).fit(Xtr, ytr)
    m = g.best_estimator_
    oof = cross_val_predict(m, Xtr, ytr, cv=cv, method="predict_proba")[:, 1]
    pr, rc, th = precision_recall_curve(ytr, oof)
    t = th[np.argmax((2 * pr * rc / np.maximum(pr + rc, 1e-9))[:-1])]
    p = m.predict_proba(Xte)[:, 1]
    fitted[name] = (m, p, t, g.best_score_)
    print(f"  {name}: CV AUC {g.best_score_:.4f} ± {g.cv_results_['std_test_score'][g.best_index_]:.4f}  {g.best_params_}")
    rows += [dict(model=name, **scores(yte, p, .5)), dict(model=name, **scores(yte, p, t))]
print("\n4. KẾT QUẢ TẬP KIỂM TRA (dòng 1: ngưỡng 0,5; dòng 2: ngưỡng tối đa F1 chọn từ dự đoán ngoài-fold của train)")
print(pd.DataFrame(rows).round(3).to_string(index=False))

best = max(fitted, key=lambda k: fitted[k][3])
m, p, t, _ = fitted[best]
print(f"\nMÔ HÌNH CHỌN (theo CV AUC, không nhìn tập kiểm tra): {best}")
for th in (.5, t): print(f"  ngưỡng {th:.3f} ma trận nhầm lẫn [[TN FP][FN TP]] = {confusion_matrix(yte, p >= th).tolist()}")
rng, yv = np.random.default_rng(SEED), yte.to_numpy()
idx = [rng.integers(0, len(yv), len(yv)) for _ in range(1000)]
bs = pd.DataFrame([scores(yv[i], p[i], .5) for i in idx])
print("  KTC 95% bootstrap, ngưỡng 0,5:", {c: bs[c].quantile([.025, .975]).round(3).tolist() for c in ["acc", "recall", "F1", "AUC"]})

# ---------- 5. Đặc trưng quan trọng ----------
pi = permutation_importance(m, Xte, yte, scoring="roc_auc", n_repeats=15, random_state=SEED)
imp = pd.DataFrame({"giam_AUC": pi.importances_mean, "sd": pi.importances_std}, index=FEATS).nlargest(12, "giam_AUC")
print("\n5. HOÁN VỊ trên tập kiểm tra\n" + imp.round(4).to_string())
lr = fitted["Logistic L2"][0]
co = pd.Series(lr[-1].coef_[0], lr[0].get_feature_names_out())
print("Hệ số logistic chuẩn hóa lớn nhất (theo trị tuyệt đối)\n" + co.loc[co.abs().nlargest(12).index].round(3).to_string())

# ---------- 6. Độ vững ----------
print("\n6. ĐỘ VỮNG")
from sklearn.base import clone
tr = d.year < 2014
q = clone(m).fit(X[tr], y[tr]).predict_proba(X[~tr])[:, 1]
print("Train 2002-2010, test 2014:", {k: round(float(v), 3) for k, v in scores(y[~tr], q, .5).items()})
no = clone(m) if "satjob1" not in FEATS else clone(m)
Xn, Xm = Xtr.assign(satjob1=np.nan), Xte.assign(satjob1=np.nan)
Xn.iloc[0, 0] = 2  # một giá trị để SimpleImputer không bỏ cột toàn NaN
print("Bỏ thông tin SATJOB1:", {k: round(float(v), 3) for k, v in scores(yte, no.fit(Xn, ytr).predict_proba(Xm)[:, 1], .5).items()})
print(f"\nThời gian: {time.time() - T0:.0f} giây")
E
time PYTHONIOENCODING=utf8 python -I final_analysis.py > run_out.txt 2> err.txt; cat run_out.txt; tail -20 err.txt
````

Kết quả:

````text
real	0m1.533s
user	0m0.015s
sys	0m0.000s
Traceback (most recent call last):
  File "C:\Users\ad\AppData\Local\Temp\claude\s\993816553257\scratchpad\agent5a_gss\final_analysis.py", line 42, in <module>
    print("1. L�M S\u1ea0CH\nT\u1ec7p g\u1ed1c:", raw.shape)
    ~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\ad\AppData\Local\Python\pythoncore-3.14-64\Lib\encodings\cp1252.py", line 19, in encode
    return codecs.charmap_encode(input,self.errors,encoding_table)[0]
           ~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
UnicodeEncodeError: 'charmap' codec can't encode character '\u1ea0' in position 8: character maps to <undefined>
````

### Lệnh 8: `Bash`

{"description": "Fix output encoding, simplify the ablation, rerun the analysis", "timeout": 600000}

````
cd C:/Users/ad/AppData/Local/Temp/claude/s/993816553257/scratchpad/agent5a_gss && cat > /dev/stdin <<<'' ; python -I - "$PWD/final_analysis.py" <<'E'
import sys
p=sys.argv[1]; s=open(p,encoding='utf8').read()
def r(a,b):
    global s
    assert s.count(a)==1,a; s=s.replace(a,b)
r('sys.path.append(site.getusersitepackages())\n','sys.path.append(site.getusersitepackages())\nsys.stdout.reconfigure(encoding="utf8")  # python -I bỏ qua PYTHONIOENCODING\n')
i=s.index('no = clone(m) if'); j=s.index('print(f"\\nThời gian')
s=s[:i]+'''# Đặt SATJOB1 thành hằng số = xóa thông tin của nó mà giữ nguyên pipeline
Xn, Xm = Xtr.assign(satjob1=2.0), Xte.assign(satjob1=2.0)
print("Bỏ thông tin SATJOB1:", {k: round(float(v), 3) for k, v in scores(yte, clone(m).fit(Xn, ytr).predict_proba(Xm)[:, 1], .5).items()})
'''+s[j:]
r('from sklearn.base import clone\n','')
r('from sklearn.compose','from sklearn.base import clone\nfrom sklearn.compose')
open(p,'w',encoding='utf8',newline='\n').write(s)
E
time PYTHONIOENCODING=utf8 python -I final_analysis.py > run_out.txt 2> err.txt; cat run_out.txt; tail -20 err.txt
````

Kết quả:

````text
/usr/bin/bash: line 1: /dev/stdin: No such file or directory

real	0m41.363s
user	0m0.000s
sys	0m0.015s
1. LÀM SẠCH
Tệp gốc: (36805, 90)
4 năm: 7375
Làm thuê (WRKSLF=2): 6351
TRYNEWJB (0=không được hỏi, 8=không biết, 9=không trả lời): {0.0: 1205, 1.0: 953, 2.0: 1127, 3.0: 2999, 8.0: 27, 9.0: 40}
Mẫu cuối: 5079 người, 85 đặc trưng; tỷ lệ thiếu cao nhất: {'prestg80': 0.22, 'conrinc': 0.138, 'promtefr': 0.056, 'trdunion': 0.048, 'condemnd': 0.025}

2. THỐNG KÊ MÔ TẢ
Tỷ lệ 'có': 2080/5079 = 40.95% (có trọng số WTSSALL 41.43%)
  năm 2002: 626/1536 = 40.76% (có trọng số WTSSALL 40.75%)
  năm 2006: 600/1475 = 40.68% (có trọng số WTSSALL 40.54%)
  năm 2010: 432/1000 = 43.20% (có trọng số WTSSALL 44.22%)
  năm 2014: 422/1068 = 39.51% (có trọng số WTSSALL 40.99%)
SATJOB1=1 rất hài lòng: 507/2277 = 22.27% (có trọng số WTSSALL 23.14%)
SATJOB1=2 khá hài lòng: 1089/2216 = 49.14% (có trọng số WTSSALL 49.93%)
SATJOB1=3 không hài lòng lắm: 323/400 = 80.75% (có trọng số WTSSALL 82.32%)
SATJOB1=4 rất không hài lòng (Not at all): 159/179 = 88.83% (có trọng số WTSSALL 86.72%)
YEARSJOB < 1 năm (mã 0,25 và 0,75): 673/1173 = 57.37% (có trọng số WTSSALL 58.66%)
YEARSJOB >= 1 năm: 1398/3890 = 35.94% (có trọng số WTSSALL 35.99%)
Trung vị tuổi: 41 (n=5065)

3. CHIA 80/20 phân tầng theo nhãn x năm: train 4063 ('có' 40.95%), test 1016 ('có' 40.94%)
  Mốc đoán lớp đa số: CV AUC 0.5000 ± 0.0000  {}
  Logistic chỉ SATJOB1: CV AUC 0.7078 ± 0.0097  {}
  Logistic L2: CV AUC 0.8034 ± 0.0073  {'logisticregression__C': 0.003}
  Random Forest: CV AUC 0.8085 ± 0.0086  {'randomforestclassifier__min_samples_leaf': 3}
  HistGradientBoosting: CV AUC 0.8109 ± 0.0091  {'histgradientboostingclassifier__learning_rate': 0.03, 'histgradientboostingclassifier__max_iter': 200, 'histgradientboostingclassifier__max_leaf_nodes': 6}

4. KẾT QUẢ TẬP KIỂM TRA (dòng 1: ngưỡng 0,5; dòng 2: ngưỡng tối đa F1 chọn từ dự đoán ngoài-fold của train)
               model  nguong   acc  precision  recall    F1   AUC
  Mốc đoán lớp đa số   0.500 0.591      0.000   0.000 0.000 0.500
  Mốc đoán lớp đa số   0.409 0.409      0.409   1.000 0.581 0.500
Logistic chỉ SATJOB1   0.500 0.656      0.838   0.200 0.322 0.713
Logistic chỉ SATJOB1   0.492 0.668      0.570   0.769 0.655 0.713
         Logistic L2   0.500 0.732      0.714   0.577 0.638 0.802
         Logistic L2   0.328 0.697      0.593   0.827 0.691 0.802
       Random Forest   0.500 0.732      0.716   0.575 0.637 0.796
       Random Forest   0.385 0.693      0.599   0.757 0.669 0.796
HistGradientBoosting   0.500 0.741      0.717   0.608 0.658 0.812
HistGradientBoosting   0.370 0.727      0.638   0.774 0.699 0.812

MÔ HÌNH CHỌN (theo CV AUC, không nhìn tập kiểm tra): HistGradientBoosting
  ngưỡng 0.500 ma trận nhầm lẫn [[TN FP][FN TP]] = [[500, 100], [163, 253]]
  ngưỡng 0.370 ma trận nhầm lẫn [[TN FP][FN TP]] = [[417, 183], [94, 322]]
  KTC 95% bootstrap, ngưỡng 0,5: {'acc': [0.715, 0.769], 'recall': [0.559, 0.655], 'F1': [0.618, 0.695], 'AUC': [0.783, 0.839]}

5. HOÁN VỊ trên tập kiểm tra
          giam_AUC      sd
satjob1     0.0792  0.0066
yearsjob    0.0346  0.0080
jobsecok    0.0128  0.0027
age         0.0111  0.0035
race        0.0066  0.0030
jobfind1    0.0061  0.0019
conrinc     0.0034  0.0019
overwork    0.0028  0.0012
laidoff     0.0026  0.0008
fringeok    0.0021  0.0014
wrktype     0.0015  0.0006
trustman    0.0015  0.0015
Hệ số logistic chuẩn hóa lớn nhất (theo trị tuyệt đối)
num__satjob1        0.363
num__yearsjob      -0.286
num__age           -0.241
num__jobsecok       0.178
num__jobfind1      -0.174
cat__race_1.0      -0.159
num__proudemp       0.129
num__overwork      -0.116
num__born           0.103
num__laidoff       -0.103
cat__marital_5.0    0.100
cat__race_2.0       0.097

6. ĐỘ VỮNG
Train 2002-2010, test 2014: {'nguong': 0.5, 'acc': 0.741, 'precision': 0.705, 'recall': 0.59, 'F1': 0.643, 'AUC': 0.809}
Bỏ thông tin SATJOB1: {'nguong': 0.5, 'acc': 0.703, 'precision': 0.67, 'recall': 0.541, 'F1': 0.598, 'AUC': 0.787}

Thời gian: 40 giây
C:\Users\ad\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\sklearn\linear_model\_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
C:\Users\ad\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\sklearn\linear_model\_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
C:\Users\ad\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\sklearn\linear_model\_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
C:\Users\ad\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\sklearn\linear_model\_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
C:\Users\ad\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\sklearn\linear_model\_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
C:\Users\ad\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\sklearn\linear_model\_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
C:\Users\ad\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\sklearn\linear_model\_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
C:\Users\ad\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\sklearn\linear_model\_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
C:\Users\ad\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\sklearn\linear_model\_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
C:\Users\ad\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\sklearn\linear_model\_logistic.py:1556: FutureWarning: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead. Note that setting the new parameter alpha=1/C gives the same results as the old C. You can avoid this warning by setting alpha and leaving C to its default.
  warnings.warn(depr_msg, FutureWarning)
````

### Lệnh 9: `Bash`

{"description": "Drop an unmeasured feature, rerun, and remove my scratch files", "timeout": 600000}

````
cd C:/Users/ad/AppData/Local/Temp/claude/s/993816553257/scratchpad/agent5a_gss && sed -i 's/"hurtatwk": \[-1, 8, 9\], "prestg80": \[0\], /"hurtatwk": [-1, 8, 9], /; s/\[\.003, \.01, \.03, \.1, 1\]/[.001, .003, .01, .03, .1, 1]/; s/^NUMERIC = {  # biến số và mã thiếu của nó/NUMERIC = {  # biến số và mã thiếu của nó (bỏ PRESTG80: trống toàn bộ năm 2014)/' final_analysis.py
cat > c.py <<'E'
import sys,site; sys.path.append(site.getusersitepackages())
import pandas as pd
d=pd.read_stata(sys.argv[1]+'/data/NIOSH-QWL.dta',convert_categoricals=False,columns=['year','prestg80','wrkslf'])
print(d[d.wrkslf==2].groupby('year').prestg80.apply(lambda s:(s==0).mean()).tail(5))
E
python -I c.py "$PWD"
time PYTHONIOENCODING=utf8 python -I final_analysis.py > run_out.txt 2> err.txt; sed -n '1,8p;24,200p' run_out.txt; grep -c Error err.txt; rm -rf c.py chk.py look.py look.txt err.txt data; ls; cat final_analysis.py
````

Kết quả:

````text
year
2006.0    0.008160
2008.0    0.020966
2010.0    0.024534
2012.0    1.000000
2014.0    1.000000
Name: prestg80, dtype: float64

real	0m50.021s
user	0m0.000s
sys	0m0.015s
1. LÀM SẠCH
Tệp gốc: (36805, 89)
4 năm: 7375
Làm thuê (WRKSLF=2): 6351
TRYNEWJB (0=không được hỏi, 8=không biết, 9=không trả lời): {0.0: 1205, 1.0: 953, 2.0: 1127, 3.0: 2999, 8.0: 27, 9.0: 40}
Mẫu cuối: 5079 người, 84 đặc trưng; tỷ lệ thiếu cao nhất: {'conrinc': 0.138, 'promtefr': 0.056, 'trdunion': 0.048, 'condemnd': 0.025, 'fairearn': 0.018}

2. THỐNG KÊ MÔ TẢ
  Logistic chỉ SATJOB1: CV AUC 0.7078 ± 0.0097  {}
  Logistic L2: CV AUC 0.8033 ± 0.0070  {'logisticregression__C': 0.003}
  Random Forest: CV AUC 0.8087 ± 0.0114  {'randomforestclassifier__min_samples_leaf': 3}
  HistGradientBoosting: CV AUC 0.8107 ± 0.0085  {'histgradientboostingclassifier__learning_rate': 0.03, 'histgradientboostingclassifier__max_iter': 200, 'histgradientboostingclassifier__max_leaf_nodes': 6}

4. KẾT QUẢ TẬP KIỂM TRA (dòng 1: ngưỡng 0,5; dòng 2: ngưỡng tối đa F1 chọn từ dự đoán ngoài-fold của train)
               model  nguong   acc  precision  recall    F1   AUC
  Mốc đoán lớp đa số   0.500 0.591      0.000   0.000 0.000 0.500
  Mốc đoán lớp đa số   0.409 0.409      0.409   1.000 0.581 0.500
Logistic chỉ SATJOB1   0.500 0.656      0.838   0.200 0.322 0.713
Logistic chỉ SATJOB1   0.492 0.668      0.570   0.769 0.655 0.713
         Logistic L2   0.500 0.731      0.716   0.570 0.635 0.802
         Logistic L2   0.343 0.692      0.593   0.791 0.678 0.802
       Random Forest   0.500 0.734      0.725   0.565 0.635 0.801
       Random Forest   0.378 0.700      0.603   0.779 0.680 0.801
HistGradientBoosting   0.500 0.741      0.714   0.613 0.660 0.812
HistGradientBoosting   0.350 0.718      0.621   0.796 0.698 0.812

MÔ HÌNH CHỌN (theo CV AUC, không nhìn tập kiểm tra): HistGradientBoosting
  ngưỡng 0.500 ma trận nhầm lẫn [[TN FP][FN TP]] = [[498, 102], [161, 255]]
  ngưỡng 0.350 ma trận nhầm lẫn [[TN FP][FN TP]] = [[398, 202], [85, 331]]
  KTC 95% bootstrap, ngưỡng 0,5: {'acc': [0.716, 0.769], 'recall': [0.565, 0.657], 'F1': [0.622, 0.697], 'AUC': [0.784, 0.84]}

5. HOÁN VỊ trên tập kiểm tra
          giam_AUC      sd
satjob1     0.0801  0.0066
yearsjob    0.0336  0.0078
age         0.0114  0.0035
jobsecok    0.0114  0.0024
jobfind1    0.0065  0.0018
race        0.0063  0.0031
conrinc     0.0034  0.0021
overwork    0.0028  0.0012
laidoff     0.0027  0.0007
fringeok    0.0018  0.0013
trustman    0.0014  0.0015
wrktype     0.0013  0.0005
Hệ số logistic chuẩn hóa lớn nhất (theo trị tuyệt đối)
num__satjob1        0.365
num__yearsjob      -0.286
num__age           -0.241
num__jobsecok       0.178
num__jobfind1      -0.171
cat__race_1.0      -0.160
num__proudemp       0.129
num__overwork      -0.117
num__laidoff       -0.105
num__born           0.103
num__conrinc       -0.101
cat__marital_5.0    0.100

6. ĐỘ VỮNG
Train 2002-2010, test 2014: {'nguong': 0.5, 'acc': 0.744, 'precision': 0.722, 'recall': 0.573, 'F1': 0.639, 'AUC': 0.808}
Bỏ thông tin SATJOB1: {'nguong': 0.5, 'acc': 0.707, 'precision': 0.673, 'recall': 0.553, 'F1': 0.607, 'AUC': 0.787}

Thời gian: 49 giây
0
final_analysis.py
run_out.txt
stata_qwl.zip
"""GSS-QWL: dự đoán ý định tìm việc mới (TRYNEWJB) ở người làm thuê, 2002/2006/2010/2014.
Chạy: PYTHONIOENCODING=utf8 python -I final_analysis.py > run_out.txt"""
import site, sys
sys.path.append(site.getusersitepackages())
sys.stdout.reconfigure(encoding="utf8")  # python -I bỏ qua PYTHONIOENCODING
import time, zipfile
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, precision_recall_curve,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SEED, T0 = 42, time.time()
YEARS = [2002, 2006, 2010, 2014]

# Thang 1 chữ số: mã thiếu 0/8/9. TRYNWJBR (mã đảo của nhãn) và các biến đảo *R khác không được dùng.
ORDINAL = """satjob1 jobfind1 chngtme wrkhome famwkoff wkvsfam famvswk learnnew workfast workdiff overwork
knowwhat respect trustman safetywk safefrst teamsafe safehlth proudemp prodctiv wksmooth trdunion wkdecide
toofewwk promteok opdevel hlpequip haveinfo wkfreedm fringeok supcares condemnd promtefr cowrkint jobsecok
suphelp wrktime cowrkhlp manvsemp wkpraise fairearn health1 usedup stress localnum class
mustwork secondwk partteam hvylift handmove rincblls laidoff wkageism wkracism wksexism wkharsex wkharoth
backpain painarms wrkgovt sex born""".split()
NOMINAL = "wrkstat marital race wrktype wrksched waypaid region".split()
NUMERIC = {  # biến số và mã thiếu của nó (bỏ PRESTG80: trống toàn bộ năm 2014)
    "age": [98, 99], "yearsjob": [-1, 98, 99], "educ": [97, 98, 99], "childs": [9], "hrswrk": [98, 99],
    "moredays": [-1, 98, 99], "hrsrelax": [-1, 98, 99], "physhlth": [-1, 98, 99], "mntlhlth": [-1, 98, 99],
    "hlthdays": [-1, 98, 99], "hurtatwk": [-1, 8, 9], "babies": [9], "earnrs": [9],
    "conrinc": [0, 999998, 999999]}
NOM_MISS = {c: [0, 8, 9] for c in NOMINAL} | {"waypaid": [0, 98, 99], "race": [0], "marital": [9], "region": [0]}
FEATS = ORDINAL + list(NUMERIC) + NOMINAL

# ---------- 1. Đọc và làm sạch ----------
with zipfile.ZipFile(Path(__file__).parent / "stata_qwl.zip") as z, z.open("NIOSH-QWL.dta") as f:
    raw = pd.read_stata(f, convert_categoricals=False, columns=["year", "id", "wrkslf", "trynewjb", "wtssall"] + FEATS)
print("1. LÀM SẠCH\nTệp gốc:", raw.shape)
d = raw[raw.year.isin(YEARS)]; print("4 năm:", len(d))
d = d[d.wrkslf == 2]; print("Làm thuê (WRKSLF=2):", len(d))
print("TRYNEWJB (0=không được hỏi, 8=không biết, 9=không trả lời):", d.trynewjb.value_counts().sort_index().to_dict())
d = d[d.trynewjb.isin([1, 2, 3])].reset_index(drop=True)
assert not d.duplicated(["year", "id"]).any()
y = (d.trynewjb <= 2).astype(int)
X = d[FEATS].astype(float)
for c in FEATS:
    X[c] = X[c].mask(X[c].isin(NUMERIC.get(c) or NOM_MISS.get(c) or [0, 8, 9]))
assert X[ORDINAL].max().max() <= 7 and X.age.max() <= 89 and X.yearsjob.min() > 0
miss = X.isna().mean().sort_values(ascending=False)
print(f"Mẫu cuối: {len(d)} người, {len(FEATS)} đặc trưng; tỷ lệ thiếu cao nhất:", miss.head(5).round(3).to_dict())

# ---------- 2. Thống kê được hỏi ----------
def rate(m, name):
    w = d.wtssall[m]
    print(f"{name}: {y[m].sum()}/{m.sum()} = {y[m].mean():.2%} (có trọng số WTSSALL {np.average(y[m], weights=w):.2%})")
print("\n2. THỐNG KÊ MÔ TẢ")
allm = pd.Series(True, index=d.index)
rate(allm, "Tỷ lệ 'có'")
for t in YEARS: rate(d.year == t, f"  năm {t}")
for k, v in {1: "rất hài lòng", 2: "khá hài lòng", 3: "không hài lòng lắm", 4: "rất không hài lòng (Not at all)"}.items():
    rate(X.satjob1 == k, f"SATJOB1={k} {v}")
rate(X.yearsjob < 1, "YEARSJOB < 1 năm (mã 0,25 và 0,75)")
rate(X.yearsjob >= 1, "YEARSJOB >= 1 năm")
print(f"Trung vị tuổi: {X.age.median():.0f} (n={X.age.notna().sum()})")

# ---------- 3. Chia dữ liệu, so sánh mô hình bằng CV trên tập huấn luyện ----------
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=.2, random_state=SEED,
                                      stratify=d.year.astype(int).astype(str) + "_" + y.astype(str))
print(f"\n3. CHIA 80/20 phân tầng theo nhãn x năm: train {len(ytr)} ('có' {ytr.mean():.2%}), test {len(yte)} ('có' {yte.mean():.2%})")
cv = StratifiedKFold(5, shuffle=True, random_state=SEED)

def prep():
    num = make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler())
    cat = make_pipeline(SimpleImputer(strategy="most_frequent"), OneHotEncoder(handle_unknown="ignore", min_frequency=20))
    return ColumnTransformer([("num", num, ORDINAL + list(NUMERIC)), ("cat", cat, NOMINAL)])
only_sat = ColumnTransformer([("s", SimpleImputer(strategy="median"), ["satjob1"])])
models = {
    "Mốc đoán lớp đa số": (make_pipeline(prep(), DummyClassifier()), {}),
    "Logistic chỉ SATJOB1": (make_pipeline(only_sat, LogisticRegression()), {}),
    "Logistic L2": (make_pipeline(prep(), LogisticRegression(max_iter=3000)),
                    {"logisticregression__C": [.001, .003, .01, .03, .1, 1]}),
    "Random Forest": (make_pipeline(prep(), RandomForestClassifier(400, max_features="sqrt", random_state=SEED, n_jobs=-1)),
                      {"randomforestclassifier__min_samples_leaf": [3, 8, 15]}),
    "HistGradientBoosting": (make_pipeline(HistGradientBoostingClassifier(
                                 categorical_features=[c in NOMINAL for c in FEATS], early_stopping=False, random_state=SEED)),
                             {"histgradientboostingclassifier__learning_rate": [.03, .06],
                              "histgradientboostingclassifier__max_iter": [100, 200],
                              "histgradientboostingclassifier__max_leaf_nodes": [6, 15]}),
}
def scores(yt, p, t):
    h = p >= t
    return dict(nguong=t, acc=accuracy_score(yt, h), precision=precision_score(yt, h, zero_division=0),
                recall=recall_score(yt, h), F1=f1_score(yt, h), AUC=roc_auc_score(yt, p))
rows, fitted = [], {}
for name, (pipe, grid) in models.items():
    g = GridSearchCV(pipe, grid, scoring="roc_auc", cv=cv).fit(Xtr, ytr)
    m = g.best_estimator_
    oof = cross_val_predict(m, Xtr, ytr, cv=cv, method="predict_proba")[:, 1]
    pr, rc, th = precision_recall_curve(ytr, oof)
    t = th[np.argmax((2 * pr * rc / np.maximum(pr + rc, 1e-9))[:-1])]
    p = m.predict_proba(Xte)[:, 1]
    fitted[name] = (m, p, t, g.best_score_)
    print(f"  {name}: CV AUC {g.best_score_:.4f} ± {g.cv_results_['std_test_score'][g.best_index_]:.4f}  {g.best_params_}")
    rows += [dict(model=name, **scores(yte, p, .5)), dict(model=name, **scores(yte, p, t))]
print("\n4. KẾT QUẢ TẬP KIỂM TRA (dòng 1: ngưỡng 0,5; dòng 2: ngưỡng tối đa F1 chọn từ dự đoán ngoài-fold của train)")
print(pd.DataFrame(rows).round(3).to_string(index=False))

best = max(fitted, key=lambda k: fitted[k][3])
m, p, t, _ = fitted[best]
print(f"\nMÔ HÌNH CHỌN (theo CV AUC, không nhìn tập kiểm tra): {best}")
for th in (.5, t): print(f"  ngưỡng {th:.3f} ma trận nhầm lẫn [[TN FP][FN TP]] = {confusion_matrix(yte, p >= th).tolist()}")
rng, yv = np.random.default_rng(SEED), yte.to_numpy()
idx = [rng.integers(0, len(yv), len(yv)) for _ in range(1000)]
bs = pd.DataFrame([scores(yv[i], p[i], .5) for i in idx])
print("  KTC 95% bootstrap, ngưỡng 0,5:", {c: bs[c].quantile([.025, .975]).round(3).tolist() for c in ["acc", "recall", "F1", "AUC"]})

# ---------- 5. Đặc trưng quan trọng ----------
pi = permutation_importance(m, Xte, yte, scoring="roc_auc", n_repeats=15, random_state=SEED)
imp = pd.DataFrame({"giam_AUC": pi.importances_mean, "sd": pi.importances_std}, index=FEATS).nlargest(12, "giam_AUC")
print("\n5. HOÁN VỊ trên tập kiểm tra\n" + imp.round(4).to_string())
lr = fitted["Logistic L2"][0]
co = pd.Series(lr[-1].coef_[0], lr[0].get_feature_names_out())
print("Hệ số logistic chuẩn hóa lớn nhất (theo trị tuyệt đối)\n" + co.loc[co.abs().nlargest(12).index].round(3).to_string())

# ---------- 6. Độ vững ----------
print("\n6. ĐỘ VỮNG")
tr = d.year < 2014
q = clone(m).fit(X[tr], y[tr]).predict_proba(X[~tr])[:, 1]
print("Train 2002-2010, test 2014:", {k: round(float(v), 3) for k, v in scores(y[~tr], q, .5).items()})
# Đặt SATJOB1 thành hằng số = xóa thông tin của nó mà giữ nguyên pipeline
Xn, Xm = Xtr.assign(satjob1=2.0), Xte.assign(satjob1=2.0)
print("Bỏ thông tin SATJOB1:", {k: round(float(v), 3) for k, v in scores(yte, clone(m).fit(Xn, ytr).predict_proba(Xm)[:, 1], .5).items()})
print(f"\nThời gian: {time.time() - T0:.0f} giây")
````

### Lệnh 10: `SubagentHandback`

````
# Dự đoán ý định tìm việc mới (GSS-QWL 2002, 2006, 2010, 2014)

Mô hình tốt nhất là HistGradientBoosting, AUC 0,812 trên tập kiểm tra. Toàn bộ mã nằm trong tệp dưới đây, không chép vào báo cáo vì giới hạn 700 từ. Mã chạy hết 49 giây, seed 42.
- Mã: `C:/Users/ad/AppData/Local/Temp/claude/s/993816553257/scratchpad/agent5a_gss/final_analysis.py`
- Đầu ra: `C:/Users/ad/AppData/Local/Temp/claude/s/993816553257/scratchpad/agent5a_gss/run_out.txt`

## Số liệu được hỏi (không trọng số; trong ngoặc là có trọng số WTSSALL)
| Chỉ số | Kết quả |
|---|---|
| Người làm thuê có câu trả lời hợp lệ | **5.079** |
| Tỷ lệ "có" | **40,95%** (2.080/5.079; 41,43%) |
| "Có" ở nhóm rất hài lòng (SATJOB1=1) | **22,27%** (507/2.277; 23,14%) |
| "Có" ở nhóm rất không hài lòng (SATJOB1=4, "Not at all satisfied") | **88,83%** (159/179; 86,72%) |
| Trung vị tuổi | **41** (n=5.065) |
| "Có" ở người làm dưới 1 năm (YEARSJOB = 0,25 hoặc 0,75) | **57,37%** (673/1.173; 58,66%) |

Để so sánh, người làm từ 1 năm trở lên có tỷ lệ "có" là 35,94%.

## Làm sạch
1. Từ 36.805 dòng, giữ 4 năm được yêu cầu: còn 7.375.
2. Giữ người làm thuê (WRKSLF=2): còn 6.351. Bước này cần thiết vì người tự làm chủ cũng trả lời TRYNEWJB.
3. Bỏ 1.205 người không được hỏi (mã 0), 27 "không biết" và 40 "không trả lời": còn 5.079. Không có dòng trùng (năm, id).
4. Đổi mã thiếu của từng biến (0/8/9, -1/98/99, 999998...) thành NaN. Biến thiếu nhiều nhất là thu nhập CONRINC (13,8%).
5. **Loại TRYNWJBR**, vì đây là bản đảo mã của chính nhãn (khớp 100%) và sẽ gây rò rỉ. Các biến đảo mã "...R" khác cũng không dùng vì trùng thông tin.
6. Loại PRESTG80 vì trống toàn bộ năm 2014.

Còn 84 đặc trưng: điều kiện và thái độ công việc, sức khỏe, nhân khẩu, thu nhập.

## Cách chia
- 80/20, phân tầng theo nhãn × năm: 4.063 huấn luyện, 1.016 kiểm tra.
- Siêu tham số và mô hình được chọn bằng CV 5 phần trên tập huấn luyện, theo AUC.
- Điền khuyết và chuẩn hóa nằm trong pipeline, chỉ học từ phần huấn luyện. HistGradientBoosting tự xử lý NaN.

## Kết quả trên tập kiểm tra (ngưỡng 0,5)
| Mô hình | CV AUC | Độ chính xác (accuracy) | Độ nhạy | F1 | AUC |
|---|---|---|---|---|---|
| Đoán lớp đa số | 0,500 | 0,591 | 0,000 | 0,000 | 0,500 |
| Logistic chỉ SATJOB1 | 0,708 | 0,656 | 0,200 | 0,322 | 0,713 |
| Logistic L2 | 0,803 | 0,731 | 0,570 | 0,635 | 0,802 |
| Random Forest | 0,809 | 0,734 | 0,565 | 0,635 | 0,801 |
| **HistGradientBoosting (chọn)** | **0,811** | **0,741** | **0,613** | **0,660** | **0,812** |

- KTC 95% bootstrap của mô hình chọn: độ chính xác 0,716–0,769; độ nhạy 0,565–0,657; F1 0,622–0,697; AUC 0,784–0,840.
- Ba mô hình đầy đủ chênh nhau rất ít. Logistic là lựa chọn hợp lý nếu ưu tiên dễ giải thích.
- Với ngưỡng 0,35 (tối đa F1, chọn từ dự đoán ngoài-fold của tập huấn luyện), mô hình chọn đạt độ chính xác 0,718, độ nhạy 0,796, F1 0,698. Ngưỡng này hợp hơn nếu mục tiêu là không bỏ sót người muốn đi.

## Đặc trưng quan trọng nhất (mức giảm AUC khi hoán vị)
1. Hài lòng công việc SATJOB1: 0,080
2. Thâm niên YEARSJOB: 0,034
3. Tuổi: 0,011
4. An toàn việc làm JOBSECOK: 0,011
5. Mức dễ tìm việc tương đương JOBFIND1: 0,007
6. Chủng tộc: 0,006
7. Thu nhập: 0,003

Hệ số logistic cho cùng bốn biến đứng đầu: kém hài lòng, thâm niên ngắn, tuổi trẻ và việc kém ổn định đi cùng khả năng "có" cao hơn.

## Độ vững
- Huấn luyện 2002–2010, kiểm tra trên năm 2014: AUC 0,808, độ chính xác 0,744, F1 0,639. Mô hình ổn định theo thời gian.
- Xóa thông tin SATJOB1: AUC còn 0,787, nên mô hình không chỉ dựa vào biến này.

## Giới hạn
- Nhãn là **ý định tự khai**, không phải nghỉ việc thật. Dữ liệu cắt ngang nên kết quả là tương quan, không phải nhân quả.
- Mô hình không dùng trọng số khảo sát; KTC bỏ qua thiết kế chọn mẫu theo cụm.
- Tôi đã xem kết quả kiểm tra một lần trước khi bỏ PRESTG80 và thêm một giá trị C cho logistic. Mô hình được chọn không đổi, AUC vẫn 0,812.
- WRKSLF=2 còn gồm 194 người tự khai là nhà thầu độc lập ở WRKTYPE; tôi giữ lại.
- `python -I` bỏ qua PYTHONIOENCODING, nên mã tự đặt đầu ra UTF-8.
- Chưa làm: hiệu chỉnh xác suất, đánh giá công bằng theo chủng tộc và giới tính. Nên làm trước khi áp dụng cho cá nhân, vì chủng tộc và tuổi nằm trong đặc trưng.
````

Kết quả:

````text
{"success":true,"message":"Report delivered to your caller."}
````
