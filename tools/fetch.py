"""Скачивает модели, текстуры и небо с Poly Haven (CC0) в tools/assets. Запуск: python3 tools/fetch.py"""
import json
import os
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
MODELS = {"jacaranda_tree": "2k", "tree_small_02": "1k", "fern_02": "2k", "shrub_01": "1k", "shrub_03": "1k", "shrub_04": "1k", "periwinkle_plant": "1k",
          "flower_heliophila": "1k", "grass_medium_01": "1k", "grass_medium_02": "1k", "outdoor_table_chair_set_01": "2k", "rock_moss_set_01": "1k", "potted_plant_01": "1k"}
TEXTURES = {"concrete_pavers": "2k", "gravel_floor_02": "2k", "forest_leaves_03": "2k", "beige_wall_001": "2k", "brown_planks_05": "2k", "brown_mud_leaves_01": "2k", "brushed_concrete_03": "2k"}
SKIES = ["kloofendal_48d_partly_cloudy_puresky", "syferfontein_18d_clear_puresky", "autumn_field_puresky", "snow_field_puresky", "qwantani_late_afternoon_puresky"]


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60)


def files(name):
    return json.load(get(f"https://api.polyhaven.com/files/{name}"))


def save(job):
    url, path, size = job
    if os.path.exists(path) and os.path.getsize(path) == size:
        return 0
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with get(url) as r, open(path + ".part", "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    os.replace(path + ".part", path)
    return size


jobs = []
for name, res in {**MODELS, **TEXTURES}.items():
    f = files(name)["blend"][res]["blend"]
    jobs.append((f["url"], f"{HERE}/{name}/{name}.blend", f["size"]))
    jobs += [(i["url"], f"{HERE}/{name}/{rel}", i["size"]) for rel, i in f.get("include", {}).items()]
for name in SKIES:
    f = files(name)["hdri"]["2k"]["hdr"]
    jobs.append((f["url"], f"{HERE}/{name}.hdr", f["size"]))
print("файлов", len(jobs), "МБ", sum(j[2] for j in jobs) // 2**20, flush=True)
with ThreadPoolExecutor(6) as pool:
    print("скачано МБ", sum(pool.map(save, jobs)) // 2**20)
