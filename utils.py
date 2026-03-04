import pandas as pd

def ip_to_outs(ip):
    if ip is None:
        return 0
    whole = int(ip)
    frac = round((ip - whole) * 10)
    return whole * 3 + frac

def outs_to_ip(outs):
    if not outs:
        return 0.0
    whole = outs // 3
    rem = outs % 3
    return whole + rem / 10

def compute_metrics(df, outs_col="outs"):
    df = df.copy()
    df["IP"] = df[outs_col].apply(outs_to_ip)
    df["ERA"] = (df["er"] / df["IP"]).replace([pd.NA, 0], pd.NA) * 9
    df["WHIP"] = ((df["bb"] + df["h"]) / df["IP"]).replace([pd.NA, 0], pd.NA)
    df["BB9"] = (df["bb"] / df["IP"]).replace([pd.NA, 0], pd.NA) * 9
    df["K9"] = (df["k"] / df["IP"]).replace([pd.NA, 0], pd.NA) * 9
    df["KBB"] = (df["k"] / df["bb"].replace(0, pd.NA)).replace([pd.NA], pd.NA)
    if "big_innings" in df.columns:
        df["BigInningRate"] = (df["big_innings"] / df["IP"]).replace([pd.NA, 0], pd.NA) * 9
    return df