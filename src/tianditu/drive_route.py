"""
驾车规划模块
驾车规划

API: http://lbs.tianditu.gov.cn/server/drive.html
请求示例: http://api.tianditu.gov.cn/drive?postStr={"orig":"116.35506,39.92277","dest":"116.39751,39.90854","style":"0"}&type=search&tk=您的密钥
"""

import json
import re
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
    STYLE_FASTEST = "0"          # 最快路线
    STYLE_SHORTEST = "1"         # 最短路线
    STYLE_AVOID_HIGHWAY = "2"    # 避开高速
    STYLE_WALK = "3"             # 步行

    def __init__(self, key: str, timeout: int = 30, retry: int = 3):
        self.key = key
        self.timeout = timeout
        self.retry = retry
        self.session = requests.Session()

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
            成功返回解析后的路线数据，失败返回 None
        """
        start_str = f"{start[0]},{start[1]}"
        end_str = f"{end[0]},{end[1]}"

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

                content = response.text

                # 检查是否包含路线信息（result 标签）
                if "<result" in content or "<routes" in content:
                    return self._parse_drive_result(content)
                else:
                    print(f"驾车规划失败: 未获取到路线")
                    return {"raw": content}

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
        result: Dict[str, Any] = {"raw": xml_content}

        # 提取 routes 属性 (count, time)
        routes_match = re.search(r'<routes\s+count\s*=\s*[\'"]?(\d+)[\'"]?\s+time\s*=\s*[\'"]?([\d.]+)[\'"]?', xml_content)
        if routes_match:
            result["count"] = int(routes_match.group(1))
            result["time"] = routes_match.group(2)

        # 提取起点终点
        result_match = re.search(r'<result\s+orig=[\'"]([^\'"]*)[\'"]\s+mid=[\'"]([^\'"]*)[\'"]\s+dest=[\'"]([^\'"]*)[\'"]', xml_content)
        if result_match:
            result["orig"] = result_match.group(1)
            result["dest"] = result_match.group(3)

        # 提取每个导航步骤
        steps = []
        item_pattern = re.compile(r'<item\s+id=[\'"](\d+)[\'"]>(.*?)</item>', re.DOTALL)
        for item_match in item_pattern.finditer(xml_content):
            step_text = item_match.group(2)
            step: Dict[str, Any] = {"id": int(item_match.group(1))}

            # 导航引导文字
            guide_match = re.search(r'<strguide>([^<]*)</strguide>', step_text)
            if guide_match:
                step["guide"] = guide_match.group(1)

            # 道路名称
            street_match = re.search(r'<streetName>([^<]*)</streetName>', step_text)
            if street_match:
                step["street"] = street_match.group(1)

            # 下一道路名称
            next_street_match = re.search(r'<nextStreetName>([^<]*)</nextStreetName>', step_text)
            if next_street_match:
                step["nextStreet"] = next_street_match.group(1)

            # 路牌信息
            signage_match = re.search(r'<signage>([^<]*)</signage>', step_text)
            if signage_match:
                step["signage"] = signage_match.group(1)

            # 转弯点坐标
            turn_match = re.search(r'<turnlatlon>([^<]*)</turnlatlon>', step_text)
            if turn_match:
                step["turnLatLon"] = turn_match.group(1)

            # 收费状态
            toll_match = re.search(r'<tollStatus>([^<]*)</tollStatus>', step_text)
            if toll_match:
                step["toll"] = toll_match.group(1)

            if step.get("guide"):
                steps.append(step)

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
