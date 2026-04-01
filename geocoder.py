"""
地理编码模块
地址 → 经纬度

API: http://lbs.tianditu.gov.cn/server/geocodinginterface.html
请求示例: http://api.tianditu.gov.cn/geocoder?ds={"keyWord":"北京市海淀区莲花池西路28号"}&tk=您的密钥
"""

import json
import time
import requests
from typing import Optional, Dict, Any, Tuple

from docutils.nodes import address


class Geocoder:
    """
    天地图地理编码器
    将结构化地址转换为经纬度坐标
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
    
    def geocode(self, address: str) -> Optional[Dict[str, Any]]:
        """
        地址转经纬度
        
        Args:
            address: 地址字符串，如 "北京市海淀区莲花池西路28号"
        
        Returns:
            成功返回:
            {
                "lon": "116.290158",  # 经度
                "lat": "39.894696",   # 纬度
                "level": "门址",      # 匹配级别
                "score": 100,         # 匹配得分
                "keyWord": "原始地址"
            }
            失败返回 None
        """
        params = {
            "ds": json.dumps({"keyWord": address}),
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
                if data.get("status") == "0" and "location" in data:
                    return data["location"]
                else:
                    msg = data.get("msg", "未知错误")
                    print(f"地理编码失败 [{data.get('status')}]: {msg}")
                    return None
                    
            except requests.RequestException as e:
                if attempt < self.retry - 1:
                    time.sleep(1 * (attempt + 1))
                else:
                    print(f"网络请求失败: {e}")
                    return None
        
        return None
    
    def get_location(self, address: str) -> Optional[Tuple[str, str]]:
        """
        获取位置的经纬度坐标元组
        
        Args:
            address: 地址
        
        Returns:
            成功返回 (lon, lat) 元组，失败返回 None
        """
        result = self.geocode(address)
        
        if result and "lon" in result and "lat" in result:
            return (result["lon"], result["lat"])
        
        return None
    
    def geocode_batch(self, addresses: list) -> list:
        """
        批量地理编码
        
        Args:
            addresses: 地址列表
        
        Returns:
            结果列表
        """
        results = []
        
        for i, addr in enumerate(addresses, 1):
            print(f"[{i}/{len(addresses)}] 正在编码: {addr}")
            
            result = self.geocode(addr)
            
            if result:
                results.append({
                    "input": addr,
                    "success": True,
                    "lon": result.get("lon"),
                    "lat": result.get("lat"),
                })
                print(f"  ✅ {result.get('lon')}, {result.get('lat')}")
            else:
                results.append({
                    "input": addr,
                    "success": False,
                    "lon": None,
                    "lat": None,
                })
                print(f"  ❌ 编码失败")
            
            if i < len(addresses):
                time.sleep(0.3)
        
        return results
    
    def test(self, address: str) -> None:
        """
        测试地理编码功能
        
        Args:
            address: 要测试的地址
        
        Example:
            >>> geocoder = Geocoder("你的API密钥")
            >>> geocoder.test("北京市海淀区莲花池西路28号")
        """
        print(f"\n{'='*60}")
        print(f"地理编码测试")
        print(f"{'='*60}")
        print(f"输入地址: {address}")
        print("-" * 60)
        
        result = self.geocode(address)
        
        if result:
            print("✅ 查询成功！")
            print(f"  lon    : {result.get('lon')}  # 经度")
            print(f"  lat    : {result.get('lat')}  # 纬度")
            print(f"  level  : {result.get('level')}  # 匹配级别")
            print(f"  score  : {result.get('score')}  # 匹配得分")
            print(f"  keyWord: {result.get('keyWord')}  # 原始地址")
        else:
            print("❌ 查询失败，请检查地址或API密钥")
        
        print(f"{'='*60}\n")
        return result
