"""
逆地理编码模块
经纬度 → 地址

API: http://lbs.tianditu.gov.cn/server/geocoding.html
请求示例: http://api.tianditu.gov.cn/geocoder?postStr={'lon':116.37304,'lat':39.92594,'ver':1}&type=geocode&tk=您的密钥
"""

import json
import time
import requests
from typing import Optional, Dict, Any


class ReverseGeocoder:
    """
    天地图逆地理编码器
    将经纬度坐标转换为结构化地址
    """
    
    API_URL = "http://api.tianditu.gov.cn/geocoder"
    
    def __init__(self, key: str, timeout: int = 30, retry: int = 3):
        self.key = key
        self.timeout = timeout
        self.retry = retry
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        })
    
    def geocode(self, lon: float, lat: float) -> Optional[Dict[str, Any]]:
        """
        经纬度转地址
        
        Args:
            lon: 经度
            lat: 纬度
        
        Returns:
            成功返回:
            {
                "formatted_address": "北京市西城区西什库大街31号院23东方开元信息科技公司",
                "location": {"lon": 116.37304, "lat": 39.92594},
                "addressComponent": {
                    "address": "西什库大街31号院23",
                    "city": "北京市西城区",
                    "road": "大红罗厂街",
                    "poi": "东方开元信息科技公司",
                    ...
                }
            }
            失败返回 None
        """
        post_str = json.dumps({
            "lon": lon,
            "lat": lat,
            "ver": 1
        })
        
        params = {
            "postStr": post_str,
            "type": "geocode",
            "tk": self.key,
        }
        
        for attempt in range(self.retry):
            try:
                response = self.session.get(
                    self.API_URL,
                    params=params,
                    timeout=self.timeout
                )
                response.raise_for_status()
                data = response.json()
                
                # status == "0" 表示成功
                if data.get("status") == "0" and "result" in data:
                    return data["result"]
                else:
                    msg = data.get("msg", "未知错误")
                    print(f"逆地理编码失败 [{data.get('status')}]: {msg}")
                    return None
                    
            except requests.RequestException as e:
                if attempt < self.retry - 1:
                    time.sleep(1 * (attempt + 1))
                else:
                    print(f"网络请求失败: {e}")
                    return None
        
        return None
    
    def get_address(self, lon: float, lat: float) -> Optional[str]:
        """
        获取地址字符串
        
        Args:
            lon: 经度
            lat: 纬度
        
        Returns:
            地址字符串，失败返回 None
        """
        result = self.geocode(lon, lat)
        
        if result:
            return result.get("formatted_address")
        
        return None
    
    def get_address_component(self, lon: float, lat: float) -> Optional[Dict[str, Any]]:
        """
        获取地址组件信息
        
        Args:
            lon: 经度
            lat: 纬度
        
        Returns:
            地址组件字典，失败返回 None
        """
        result = self.geocode(lon, lat)
        
        if result:
            return result.get("addressComponent", {})
        
        return None
