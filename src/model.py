"""Hàm dùng chung cho mô hình cảnh báo sớm."""
import duckdb
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score


def load_features(root, sample):
    path = root / "data" / "interim" / sample / "clean" / "bene_year.parquet"
    by = duckdb.connect().execute(f"SELECT * FROM read_parquet('{path.as_posix()}')").df()
    by["ip_cost"] = by[["medreimb_ip", "benres_ip", "pppymt_ip"]].sum(axis=1)
    by["op_cost"] = by[["medreimb_op", "benres_op", "pppymt_op"]].sum(axis=1)
    by["car_cost"] = by[["medreimb_car", "benres_car", "pppymt_car"]].sum(axis=1)
    by["total_cost"] = by.ip_cost + by.op_cost + by.car_cost + by.drug_total
    by["female"] = (by.sex == "2").astype(int)
    by["esrd_y"] = (by.esrd == "Y").astype(int)
    by["partd"] = by.has_partd.astype(int)
    return by


def flag_top(d, col, p=0.10):
    order = d.sort_values([col, "DESYNPUF_ID"], ascending=[False, True]).index
    f = pd.Series(False, index=d.index)
    f.loc[order[:int(np.ceil(p * len(d)))]] = True
    return f


def pair(by, y):
    a = by[by.yr == y].copy()
    b = by[by.yr == y + 1].copy()
    b["y_top"] = flag_top(b, "total_cost").astype(int)
    d = a.merge(b[["DESYNPUF_ID", "y_top"]], on="DESYNPUF_ID", how="inner")
    print(f"{y}->{y+1}: {len(a)} người, giữ {len(d)} (loại {len(a) - len(d)}), tỷ lệ nhãn dương {d.y_top.mean():.4f}")
    return d.reset_index(drop=True)


def metrics(y, s, p=0.10):
    k = int(np.ceil(p * len(y)))
    idx = np.argsort(-s, kind="stable")[:k]
    tp = y[idx].sum()
    return {"n": len(y), "base_rate": y.mean(), "recall@10%": tp / y.sum(),
            "precision@10%": tp / k, "lift@10%": (tp / k) / y.mean(),
            "PR-AUC": average_precision_score(y, s)}