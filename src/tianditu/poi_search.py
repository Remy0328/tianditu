"""
POI搜索模块
地名搜索V2.0

API: http://lbs.tianditu.gov.cn/server/search2.html
"""

import json
import time
import requests
from typing import Optional, Dict, Any, List


class POISearch:
    """
    天地图 POI 搜索服务 V2.0

    支持:
    - 普通搜索
    - 行政区搜索
    - 周边搜索
    - 分类搜索
    - 统计搜索
    """

    API_URL = "http://api.tianditu.gov.cn/v2/search"

    # 搜索类型
    QUERY_TYPE_NORMAL = "1"       # 普通搜索
    QUERY_TYPE_AREA = "2"         # 视野内搜索
    QUERY_TYPE_NEARBY = "3"       # 周边搜索
    QUERY_TYPE_POLYGON = "10"     # 多边形搜索
    QUERY_TYPE_DISTRICT = "12"    # 行政区划区域搜索
    QUERY_TYPE_CATEGORY = "13"    # 数据分类搜索
    QUERY_TYPE_STATS = "14"       # 统计搜索

    def __init__(self, key: str, timeout: int = 30, retry: int = 3):
        self.key = key
        self.timeout = timeout
        self.retry = retry
        self.session = requests.Session()

    def search(
        self,
        keyword: str,
        query_type: str = "1",
        specify: str = None,
        start: int = 0,
        count: int = 10,
        data_types: str = None,
        lon: float = None,
        lat: float = None,
        radius: int = None,
        polygon: str = None,
    ) -> Optional[Dict[str, Any]]:
        """
        POI搜索

        Args:
            keyword: 搜索关键字
            query_type: 查询类型 (1:普通, 2:视野内, 3:周边, 10:多边形, 12:行政区, 13:分类, 14:统计)
            specify: 行政区划编码或名称
            start: 返回结果起始位
            count: 返回结果数量
            data_types: 数据分类
            lon: 周边搜索中心经度
            lat: 周边搜索中心纬度
            radius: 周边搜索半径(米)
            polygon: 多边形坐标串

        Returns:
            搜索结果
        """
        # 构建 postStr 查询参数
        params_dict: Dict[str, Any] = {
            "keyWord": keyword,
            "queryType": int(query_type),
            "start": start,
            "count": count,
        }

        # 添加可选参数
        if specify:
            params_dict["specify"] = specify

        if data_types:
            params_dict["dataTypes"] = data_types

        # 周边搜索参数
        if query_type == self.QUERY_TYPE_NEARBY and lon and lat:
            params_dict["pointLonlat"] = f"{lon},{lat}"
            if radius:
                params_dict["queryRadius"] = radius

        # 多边形搜索参数
        if query_type == self.QUERY_TYPE_POLYGON and polygon:
            params_dict["polygon"] = polygon

        params = {
            "postStr": json.dumps(params_dict, separators=(",", ":"), ensure_ascii=False),
            "type": "query",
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

                # v2/search API: 成功返回包含 "pois" 或 "count" 字段，无 "status":"0"
                if "pois" in data or "count" in data:
                    return data
                else:
                    print(f"POI搜索失败: {data.get('msg', '未知错误')}")
                    return None

            except requests.RequestException as e:
                if attempt < self.retry - 1:
                    time.sleep(1 * (attempt + 1))
                else:
                    print(f"网络请求失败: {e}")
                    return None

        return None

    def search_district(
        self,
        keyword: str,
        district: str = None,
        start: int = 0,
        count: int = 10,
    ) -> Optional[Dict[str, Any]]:
        """
        行政区划区域搜索

        Args:
            keyword: 搜索关键字
            district: 行政区划名称或编码
            start: 起始位置
            count: 返回数量

        Returns:
            搜索结果
        """
        return self.search(
            keyword=keyword,
            query_type=self.QUERY_TYPE_DISTRICT,
            specify=district,
            start=start,
            count=count,
        )

    def search_nearby(
        self,
        keyword: str,
        lon: float,
        lat: float,
        radius: int = 1000,
        start: int = 0,
        count: int = 10,
    ) -> Optional[Dict[str, Any]]:
        """
        周边搜索

        Args:
            keyword: 搜索关键字
            lon: 中心经度
            lat: 中心纬度
            radius: 搜索半径(米)
            start: 起始位置
            count: 返回数量

        Returns:
            搜索结果
        """
        return self.search(
            keyword=keyword,
            query_type=self.QUERY_TYPE_NEARBY,
            lon=lon,
            lat=lat,
            radius=radius,
            start=start,
            count=count,
        )

    def search_all(
        self,
        keyword: str,
        district: str = None,
        start: int = 0,
        count: int = 10,
    ) -> Optional[Dict[str, Any]]:
        """
        普通搜索（指定行政区时自动使用行政区搜索）

        Args:
            keyword: 搜索关键字
            district: 限定行政区（指定时自动使用行政区搜索 queryType=12）
            start: 起始位置
            count: 返回数量

        Returns:
            搜索结果
        """
        if district:
            return self.search_district(
                keyword=keyword,
                district=district,
                start=start,
                count=count,
            )
        return self.search(
            keyword=keyword,
            query_type=self.QUERY_TYPE_NORMAL,
            start=start,
            count=count,
        )

    def get_pois(self, result: dict) -> List[Dict[str, Any]]:
        """
        从搜索结果中提取 POI 列表

        Args:
            result: 搜索结果

        Returns:
            POI 列表
        """
        if result and result.get("pois"):
            return result["pois"]
        return []
