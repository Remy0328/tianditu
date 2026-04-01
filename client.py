"""
天地图 API 客户端
统一管理所有天地图 API 服务
"""

import requests
from typing import Optional

from geocoder import Geocoder
from reverse_geocoder import ReverseGeocoder
from poi_search import POISearch
from administrative import Administrative
from bus_route import BusRoute
from drive_route import DriveRoute
from static_map import StaticMap


class TiandituClient:
    """
    天地图 Web 服务 API 客户端
    
    使用前需要到 https://uums.tianditu.gov.cn/register 申请 API Key
    """
    
    # API 基础地址
    BASE_URL = "http://api.tianditu.gov.cn"
    
    def __init__(self, key: str, timeout: int = 30, retry: int = 3):
        """
        初始化客户端
        
        Args:
            key: API 密钥
            timeout: 请求超时时间（秒）
            retry: 重试次数
        """
        self.key = key
        self.timeout = timeout
        self.retry = retry
        
        # 初始化各服务
        self.geocoder = Geocoder(key, timeout, retry)
        self.reverse_geocoder = ReverseGeocoder(key, timeout, retry)
        self.poi_search = POISearch(key, timeout, retry)
        self.administrative = Administrative(key, timeout, retry)
        self.bus_route = BusRoute(key, timeout, retry)
        self.drive_route = DriveRoute(key, timeout, retry)
        self.static_map = StaticMap(key, timeout, retry)
    
    def geocode(self, address: str) -> Optional[dict]:
        """地址转经纬度"""
        return self.geocoder.geocode(address)
    
    def reverse_geocode(self, lon: float, lat: float) -> Optional[dict]:
        """经纬度转地址"""
        return self.reverse_geocoder.geocode(lon, lat)
    
    def search_poi(self, keyword: str, **kwargs) -> Optional[dict]:
        """POI搜索"""
        return self.poi_search.search(keyword, **kwargs)
    
    def get_administrative(self, keyword: str, **kwargs) -> Optional[dict]:
        """行政区划查询"""
        return self.administrative.query(keyword, **kwargs)
    
    def bus_route_plan(self, start: str, end: str, **kwargs) -> Optional[dict]:
        """公交路线规划"""
        return self.bus_route.route(start, end, **kwargs)
    
    def drive_route_plan(self, start: str, end: str, **kwargs) -> Optional[dict]:
        """驾车路线规划"""
        return self.drive_route.route(start, end, **kwargs)
    
    def get_static_map_url(self, **kwargs) -> str:
        """获取静态地图图片URL"""
        return self.static_map.get_url(**kwargs)
