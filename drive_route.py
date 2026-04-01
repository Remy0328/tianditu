"""
驾车规划模块
驾车规划

API: http://lbs.tianditu.gov.cn/server/drive.html
请求示例: http://api.tianditu.gov.cn/drive?postStr={"orig":"116.35506,39.92277","dest":"116.39751,39.90854","style":"0"}&type=search&tk=您的密钥
"""

import json
import time
import requests
from typing import Optional, Dict, Any, List, Tuple


class DriveRoute:
    """
    天地图驾车路线规划服务
    
    根据起点、终点和途径点规划驾车路线
    """
    
    API_URL = "http://api.tianditu.gov.cn/drive"
    
    # 导航路线类型
    STYLE_FASTEST = "0"   # 最快路线
    STYLE_SHORTEST = "1"   # 最短路线
    STYLE_AVOID_HIGHWAY = "2"  # 避开高速
    STYLE_WALK = "3"       # 步行
    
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
        start: Tuple[float, float],
        end: Tuple[float, float],
        waypoints: List[Tuple[float, float]] = None,
        style: str = "0",
    ) -> Optional[Dict[str, Any]]:
        """
        驾车路线规划
        
        Args:
            start: 起点坐标 (lon, lat)
            end: 终点坐标 (lon, lat)
            waypoints: 途径点坐标列表 [(lon, lat), ...]
            style: 导航路线类型
                0: 最快路线
                1: 最短路线
                2: 避开高速
                3: 步行
        
        Returns:
            成功返回 XML 格式路线数据，失败返回 None
        """
        # 构建坐标字符串
        start_str = f"{start[0]},{start[1]}"
        end_str = f"{end[0]},{end[1]}"
        
        # 构建途径点字符串
        mid_str = ""
        if waypoints:
            mid_coords = [f"{wp[0]},{wp[1]}" for wp in waypoints]
            mid_str = ";".join(mid_coords)
        
        post_dict = {
            "orig": start_str,
            "dest": end_str,
            "style": style,
        }
        
        if mid_str:
            post_dict["mid"] = mid_str
        
        params = {
            "postStr": json.dumps(post_dict),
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
                
                # 驾车规划返回 XML 格式
                content = response.text
                
                # 检查是否包含路线信息
                if "<route>" in content or "<Result>" in content:
                    return self._parse_drive_result(content)
                else:
                    print(f"驾车规划失败: 未获取到路线")
                    return {"raw": content, "error": "未获取到路线"}
                    
            except requests.RequestException as e:
                if attempt < self.retry - 1:
                    time.sleep(1 * (attempt + 1))
                else:
                    print(f"网络请求失败: {e}")
                    return None
        
        return None
    
    def _parse_drive_result(self, xml_content: str) -> Dict[str, Any]:
        """
        解析驾车规划结果 XML
        
        Args:
            xml_content: XML 格式的路线数据
        
        Returns:
            解析后的字典
        """
        import re
        
        result = {"raw": xml_content}
        
        # 提取路线摘要信息
        route_match = re.search(r'<route[^>]*orig="([^"]*)"[^>]*dest="([^"]*)"[^>]*>', xml_content)
        if route_match:
            result["orig"] = route_match.group(1)
            result["dest"] = route_match.group(2)
        
        # 提取距离和时间
        distance_match = re.search(r'<distance>([^<]*)</distance>', xml_content)
        if distance_match:
            result["distance"] = distance_match.group(1)
        
        time_match = re.search(r'<time>([^<]*)</time>', xml_content)
        if time_match:
            result["time"] = time_match.group(1)
        
        # 提取导航步骤
        steps = []
        step_pattern = re.compile(r'<segment[^>]*>(.*?)</segment>', re.DOTALL)
        for seg_match in step_pattern.finditer(xml_content):
            segment_text = seg_match.group(1)
            
            step_info = {}
            
            # 提取道路名称
            road_match = re.search(r'<roadName>([^<]*)</roadName>', segment_text)
            if road_match:
                step_info["roadName"] = road_match.group(1)
            
            # 提取方向
            direction_match = re.search(r'<direction>([^<]*)</direction>', segment_text)
            if direction_match:
                step_info["direction"] = direction_match.group(1)
            
            # 提取距离
            seg_dist_match = re.search(r'<distance>([^<]*)</distance>', segment_text)
            if seg_dist_match:
                step_info["distance"] = seg_dist_match.group(1)
            
            # 提取时间
            seg_time_match = re.search(r'<time>([^<]*)</time>', segment_text)
            if seg_time_match:
                step_info["time"] = seg_time_match.group(1)
            
            # 提取坐标
            points_match = re.search(r'<points>([^<]*)</points>', segment_text)
            if points_match:
                step_info["points"] = points_match.group(1)
            
            if step_info:
                steps.append(step_info)
        
        result["steps"] = steps
        
        return result
    
    def route_fastest(
        self,
        start: Tuple[float, float],
        end: Tuple[float, float],
        waypoints: List[Tuple[float, float]] = None,
    ) -> Optional[Dict[str, Any]]:
        """最快路线"""
        return self.route(start, end, waypoints, self.STYLE_FASTEST)
    
    def route_shortest(
        self,
        start: Tuple[float, float],
        end: Tuple[float, float],
        waypoints: List[Tuple[float, float]] = None,
    ) -> Optional[Dict[str, Any]]:
        """最短路线"""
        return self.route(start, end, waypoints, self.STYLE_SHORTEST)
    
    def route_avoid_highway(
        self,
        start: Tuple[float, float],
        end: Tuple[float, float],
        waypoints: List[Tuple[float, float]] = None,
    ) -> Optional[Dict[str, Any]]:
        """避开高速路线"""
        return self.route(start, end, waypoints, self.STYLE_AVOID_HIGHWAY)
