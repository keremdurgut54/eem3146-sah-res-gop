import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def evaluate_bid(df: pd.DataFrame, bid_col: str, penalty_rate: float = 0.05) -> dict:
    q_act = df["gen_mwh"].fillna(0.0).clip(lower=0.0).values
    q_bid = df[bid_col].fillna(0.0).clip(lower=0.0).values
    ptf = df["PTF"].fillna(0.0).values
    smf = df["SMF"].fillna(0.0).values
    p_pos = df["Pozitif Dengesizlik Fiyatı (TL/MWh)"].fillna(0.0).values
    p_neg = df["Negatif Dengesizlik Fiyatı (TL/MWh)"].fillna(0.0).values

    gop_rev = q_bid * ptf
    imb = q_act - q_bid
    imb_settle = np.where(imb >= 0.0, imb * p_pos, imb * p_neg)
    penalty = np.abs(imb) * np.maximum(ptf, smf) * penalty_rate
    net_rev = gop_rev + imb_settle - penalty

    return {
        "GOP_Geliri_M_TL": round(gop_rev.sum() / 1e6, 2),
        "Dengesizlik_Mahsup_M_TL": round(imb_settle.sum() / 1e6, 2),
        "Ceza_Tutari_M_TL": round(penalty.sum() / 1e6, 2),
        "Net_Gelir_M_TL": round(net_rev.sum() / 1e6, 2),
        "Mutlak_Dengesizlik_GWh": round(np.abs(imb).sum() / 1e3, 2),
        "MAE_MWh": round(float(np.mean(np.abs(q_act - q_bid))), 2),
        "RMSE_MWh": round(float(np.sqrt(np.mean((q_act - q_bid) ** 2))), 2),
    }


def main():
    df = pd.read_csv("data/sah_res_2025_birlesik_veri.csv")
    df["dt"] = pd.to_datetime(df["dt"])
    df = df.sort_values("dt").reset_index(drop=True)
    df["hour"] = df["dt"].dt.hour

    df["lag_48h"] = df["gen_mwh"].shift(48)
    df["lag_168h"] = df["gen_mwh"].shift(168)
    df["hod_mean_14d"] = df.groupby("hour")["gen_mwh"].transform(
        lambda s: s.shift(2).rolling(14, min_periods=1).mean()
    )
    df["hod_std_14d"] = df.groupby("hour")["gen_mwh"].transform(
        lambda s: s.shift(2).rolling(14, min_periods=2).std().fillna(10.0)
    )

    df["pred_gen"] = (
        0.55 * df["hod_mean_14d"].fillna(df["gen_mwh"].expanding().mean().shift(1).fillna(df["gen_mwh"].iloc[0]))
        + 0.25 * df["lag_48h"].fillna(df["hod_mean_14d"]).fillna(0.0)
        + 0.20 * df["lag_168h"].fillna(df["lag_48h"]).fillna(0.0)
    ).clip(lower=0.0)

    ptf_est = df["PTF"].shift(48).rolling(14 * 24, min_periods=24).mean().bfill().values
    smf_est = df["SMF"].shift(48).rolling(14 * 24, min_periods=24).mean().bfill().values
    ppos_est = df["Pozitif Dengesizlik Fiyatı (TL/MWh)"].shift(48).rolling(14 * 24, min_periods=24).mean().bfill().values
    pneg_est = df["Negatif Dengesizlik Fiyatı (TL/MWh)"].shift(48).rolling(14 * 24, min_periods=24).mean().bfill().values

    mu = df["pred_gen"].values
    sigma = np.clip(df["hod_std_14d"].values, 5.0, 45.0)
    pen_rate = 0.05

    rng = np.random.default_rng(42)
    z = rng.standard_normal((len(df), 200))
    q_scen = np.clip(mu[:, None] + sigma[:, None] * z, 0.0, None)

    k_grid = np.linspace(-0.6, 0.6, 25)
    opt_bids = np.zeros(len(df))
    for i in range(len(df)):
        cand = np.clip(mu[i] + k_grid * sigma[i], 0.0, None)
        imb_s = q_scen[i][None, :] - cand[:, None]
        settle_s = np.where(imb_s >= 0.0, imb_s * ppos_est[i], imb_s * pneg_est[i])
        pen_s = np.abs(imb_s) * max(ptf_est[i], smf_est[i]) * pen_rate
        payoff = cand[:, None] * ptf_est[i] + settle_s - pen_s
        opt_bids[i] = cand[np.argmax(payoff.mean(axis=1))]

    df["bid_base"] = df["lag_48h"].fillna(df["pred_gen"]).clip(lower=0.0)
    df["bid_point"] = df["pred_gen"].clip(lower=0.0)
    df["bid_opt"] = opt_bids

    rows = []
    for label, col in [
        ("Baz Senaryo (48s Gecikmeli)", "bid_base"),
        ("Nokta Tahmin Teklifi", "bid_point"),
        ("Optimize Edilmiş Teklif", "bid_opt"),
    ]:
        rows.append({"Strateji": label, **evaluate_bid(df, col, penalty_rate=pen_rate)})

    summary = pd.DataFrame(rows)
    print(summary.to_string(index=False))
    summary.to_csv("results/ozet_karsilastirma_tablosu.csv", index=False)
    df.to_csv("results/sah_res_2025_saatlik_sonuclar.csv", index=False)


if __name__ == "__main__":
    main()
