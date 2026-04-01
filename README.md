# 天地图 Web 服务 API Python SDK

基于天地图官方 HTTP API 的 Python 开发包。

## 功能模块

| 模块 | 功能 | API |
|------|------|-----|
| `Geocoder` | 地理编码（地址→经纬度） | `/geocoder` |
| `ReverseGeocoder` | 逆地理编码（经纬度→地址） | `/geocoder` |
| `POISearch` | POI兴趣点搜索 | `/v2/search` |
| `Administrative` | 行政区划查询 | `/v2/administrative` |
| `BusRoute` | 公交路线规划 | `/bus` |
| `DriveRoute` | 驾车路线规划 | `/drive` |
| `StaticMap` | 静态地图图片 | `/staticimage` |

## 安装

```bash
pip install requests
```

或者只复制 `tianditu/` 文件夹到你的项目。

## 使用前准备

1. 访问 [天地图注册页面](https://uums.tianditu.gov.cn/register)
2. 注册账号并申请 API Key
3. 在控制台配置所需服务权限

## 快速开始

### 使用统一客户端

```python
from tianditu import TiandituClient

client = TiandituClient(key="你的API密钥")

# 地理编码
result = client.geocode("北京市朝阳区天安门广场")
# {'lon': '116.404', 'lat': '39.915', 'level': '...', ...}

# 逆地理编码
result = client.reverse_geocode(116.404, 39.915)
# {'formatted_address': '...', 'addressComponent': {...}}

# POI搜索
result = client.search_poi("餐厅", district="北京", count=10)

# 行政区划查询
result = client.get_administrative("北京", child_level=1)

# 生成静态地图URL
url = client.get_static_map_url(center="116.404,39.915", zoom=12)
```

### 使用独立模块

```python
from tianditu import Geocoder, POISearch, StaticMap

# 地理编码
geocoder = Geocoder(key="你的密钥")
result = geocoder.geocode("北京天安门")

# POI搜索
poi = POISearch(key="你的密钥")
result = poi.search_all("银行", district="北京")

# 静态地图
static_map = StaticMap(key="你的密钥")
url = static_map.get_simple_url(116.404, 39.915, zoom=12)
```

## API 详解

### 地理编码 (Geocoder)

```python
from tianditu import Geocoder

geocoder = Geocoder(key="你的密钥")

# 单个地址查询
result = geocoder.geocode("北京市海淀区莲花池西路28号")
# 返回: {'lon': '116.290158', 'lat': '39.894696', 'level': '门址', ...}

# 批量查询
results = geocoder.geocode_batch(["地址1", "地址2", "地址3"])
```

### 逆地理编码 (ReverseGeocoder)

```python
from tianditu import ReverseGeocoder

geocoder = ReverseGeocoder(key="你的密钥")

result = geocoder.geocode(116.37304, 39.92594)
# 返回: {
#     'formatted_address': '北京市西城区...',
#     'location': {'lon': 116.37304, 'lat': 39.92594},
#     'addressComponent': {
#         'address': '西什库大街31号院23',
#         'city': '北京市西城区',
#         'road': '大红罗厂街',
#         'poi': '东方开元信息科技公司',
#         ...
#     }
# }
```

### POI搜索 (POISearch)

```python
from tianditu import POISearch

poi = POISearch(key="你的密钥")

# 普通搜索
result = poi.search_all("银行", district="北京")

# 周边搜索
result = poi.search_nearby(
    keyword="餐厅",
    lon=116.404,
    lat=39.915,
    radius=1000  # 1000米范围
)

# 行政区搜索
result = poi.search_district(keyword="写字楼", district="北京")
```

### 行政区划 (Administrative)

```python
from tianditu import Administrative

admin = Administrative(key="你的密钥")

# 查询行政区信息
result = admin.query("北京", child_level=1)

# 获取轮廓边界
boundary = admin.get_boundary("北京市朝阳区")
```

### 公交规划 (BusRoute)

```python
from tianditu import BusRoute

bus = BusRoute(key="你的密钥")

# 规划公交线路
result = bus.route(
    start="116.35506,39.92277",
    end="116.39751,39.90854",
    line_type="1"  # 较快捷
)
```

### 驾车规划 (DriveRoute)

```python
from tianditu import DriveRoute

drive = DriveRoute(key="你的密钥")

# 规划驾车路线
result = drive.route_fastest(
    start=(116.35506, 39.92277),
    end=(116.39751, 39.90854),
    waypoints=[(116.36, 39.91), (116.37, 39.90)]  # 可选途径点
)

print(f"距离: {result.get('distance')}")
print(f"时间: {result.get('time')}")
print(f"路线步骤: {len(result.get('steps', []))}")
```

### 静态地图 (StaticMap)

```python
from tianditu import StaticMap

static_map = StaticMap(key="你的密钥")

# 简单地图
url = static_map.get_simple_url(116.404, 39.915, zoom=12)

# 矢量地图（带注记）
url = static_map.get_vector_url(116.404, 39.915, zoom=12)

# 带标注点的地图
url = static_map.get_marker_url(
    116.404, 39.915, zoom=12, label="A"
)

# 自定义地图
url = static_map.get_url(
    center="116.404,39.915",
    zoom=12,
    width=600,
    height=400,
    layers=["img_c", "eia_c"],  # 影像+注记
    markers=[
        {"lon": 116.404, "lat": 39.915, "label": "A"}
    ]
)
```

## 图层类型 (StaticMap)

| 图层代码 | 说明 |
|---------|------|
| `vec_c` | 矢量底图（经纬度） |
| `vec_w` | 矢量底图（墨卡托） |
| `img_c` | 影像底图（经纬度） |
| `img_w` | 影像底图（墨卡托） |
| `ter_c` | 地形底图（经纬度） |
| `ter_w` | 地形底图（墨卡托） |
| `eva_c` | 矢量注记（经纬度） |
| `eva_w` | 矢量注记（墨卡托） |
| `eia_c` | 影像注记（经纬度） |
| `eia_w` | 影像注记（墨卡托） |

## 注意事项

⚠️ **使用限制：**
- 请遵守天地图的服务条款
- 控制请求频率，建议间隔 0.3 秒以上
- 部分 API 需要在控制台配置权限

## 参考链接

- [天地图开发者中心](https://lbs.tianditu.gov.cn/)
- [API 申请页面](https://uums.tianditu.gov.cn/register)
- [WEB服务API文档](http://lbs.tianditu.gov.cn/server/guide.html)
