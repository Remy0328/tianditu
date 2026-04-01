"""
行政区划模块
行政区划V2.0

API: http://lbs.tianditu.gov.cn/server/administrative2.html
请求示例: http://api.tianditu.gov.cn/v2/administrative?keyword=156110000&childLevel=0&extensions=true&tk=您的密钥
"""

import time
import requests
from typing import Optional, Dict, Any, List


class Administrative:
    """
    天地图行政区划查询服务 V2.0
    
    支持查询:
    - 省市县区划信息
    - 下级行政区
    - 行政区轮廓
    """
    
    API_URL = "http://api.tianditu.gov.cn/v2/administrative"
    
    def __init__(self, key: str, timeout: int = 30, retry: int = 3):
        self.key = key
        self.timeout = timeout
        self.retry = retry
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        })
    
    def query(
        self,
        keyword: str,
        child_level: int = 0,
        extensions: bool = False,
    ) -> Optional[Dict[str, Any]]:
        """
        查询行政区划信息
        
        Args:
            keyword: 行政区划名称或编码 (如 "北京" 或 "156110000")
            child_level: 下级行政区级数 (0-3)
                0: 不返回下级行政区
                1: 返回下一级行政区
                2: 返回下两级行政区
                3: 返回下三级行政区
            extensions: 是否需要轮廓数据
        
        Returns:
            成功返回:
            {
                "status": 200,
                "message": "成功",
                "data": {
                    "district": [
                        {
                            "gb": "156110000",
                            "name": "北京市",
                            "center": {"lng": 116.718412, "lat": 39.903857},
                            "boundary": "MULTIPOLYGON(((...)))",  # 如果 extensions=True
                            "level": 4,
                            "childList": [...]  # 如果 childLevel > 0
                        }
                    ],
                    "suggestion": [...]
                }
            }
            失败返回 None
        """
        params = {
            "keyword": keyword,
            "childLevel": str(child_level),
            "extensions": "true" if extensions else "false",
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
                
                if data.get("status") == 200:
                    return data
                else:
                    print(f"行政区划查询失败 [{data.get('status')}]: {data.get('message', '未知错误')}")
                    return None
                    
            except requests.RequestException as e:
                if attempt < self.retry - 1:
                    time.sleep(1 * (attempt + 1))
                else:
                    print(f"网络请求失败: {e}")
                    return None
        
        return None
    
    def get_provinces(self) -> Optional[List[Dict[str, Any]]]:
        """获取所有省份/直辖市"""
        result = self.query("中国", child_level=1)
        if result and "data" in result:
            return result["data"].get("district", [])
        return None
    
    def get_cities(self, province_name: str) -> Optional[List[Dict[str, Any]]]:
        """获取省份下的所有城市"""
        result = self.query(province_name, child_level=1)
        if result and "data" in result:
            districts = result["data"].get("district", [])
            if districts and "childList" in districts[0]:
                return districts[0]["childList"]
        return None
    
    def get_districts(self, city_name: str) -> Optional[List[Dict[str, Any]]]:
        """获取城市下的所有区县"""
        result = self.query(city_name, child_level=1)
        if result and "data" in result:
            districts = result["data"].get("district", [])
            if districts and "childList" in districts[0]:
                return districts[0]["childList"]
        return None
    
    def get_boundary(self, name: str) -> Optional[str]:
        """获取行政区划边界轮廓"""
        result = self.query(name, extensions=True)
        if result and "data" in result:
            districts = result["data"].get("district", [])
            if districts:
                return districts[0].get("boundary")
        return None
