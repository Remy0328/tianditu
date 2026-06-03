#!/usr/bin/env python
"""天地图 API 一键测试 — 测试全部 7 个模块"""
import os
from dotenv import load_dotenv
load_dotenv()

KEY = os.getenv("TIANDITU_KEY")
if not KEY:
    print("❌ 请先设置 TIANDITU_KEY 环境变量")
    exit(1)

def hr(title: str):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

# ── 1. 地理编码 ──
hr("1. 地理编码 (地址 → 经纬度)")
from tianditu import Geocoder
g = Geocoder(KEY)
r = g.geocode("北京市东城区天安门广场")
if r:
    print(f"  ✅ lon={r.get('lon')}, lat={r.get('lat')}, level={r.get('level')}")
else:
    print("  ❌ 失败")

# ── 2. 逆地理编码 ──
hr("2. 逆地理编码 (经纬度 → 地址)")
from tianditu import ReverseGeocoder
rg = ReverseGeocoder(KEY)
r = rg.geocode(116.404, 39.915)
if r:
    addr = r.get('formatted_address', '')
    print(f"  ✅ {addr[:60]}")
else:
    print("  ❌ 失败")

# ── 3. POI 搜索 ──
hr("3. POI 搜索")
from tianditu import POISearch
poi = POISearch(KEY)
r = poi.search_all("餐厅", district="北京", count=3)
if r and r.get("pois"):
    pois = r["pois"]
    print(f"  ✅ 返回 {len(pois)} 条结果:")
    for p in pois[:3]:
        print(f"     - {p.get('name')}: {p.get('address', '')[:30]}")
else:
    print(f"  ❌ 失败 (status={r})")

# ── 4. 周边搜索 ──
hr("4. POI 周边搜索")
r = poi.search_nearby("银行", lon=116.404, lat=39.915, radius=1000, count=3)
if r and r.get("pois"):
    print(f"  ✅ 返回 {len(r['pois'])} 家银行:")
    for p in r['pois'][:3]:
        print(f"     - {p.get('name')}: {p.get('distance', '?')}m")
else:
    print(f"  ❌ 失败")

# ── 5. 行政区划 ──
hr("5. 行政区划查询")
from tianditu import Administrative
admin = Administrative(KEY)
r = admin.query("北京", child_level=1)
if r and r.get("data"):
    districts = r["data"].get("district", [])
    if districts:
        d = districts[0]
        center = d.get("center", {})
        print(f"  ✅ {d.get('name')} — 中心: ({center.get('lng')}, {center.get('lat')})")
        children = d.get("childList", [])
        if children:
            names = [c.get("name", "") for c in children[:8]]
            print(f"     下级行政 ({len(children)}个): {', '.join(names)}")
else:
    print("  ❌ 失败")

# ── 6. 公交规划 ──
hr("6. 公交路线规划")
from tianditu import BusRoute
bus = BusRoute(KEY)
r = bus.route("116.35506,39.92277", "116.39751,39.90854", line_type="1")
if r and r.get("resultCode") == 0:
    results = r.get("results", [])
    print(f"  ✅ 规划成功, {len(results)} 条路线方案")
    for item in results[:2]:
        lines = item.get("lines", [])
        for line in lines[:1]:
            print(f"     - {line.get('lineName', '').strip('|')}: {line.get('segments', [{}])[0].get('segmentType', '?')}")
else:
    print(f"  ⚠️ resultCode={r.get('resultCode') if r else None}")

# ── 7. 驾车规划 ──
hr("7. 驾车路线规划")
from tianditu import DriveRoute
drive = DriveRoute(KEY)
r = drive.route_fastest((116.35506, 39.92277), (116.39751, 39.90854))
if r and r.get("steps"):
    print(f"  ✅ 路段数: {len(r['steps'])}, 总时间: {r.get('time', '?')}s")
    for step in r["steps"][:3]:
        print(f"     {step['id']}. {step.get('street', '')} → {step.get('guide', '')[:40]}")
else:
    print(f"  ⚠️ 结果: {r.get('time') if r else None}")

# ── 8. 静态地图 ──
hr("8. 静态地图 URL")
from tianditu import StaticMap
sm = StaticMap(KEY)
url_simple = sm.get_simple_url(116.404, 39.915, zoom=14, width=600, height=400)
url_vector = sm.get_vector_url(116.404, 39.915, zoom=14)
url_marker = sm.get_marker_url(116.404, 39.915, zoom=14, label="A")
print(f"  ✅ 简单地图: {url_simple[:100]}...")
print(f"  ✅ 矢量地图: {url_vector[:100]}...")
print(f"  ✅ 带标注:   {url_marker[:100]}...")
# 验证能下载
import requests
r = requests.get(url_simple)
print(f"  ✅ 静态地图下载: HTTP {r.status_code}, 大小 {len(r.content)} bytes")

# ── 9. 统一客户端 ──
hr("9. TiandituClient 统一客户端")
from tianditu import TiandituClient
client = TiandituClient(KEY)
r = client.geocode("北京天安门")
if r:
    print(f"  ✅ 统一客户端 geocode: ({r.get('lon')}, {r.get('lat')})")
r2 = client.search_poi("写字楼", district="北京", count=3)
if r2 and r2.get("pois"):
    print(f"  ✅ 统一客户端 search_poi: {len(r2['pois'])} 条")

print(f"\n{'='*60}")
print(f"  🎉 全部测试完成")
print(f"{'='*60}")
