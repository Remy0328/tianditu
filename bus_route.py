"""
公交规划模块
公交规划

API: http://lbs.tianditu.gov.cn/server/bus.html
"""

import json
import time
import requests
from typing import Optional, Dict, Any, List


class BusRoute:
    """
    天地图公交路线规划服务
    
    根据起点和终点查询公交/地铁规划线路
    """
    
    API_URL = "http://api.tianditu.gov.cn/bus"
    
    # 路线规划类型 (按位判断)
    LINE_TYPE_FAST = "1"      # 较快捷
    LINE_TYPE_LESS_TRANSFER = "2"   # 少换乘
    LINE_TYPE_LESS_WALK = "4"       # 少步行
    LINE_TYPE_NO_SUBWAY = "8"       # 不坐地铁
    
    def __init__(self, key: str, timeout: int = 30, retry: int = 3):
        self.key = key
        self.timeout = timeout
        self.retry = retry
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        })
    
    def route(
        self,
        start: str,
        end: str,
        line_type: str = "1",
    ) -> Optional[Dict[str, Any]]:
        """
        公交路线规划
        
        Args:
            start: 出发点坐标 "经度,纬度"
            end: 终点坐标 "经度,纬度"
            line_type: 路线规划类型
                1: 较快捷
                2: 少换乘
                4: 少步行
                8: 不坐地铁
                可组合: "3" = 较快捷+少换乘, "7" = 较快捷+少换乘+少步行
        
        Returns:
            成功返回:
            {
                "resultCode": 0,
                "hasSubway": 1,
                "results": [
                    {
                        "lineType": "1",
                        "lines": [
                            {
                                "segments": [...],
                                "distance": "5.6公里",
                                "time": "约26分钟",
                                ...
                            }
                        ]
                    }
                ]
            }
            失败返回 None
        """
        params = {
            "postStr": json.dumps({
                "startPosition": start,
                "endPosition": end,
                "lineType": line_type,
            }),
            "type": "search",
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
                
                result_code = data.get("resultCode")
                if result_code == 0:
                    return data
                else:
                    error_messages = {
                        1: "找不到起点",
                        2: "找不到终点",
                        3: "规划线路失败",
                        4: "起终点距离200米以内，建议步行",
                        5: "起终点距离500米内",
                        6: "输入参数错误",
                    }
                    msg = error_messages.get(result_code, f"未知错误({result_code})")
                    print(f"公交规划失败: {msg}")
                    return data  # 仍然返回，可能包含有用信息
                    
            except requests.RequestException as e:
                if attempt < self.retry - 1:
                    time.sleep(1 * (attempt + 1))
                else:
                    print(f"网络请求失败: {e}")
                    return None
        
        return None
    
    def route_fast(self, start: str, end: str) -> Optional[Dict[str, Any]]:
        """较快捷路线"""
        return self.route(start, end, self.LINE_TYPE_FAST)
    
    def route_less_transfer(self, start: str, end: str) -> Optional[Dict[str, Any]]:
        """少换乘路线"""
        return self.route(start, end, self.LINE_TYPE_LESS_TRANSFER)
    
    def route_less_walk(self, start: str, end: str) -> Optional[Dict[str, Any]]:
        """少步行路线"""
        return self.route(start, end, self.LINE_TYPE_LESS_WALK)
    
    def route_no_subway(self, start: str, end: str) -> Optional[Dict[str, Any]]:
        """不坐地铁路线"""
        return self.route(start, end, self.LINE_TYPE_NO_SUBWAY)
    
    def get_lines(self, result: dict, line_type: str = None) -> List[Dict[str, Any]]:
        """
        从规划结果中提取路线列表
        
        Args:
            result: 规划结果
            line_type: 路线类型筛选
        
        Returns:
            路线列表
        """
        if not result or "results" not in result:
            return []
        
        lines = []
        for res in result["results"]:
            if line_type is None or str(res.get("lineType", "")) == line_type:
                lines.extend(res.get("lines", []))
        
        return lines
