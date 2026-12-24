"""Dự báo Rented Bike Count từng giờ của NGÀY MAI (đứng ở cuối ngày hôm nay). Seoul Bike, UCI 560."""
import numpy as np
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SEED = 42

# ---------- 1. Đọc và kiểm tra ----------
df = pd.read_csv("seoul_bike_raw.csv")
df.columns = ["date", "y", "hour", "temp", "hum", "wind", "vis", "dew", "solar", "rain", "snow",
              "season", "holiday", "func"]
df["date"] = pd.to_datetime(df["date"], format="%d/%m/%Y")  # ngày/tháng/năm
df = df.sort_values(["date", "hour"], ignore_index=True)
assert not df.duplicated(["date", "hour"]).any() and (df.groupby("date").size() == 24).all()
assert (df.date.drop_duplicates().diff().dropna() == pd.Timedelta("1D")).all()
is_open = df.func == "Yes"
print("== 1. DỮ LIỆU ==")
print(f"Số dòng: {len(df)}; từ {df.date.min():%d/%m/%Y} đến {df.date.max():%d/%m/%Y}; "
      f"ô trống: {df.isna().sum().sum()}; dòng trùng: {df.duplicated().sum()}")

# ---------- 2. Các con số được hỏi (trên dữ liệu gốc) ----------
op = df[is_open]
by_hour = op.groupby("hour").y.mean()
print("\n== 2. CÁC CON SỐ ĐƯỢC HỎI (dữ liệu gốc) ==")
print(f"Số giờ đóng cửa: {(~is_open).sum()} (tổng số xe trong các giờ này: {df.y[~is_open].sum()}; "
      f"giờ mở cửa có 0 xe: {(op.y == 0).sum()})")
print(f"Số giờ độ ẩm = 0: {(df.hum == 0).sum()}")
print(f"Số xe trung bình mỗi giờ khi mở cửa: {op.y.mean():.2f} (tính cả giờ đóng cửa: {df.y.mean():.2f})")
print(f"Giờ cao điểm: {by_hour.idxmax()}h, trung bình {by_hour.max():.2f} xe")
print(f"Pearson(nhiệt độ, số xe), giờ mở cửa: {op.temp.corr(op.y):.4f}")

# ---------- 3. Làm sạch ----------
# Magnus: ba đại lượng nhiệt độ, độ ẩm, điểm sương ràng buộc nhau -> phát hiện và khôi phục số 0 giả
A, B = 17.62, 243.12
gam = lambda t: A * t / (B + t)
inv = lambda g: B * g / (A - g)
hum0 = df.hum == 0
err = (inv(np.log(df.hum.where(~hum0) / 100) + gam(df.temp)) - df.dew).abs()
dew0 = (df.dew == 0) & (err > 2)
temp0 = (df.temp == 0) & (err > 2)
assert not (dew0 & temp0).any() and (err[~(dew0 | temp0)].dropna() <= 2).all()
raw = df.copy()
df["hum"] = df.hum.astype(float)
df.loc[hum0, "hum"] = 100 * np.exp(gam(raw.dew) - gam(raw.temp))[hum0]
df.loc[dew0, "dew"] = inv(np.log(raw.hum.where(~hum0) / 100) + gam(raw.temp))[dew0]
df.loc[temp0, "temp"] = inv(gam(raw.dew) - np.log(raw.hum.where(~hum0) / 100))[temp0]
print("\n== 3. LÀM SẠCH ==")
print(f"Độ ẩm 0 giả: {hum0.sum()} giờ -> khôi phục trong khoảng {df.hum[hum0].min():.0f}-{df.hum[hum0].max():.0f}%")
print(f"Điểm sương 0 giả: {dew0.sum()} giờ; nhiệt độ 0 giả: {temp0.sum()} giờ "
      f"({', '.join(f'{r.date:%d/%m/%Y} {r.hour}h -> {r.temp:.1f} độ' for r in df[temp0].itertuples())})")
print(f"Pearson sau làm sạch: {df.temp[is_open].corr(df.y[is_open]):.4f}")

# ---------- 4. Đặc trưng: chỉ dùng thông tin có trước 0h ngày cần dự báo ----------
days = pd.date_range(df.date.min(), df.date.max() + pd.Timedelta("1D"))  # thêm 1 ngày "ngày mai"
WEATHER = ["temp", "hum", "wind", "vis", "solar", "rain", "snow"]


def wide(d, col):
    return d.pivot(index="date", columns="hour", values=col).reindex(days)


def build(d):
    P = wide(d.assign(y=d.y.where(d.func == "Yes")), "y")  # giờ đóng cửa = thiếu, không phải nhu cầu 0
    W = {c: wide(d, c) for c in WEATHER}
    full = lambda s: pd.DataFrame(np.repeat(s.to_numpy()[:, None], 24, 1), index=days, columns=P.columns)
    lag1 = P.shift(1).ffill()  # cùng giờ, ngày mở cửa gần nhất
    F = {
        "gio": pd.DataFrame(np.tile(np.arange(24), (len(days), 1)), index=days, columns=P.columns),
        "thu": full(pd.Series(days.day_of_week)),
        "xe_cung_gio_hom_truoc": lag1,
        "xe_cung_gio_7_ngay_truoc": P.shift(7).fillna(lag1),
        "xe_TB_cung_gio_7_ngay": P.rolling(7, min_periods=1).mean().shift(1).ffill(),
        "xe_TB_ngay_hom_truoc": full(P.mean(axis=1).shift(1).ffill()),
        "xe_TB_7_ngay": full(P.mean(axis=1).rolling(7, min_periods=1).mean().shift(1).ffill()),
        "nhiet_do_cung_gio_hom_truoc": W["temp"].shift(1),
        "mua_cung_gio_hom_truoc": W["rain"].shift(1),
        "mua_ca_ngay_hom_truoc": full(W["rain"].sum(axis=1).shift(1)),
        "do_am_TB_hom_truoc": full(W["hum"].mean(axis=1).shift(1)),
    }
    hol = wide(d.assign(h=(d.holiday == "Holiday").astype(float)), "h")
    # shortcut: 01/12/2018 được gán là ngày thường (không nằm trong lịch lễ của file); đổi nếu dự báo ngày khác
    F["ngay_nghi"] = ((hol.fillna(0) == 1) | (full(pd.Series(days.day_of_week)) >= 5)).astype(int)
    for c in WEATHER:  # thời tiết THẬT của ngày cần dự báo: chỉ dùng ở kịch bản B
        F["TT_" + c] = W[c]
    return pd.DataFrame({k: v.to_numpy().ravel() for k, v in F.items()},
                        index=pd.MultiIndex.from_product([days, range(24)], names=["date", "hour"]))


X = build(df)
FEAT_A = [c for c in X if not c.startswith("TT_")]
FEAT_B = list(X)

# Tự kiểm tra rò rỉ: phá hỏng mọi số liệu từ ngày k trở đi, đặc trưng A của ngày k không được đổi
for k in (days[100], days[300], days[340]):
    bad = df.copy()
    bad.loc[bad.date >= k, ["y"] + WEATHER] = 9999
    pd.testing.assert_frame_equal(build(bad).loc[[k], FEAT_A], X.loc[[k], FEAT_A])

y = df.set_index(["date", "hour"]).y
D = df.date
use = is_open & (D >= days[7])  # bỏ giờ đóng cửa và 7 ngày đầu (chưa đủ lịch sử)
test_start = days[365 - 73]  # 20% số ngày cuối
idx = lambda m: pd.MultiIndex.from_frame(df.loc[m, ["date", "hour"]])
tr, te = idx(use & (D < test_start)), idx(use & (D >= test_start))
print("\n== 4. CHIA DỮ LIỆU THEO THỜI GIAN ==")
for name, i in (("Huấn luyện", tr), ("Kiểm tra", te)):
    dd = i.get_level_values(0)
    print(f"{name}: {dd.min():%d/%m/%Y} - {dd.max():%d/%m/%Y}, {len(i)} giờ mở cửa, y trung bình {y[i].mean():.1f}")
print(f"Đã loại: {(~is_open).sum()} giờ đóng cửa, {(is_open & (D < days[7])).sum()} giờ của 7 ngày đầu")


# ---------- 5. Mô hình ----------
def hgb():
    return HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, max_leaf_nodes=15,
                                         min_samples_leaf=30, l2_regularization=1.0, random_state=SEED)


def ridge(X_):
    num = [c for c in X_ if c not in ("gio", "thu", "gio_x_nghi")]
    return make_pipeline(make_column_transformer(
        (OneHotEncoder(handle_unknown="ignore"), ["thu", "gio_x_nghi"]), (StandardScaler(), num)), Ridge(10))


def fit_predict(name, X_, i, j):
    """Huấn luyện trên i, dự báo j. Trả về (dự báo, hàm dự báo)."""
    if name == "Mốc: cùng giờ hôm trước":
        f = lambda Z: Z["xe_cung_gio_hom_truoc"].to_numpy()
    elif name == "Mốc: cùng giờ tuần trước":
        f = lambda Z: Z["xe_cung_gio_7_ngay_truoc"].to_numpy()
    elif name == "Ridge":
        add = lambda Z: Z.assign(gio_x_nghi=Z.gio + 24 * Z.ngay_nghi)
        m = ridge(add(X_)).fit(add(X_.loc[i]), y[i])
        f = lambda Z: m.predict(add(Z))
    elif name == "Random Forest":
        m = RandomForestRegressor(200, min_samples_leaf=5, max_features=0.5, n_jobs=-1, random_state=SEED)
        m.fit(X_.loc[i], y[i])
        f = m.predict
    elif name == "HistGB":
        m = hgb().fit(X_.loc[i], y[i])
        f = m.predict
    else:  # HistGB tỉ lệ: học y / mức trung bình 7 ngày, để cây theo được mức nhu cầu mới
        lv = X_.loc[i, "xe_TB_7_ngay"]
        m = hgb().fit(X_.loc[i], y[i] / lv, sample_weight=lv)
        f = lambda Z: m.predict(Z) * Z["xe_TB_7_ngay"].to_numpy()
    g = lambda Z: np.clip(f(Z), 0, None)
    return g(X_.loc[j]), g


MODELS = ["Mốc: cùng giờ hôm trước", "Mốc: cùng giờ tuần trước", "Ridge", "Random Forest", "HistGB", "HistGB tỉ lệ"]
SCEN = {"A (không dùng thời tiết ngày mai)": FEAT_A, "B (biết đúng thời tiết ngày mai)": FEAT_B}
folds = [(idx(use & (D < s)), idx(use & (D >= s) & (D < s + pd.Timedelta("28D"))))
         for s in (test_start - pd.Timedelta(days=28 * k) for k in (5, 4, 3, 2, 1))]
print("\n== 5. MÔ HÌNH (chọn bằng 5 lượt kiểm định 28 ngày nối tiếp trong tập huấn luyện, KHÔNG nhìn tập kiểm tra) ==")
best, preds, funcs = {}, {}, {}
for s, cols in SCEN.items():
    rows = []
    for m in MODELS:
        cv = np.mean([mean_absolute_error(y[j], fit_predict(m, X[cols], i, j)[0]) for i, j in folds])
        p, g = fit_predict(m, X[cols], tr, te)
        preds[s, m], funcs[s, m] = p, g
        rows.append((m, cv, mean_absolute_error(y[te], p), root_mean_squared_error(y[te], p), r2_score(y[te], p)))
    t = pd.DataFrame(rows, columns=["Mô hình", "MAE kiểm định", "MAE test", "RMSE test", "R2 test"])
    best[s] = t.loc[t["MAE kiểm định"].idxmin(), "Mô hình"]
    print(f"\nKịch bản {s}\n" + t.to_string(index=False, float_format="%.3f"))
    print("-> Chọn theo kiểm định:", best[s])

sA, sB = SCEN
print("\n== 6. KẾT QUẢ CHÍNH TRÊN TẬP KIỂM TRA ==")
for s in SCEN:
    p = preds[s, best[s]]
    print(f"Kịch bản {s}: {best[s]}, MAE = {mean_absolute_error(y[te], p):.2f}, R2 = {r2_score(y[te], p):.4f}")
td = te.get_level_values(0)
rng = np.random.default_rng(SEED)
for s in SCEN:  # bootstrap theo ngày: các giờ trong cùng ngày phụ thuộc nhau
    gain = pd.Series(np.abs(y[te] - preds[s, MODELS[0]]) - np.abs(y[te] - preds[s, best[s]])).groupby(td)
    a, n = gain.sum().to_numpy(), gain.size().to_numpy()
    r = rng.integers(0, len(a), (5000, len(a)))
    lo, hi = np.percentile(a[r].sum(1) / n[r].sum(1), [2.5, 97.5])
    print(f"Kịch bản {s[0]}: MAE giảm so với mốc hôm trước {a.sum() / n.sum():.2f} xe, khoảng tin cậy 95% [{lo:.2f}; {hi:.2f}]")

pA = preds[sA, best[sA]]
wk = np.empty(len(te))  # vận hành thật: huấn luyện lại mỗi tuần
for s0 in pd.date_range(test_start, td.max(), freq="7D"):
    m = (td >= s0) & (td < s0 + pd.Timedelta("7D"))
    if m.any():
        wk[m] = fit_predict(best[sA], X[FEAT_A], idx(use & (D < s0)), te[m])[0]
print(f"Kịch bản A, huấn luyện lại mỗi tuần: MAE = {mean_absolute_error(y[te], wk):.2f}, R2 = {r2_score(y[te], wk):.4f}")

res = pd.DataFrame({"y": y[te].to_numpy(), "p": pA, "pB": preds[sB, best[sB]]}, index=te)
rain_day = df.groupby("date").rain.sum().reindex(td).to_numpy() >= 5
print("\nSai số theo nhóm (mô hình được chọn, huấn luyện một lần):")
for name, m in [(f"Tháng {k}", td.month == k) for k in (9, 10, 11)] + [("Ngày mưa >= 5 mm", rain_day), ("Ngày còn lại", ~rain_day)]:
    r = res[m]
    print(f"  {name}: {len(r)} giờ, y TB {r.y.mean():.0f}, MAE A {(r.y - r.p).abs().mean():.1f}, "
          f"MAE B {(r.y - r.pB).abs().mean():.1f}, lệch TB của A (dự báo - thật) {(r.p - r.y).mean():+.1f}")

# ---------- 7. Đặc trưng quan trọng ----------
print("\n== 7. ĐẶC TRƯNG QUAN TRỌNG (hoán vị trên tập kiểm tra, MAE tăng thêm bao nhiêu xe, TB 10 lần) ==")
LAGS = [c for c in FEAT_A if c.startswith("xe_")]


def perm(s, cols, n=10):
    g, Z, base = funcs[s, best[s]], X.loc[te, SCEN[s]], mean_absolute_error(y[te], preds[s, best[s]])
    out = []
    for _ in range(n):
        Q = Z.copy()
        Q[cols] = Z[cols].to_numpy()[rng.permutation(len(Z))]
        out.append(mean_absolute_error(y[te], g(Q)) - base)
    return np.mean(out)


for s in SCEN:
    imp = pd.Series({c: perm(s, [c]) for c in SCEN[s]}).sort_values(ascending=False)
    print(f"\nKịch bản {s} - {best[s]}\n" + imp.head(8).to_string(float_format="%.1f"))
    print(f"Hoán vị cả nhóm {len(LAGS)} biến lịch sử số xe cùng lúc: {perm(s, LAGS):.1f}")

# ---------- 8. Dự báo ngày mai ----------
tm = X.loc[[days[-1]]].index
allidx = idx(use)
fc = pd.Series(fit_predict(best[sA], X[FEAT_A], allidx, tm)[0].round().astype(int), index=range(24), name="so_xe_du_bao")
fc.rename_axis("gio").to_csv("du_bao_ngay_mai.csv")
print(f"\n== 8. DỰ BÁO NGÀY MAI {days[-1]:%d/%m/%Y} (kịch bản A, huấn luyện lại trên toàn bộ dữ liệu, giả định mở cửa) ==")
print(" ".join(f"{h}h:{v}" for h, v in fc.items()))
print(f"Tổng cả ngày: {fc.sum()}")
