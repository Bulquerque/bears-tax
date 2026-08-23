"""The Bears Tax — independent replication of Warren Sharp's penalty claims.

Question: over 2022-2025, were Chicago Bears opponents penalized less than any
other team's opponents, and did the Bears themselves get the league's least
penalty help -- and does the gap survive rate normalization and the obvious
play-style confounders?

Unit of analysis: one accepted penalty, attributed to the team that committed
it, within a regular-season game involving the team in question.

Source: nflverse-data pbp release (nflfastR parse of NFL GSIS play-by-play).
Known limitation: nflfastR records ONE penalty per play, so offsetting /
double-flag plays are undercounted identically for every team.
"""
import json, pathlib
import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).parent
YEARS = [2022, 2023, 2024, 2025]
COLS = ["game_id","season","season_type","home_team","away_team","posteam","defteam",
        "play_type","penalty","penalty_team","penalty_yards","penalty_type",
        "first_down_penalty","pass_attempt","rush_attempt","air_yards","qb_dropback","sack"]

frames = []
for yr in YEARS:
    d = pd.read_parquet(HERE/f"data/play_by_play_{yr}.parquet", columns=COLS)
    d = d[d.season_type == "REG"]
    frames.append(d)
pbp = pd.concat(frames, ignore_index=True)
pbp["penalty_yards"] = pbp["penalty_yards"].fillna(0)

# One row per (game, team) so each game contributes to both participants.
games = pbp[["game_id","season","home_team","away_team"]].drop_duplicates("game_id")
long = pd.concat([
    games.assign(team=games.home_team, opp=games.away_team),
    games.assign(team=games.away_team, opp=games.home_team),
], ignore_index=True)[["game_id","season","team","opp"]]

TEAMS = sorted(long.team.unique())
flags = pbp[pbp.penalty == 1]

def per_team(df, value=None, label=""):
    """Sum a penalty measure for/against each team across the games they played."""
    m = df.merge(long, on="game_id")
    v = df[value] if value else None
    m["_v"] = 1.0 if value is None else m[value]
    own = m[m.penalty_team == m.team].groupby("team")._v.sum()
    opp = m[m.penalty_team == m.opp].groupby("team")._v.sum()
    return own.reindex(TEAMS).fillna(0), opp.reindex(TEAMS).fillna(0)

out = {"meta": {
    "seasons": YEARS, "scope": "regular season only",
    "games": int(long.game_id.nunique()),
    "source": "nflverse-data pbp release (nflfastR / NFL GSIS)",
    "retrieved": "2026-08-23",
}}

# ---- 1. four-year totals -------------------------------------------------
own_yds, opp_yds = per_team(flags, "penalty_yards")
own_n,   opp_n   = per_team(flags)
net = opp_yds - own_yds
gp = long.groupby("team").size().reindex(TEAMS)

# first downs awarded via penalty, to each team's own offense and to its opponents
fd = pbp[pbp.first_down_penalty == 1]
fdm = fd.merge(long, on="game_id")
fd_own = fdm[fdm.posteam == fdm.team].groupby("team").size().reindex(TEAMS).fillna(0)
fd_opp = fdm[fdm.posteam == fdm.opp].groupby("team").size().reindex(TEAMS).fillna(0)

# offensive plays run by each team and by its opponents (rate denominators)
plays = pbp[pbp.play_type.isin(["pass","run"])]
pm = plays.merge(long, on="game_id")
plays_own = pm[pm.posteam == pm.team].groupby("team").size().reindex(TEAMS)
plays_opp = pm[pm.posteam == pm.opp].groupby("team").size().reindex(TEAMS)
snaps_opp = pm[(pm.posteam == pm.opp) | (pm.defteam == pm.opp)].groupby("team").size().reindex(TEAMS)

four = pd.DataFrame({
    "team": TEAMS, "games": gp.values,
    "opp_pen_yds": opp_yds.values, "own_pen_yds": own_yds.values, "net_pen_yds": net.values,
    "opp_pen_n": opp_n.values, "own_pen_n": own_n.values,
    "fd_via_pen_own": fd_own.values, "fd_via_pen_opp": fd_opp.values,
    "opp_plays": plays_opp.values, "own_plays": plays_own.values,
    "opp_snaps": snaps_opp.values,
})
four["opp_pen_per_g"]  = four.opp_pen_n / four.games
four["opp_yds_per_g"]  = four.opp_pen_yds / four.games
four["fd_own_per_g"]   = four.fd_via_pen_own / four.games
four["fd_opp_per_g"]   = four.fd_via_pen_opp / four.games
# rate control: opponent flags per 100 snaps the opponent was on the field for
four["opp_pen_per_100"] = 100 * four.opp_pen_n / four.opp_snaps
four["own_pen_per_100"] = 100 * four.own_pen_n / four.opp_snaps

def rank_asc(s):  # 1 = fewest
    return s.rank(method="min").astype(int)

for c in ["opp_pen_yds","opp_pen_n","fd_via_pen_own","net_pen_yds","opp_pen_per_100","opp_yds_per_g"]:
    four[f"rk_{c}"] = rank_asc(four[c])
four["rk_fd_via_pen_opp_most"] = four.fd_via_pen_opp.rank(method="min", ascending=False).astype(int)

out["four_year"] = four.round(3).to_dict(orient="records")

# ---- 2. per-season opponent penalty yards + Bears rank --------------------
season_rows, chi_season = [], []
for yr in YEARS:
    f = flags[flags.season == yr]
    l = long[long.season == yr]
    m = f.merge(l, on="game_id")
    o = m[m.penalty_team == m.opp].groupby("team").penalty_yards.sum().reindex(TEAMS).fillna(0)
    w = m[m.penalty_team == m.team].groupby("team").penalty_yards.sum().reindex(TEAMS).fillna(0)
    r = o.rank(method="min").astype(int)
    season_rows.append({"season": yr, "league_mean": round(float(o.mean()),1),
                        "values": {t: float(o[t]) for t in TEAMS}})
    chi_season.append({"season": yr, "opp_pen_yds": float(o["CHI"]), "rank": int(r["CHI"]),
                       "own_pen_yds": float(w["CHI"]), "net": float(o["CHI"]-w["CHI"]),
                       "league_mean": round(float(o.mean()),1)})
out["by_season"] = season_rows
out["chi_by_season"] = chi_season

# ---- 3. penalty-type detail, Bears games ---------------------------------
TYPES = ["Defensive Pass Interference","Roughing the Passer","Unnecessary Roughness",
         "Offensive Holding","Defensive Holding","Illegal Contact","Face Mask",
         "Offensive Pass Interference","Illegal Use of Hands"]
type_rows = []
for t in TYPES:
    ft = flags[flags.penalty_type == t]
    o_n, p_n = per_team(ft)          # o_n = committed BY team, p_n = committed by its opponents
    rk_opp = p_n.rank(method="min").astype(int)
    rk_own_most = o_n.rank(method="min", ascending=False).astype(int)
    type_rows.append({
        "type": t,
        "chi_by_opp": float(p_n["CHI"]), "chi_by_opp_rank_fewest": int(rk_opp["CHI"]),
        "chi_committed": float(o_n["CHI"]), "chi_committed_rank_most": int(rk_own_most["CHI"]),
        "league_mean_by_opp": round(float(p_n.mean()),1),
        "by_opp_all": {tm: float(p_n[tm]) for tm in TEAMS},
    })
out["penalty_types"] = type_rows

# ---- 4. roughing the passer, directional ---------------------------------
rtp = flags[flags.penalty_type == "Roughing the Passer"]
rm = rtp.merge(long, on="game_id")
# on the team's own QB: opponent committed it while the team had the ball
on_own_qb = rm[(rm.penalty_team == rm.opp) & (rm.posteam == rm.team)].groupby("team").size().reindex(TEAMS).fillna(0)
by_team    = rm[rm.penalty_team == rm.team].groupby("team").size().reindex(TEAMS).fillna(0)
out["roughing"] = {
    "on_own_qb": {t: int(on_own_qb[t]) for t in TEAMS},
    "committed": {t: int(by_team[t]) for t in TEAMS},
    "chi_on_own_qb_rank_fewest": int(on_own_qb.rank(method="min")["CHI"]),
    "chi_committed_rank_most": int(by_team.rank(method="min", ascending=False)["CHI"]),
}

# ---- 5. confounder controls ----------------------------------------------
# (a) deep passing drives DPI. Do the Bears throw deep less than average?
dp = pbp[(pbp.play_type == "pass") & pbp.air_yards.notna()]
deep = dp.groupby("posteam").apply(lambda g: pd.Series({
    "att": len(g), "deep_att": int((g.air_yards >= 20).sum()),
    "deep_rate": float((g.air_yards >= 20).mean()), "mean_ay": float(g.air_yards.mean()),
}), include_groups=False).reindex(TEAMS)
# opponent deep rate when facing each team (i.e. how much the Bears' D was thrown deep on)
dpm = dp.merge(long, on="game_id")
opp_deep = dpm[dpm.posteam == dpm.opp].groupby("team").apply(lambda g: pd.Series({
    "opp_att": len(g), "opp_deep_rate": float((g.air_yards >= 20).mean()),
}), include_groups=False).reindex(TEAMS)
# (b) dropbacks + sacks: fewer dropbacks = fewer roughing chances
db = pbp[pbp.qb_dropback == 1]
dbm = db.merge(long, on="game_id")
db_own = dbm[dbm.posteam == dbm.team].groupby("team").size().reindex(TEAMS)
sk = pbp[pbp.sack == 1].merge(long, on="game_id")
sk_taken = sk[sk.posteam == sk.team].groupby("team").size().reindex(TEAMS).fillna(0)

conf = pd.DataFrame({
    "team": TEAMS,
    "deep_att": deep.deep_att.values, "deep_rate": deep.deep_rate.values,
    "mean_air_yards": deep.mean_ay.values,
    "opp_deep_rate": opp_deep.opp_deep_rate.values,
    "dropbacks": db_own.values, "sacks_taken": sk_taken.values,
    "dpi_drawn": [float(next(r for r in type_rows if r["type"]=="Defensive Pass Interference")["by_opp_all"][t]) for t in TEAMS],
    "rtp_drawn": [int(on_own_qb[t]) for t in TEAMS],
})
conf["dpi_per_100_deep"] = 100 * conf.dpi_drawn / conf.deep_att
conf["rtp_per_1000_db"]  = 1000 * conf.rtp_drawn / conf.dropbacks
out["confounders"] = conf.round(4).to_dict(orient="records")

# correlations: does deep-throw volume explain DPI drawn?
from scipy import stats
r1 = stats.pearsonr(conf.deep_att, conf.dpi_drawn)
r2 = stats.pearsonr(conf.dropbacks, conf.rtp_drawn)
# residual: DPI drawn vs what deep volume predicts
sl, ic, rv, pv, se = stats.linregress(conf.deep_att, conf.dpi_drawn)
conf["dpi_expected"] = ic + sl * conf.deep_att
conf["dpi_residual"] = conf.dpi_drawn - conf.dpi_expected
out["regression"] = {
    "dpi_vs_deep_att": {"r": round(float(r1.statistic),3), "p": float(r1.pvalue),
                        "r2": round(float(rv**2),3), "slope": round(float(sl),4), "intercept": round(float(ic),2)},
    "rtp_vs_dropbacks": {"r": round(float(r2.statistic),3), "p": float(r2.pvalue)},
    "chi_dpi_actual": float(conf.loc[conf.team=="CHI","dpi_drawn"].iloc[0]),
    "chi_dpi_expected": round(float(conf.loc[conf.team=="CHI","dpi_expected"].iloc[0]),1),
    "chi_dpi_residual": round(float(conf.loc[conf.team=="CHI","dpi_residual"].iloc[0]),1),
    "chi_residual_rank_fewest": int(conf.dpi_residual.rank(method="min")[conf.team.tolist().index("CHI")]),
    "residuals": {r.team: round(float(r.dpi_residual),1) for r in conf.itertuples()},
}

# (c) z-score of the Bears on the headline measure
z = (four.net_pen_yds - four.net_pen_yds.mean()) / four.net_pen_yds.std(ddof=1)
chi = four[four.team == "CHI"].iloc[0]
nxt = four.nsmallest(2, "net_pen_yds").iloc[1]
out["headline"] = {
    "chi_net": float(chi.net_pen_yds),
    "chi_net_z": round(float(z[four.team.tolist().index("CHI")]),2),
    "next_worst_team": nxt.team, "next_worst_net": float(nxt.net_pen_yds),
    "gap_to_next": float(nxt.net_pen_yds - chi.net_pen_yds),
    "league_mean_net": round(float(four.net_pen_yds.mean()),1),
    "league_sd_net": round(float(four.net_pen_yds.std(ddof=1)),1),
    "chi_opp_pen_yds": float(chi.opp_pen_yds), "chi_own_pen_yds": float(chi.own_pen_yds),
    "chi_fd_own_per_g": round(float(chi.fd_own_per_g),2),
    "chi_games": int(chi.games),
}

(HERE/"findings.json").write_text(json.dumps(out, indent=1))
print(f"games: {out['meta']['games']}  teams: {len(TEAMS)}")
print("\n-- Bears four-year totals --")
for k in ["opp_pen_yds","own_pen_yds","net_pen_yds","opp_pen_n","own_pen_n","fd_via_pen_own","fd_via_pen_opp"]:
    print(f"  {k:18s} {chi[k]:>8.0f}   rank(fewest)={four[f'rk_{k}'].iloc[four.team.tolist().index('CHI')] if f'rk_{k}' in four else '-'}")
print("\n-- headline --"); print(json.dumps(out["headline"], indent=1))
print("\n-- by season (CHI) --")
for r in chi_season: print(" ", r)
print("\n-- regression --"); print(json.dumps(out["regression"], indent=1)[:900])
print("\n-- roughing --")
print("  on CHI QBs:", out["roughing"]["on_own_qb"]["CHI"], "rank fewest", out["roughing"]["chi_on_own_qb_rank_fewest"])
print("  by CHI:    ", out["roughing"]["committed"]["CHI"], "rank most  ", out["roughing"]["chi_committed_rank_most"])
print("\n-- types --")
for r in type_rows: print(f"  {r['type']:32s} on opp {r['chi_by_opp']:>5.0f} (rk fewest {r['chi_by_opp_rank_fewest']:>2})  mean {r['league_mean_by_opp']:>6}")
