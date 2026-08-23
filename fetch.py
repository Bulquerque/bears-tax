"""Fetch nflverse play-by-play parquet for the 2022-2025 NFL regular seasons.

Source: nflverse-data GitHub release "pbp" (nflfastR-parsed NFL GSIS play-by-play).
Re-runnable; skips files already snapshotted in data/.
"""
import pathlib
import urllib.request

BASE = "https://github.com/nflverse/nflverse-data/releases/download/pbp/play_by_play_{yr}.parquet"
OUT = pathlib.Path(__file__).parent / "data"
OUT.mkdir(exist_ok=True)

for yr in (2022, 2023, 2024, 2025):
    dest = OUT / f"play_by_play_{yr}.parquet"
    if dest.exists():
        print(f"have  {dest.name} ({dest.stat().st_size/1e6:.1f} MB)")
        continue
    print(f"fetch {dest.name} ...", flush=True)
    urllib.request.urlretrieve(BASE.format(yr=yr), dest)
    print(f"  -> {dest.stat().st_size/1e6:.1f} MB")
