"""
天地图 Web 服务 API Python SDK
Tianditu Web Services API Python SDK

基于官方文档: http://lbs.tianditu.gov.cn/server/guide.html

功能模块:
- Geocoder: 地理编码 (地址 → 经纬度)
- ReverseGeocoder: 逆地理编码 (经纬度 → 地址)
- POISearch: POI搜索
- Administrative: 行政区划查询
- BusRoute: 公交规划
- DriveRoute: 驾车规划
- StaticMap: 静态地图
"""

__version__ = "1.0.0"
__author__ = "Code 小哥"
__all__ = [
    "TiandituClient",
    "Geocoder",
    "ReverseGeocoder", 
    "POISearch",
    "Administrative",
    "BusRoute",
    "DriveRoute",
    "StaticMap",
]

from .client import TiandituClient
from .geocoder import Geocoder
from .reverse_geocoder import ReverseGeocoder
from .poi_search import POISearch
from .administrative import Administrative
from .bus_route import BusRoute
from .drive_route import DriveRoute
from .static_map import StaticMap
