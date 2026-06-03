"""
静态地图模块
静态地图API

API: http://lbs.tianditu.gov.cn/staticapi/static.html
请求示例: http://api.tianditu.gov.cn/staticimage?center=116.40,39.93&width=400&height=300&zoom=10&tk=您的密钥
"""

import urllib.parse
from typing import Optional, List, Dict, Any


class StaticMap:
    """
    天地图静态地图服务
    
    生成静态地图图片 URL
    """
    
    API_URL = "http://api.tianditu.gov.cn/staticimage"
    
    # 地图图层类型
    LAYER_VEC_C = "vec_c"     # 矢量底图（经纬度）
    LAYER_VEC_W = "vec_w"     # 矢量底图（墨卡托）
    LAYER_IMG_C = "img_c"     # 影像底图（经纬度）
    LAYER_IMG_W = "img_w"     # 影像底图（墨卡托）
    LAYER_TER_C = "ter_c"     # 地形底图（经纬度）
    LAYER_TER_W = "ter_w"     # 地形底图（墨卡托）
    LAYER_EVA_C = "eva_c"     # 矢量注记（经纬度）
    LAYER_EVA_W = "eva_w"     # 矢量注记（墨卡托）
    LAYER_EIA_C = "eia_c"     # 影像注记（经纬度）
    LAYER_EIA_W = "eia_w"     # 影像注记（墨卡托）
    
    def __init__(self, key: str, timeout: int = 30, retry: int = 3):
        self.key = key
    
    def get_url(
        self,
        center: str = None,
        zoom: int = 10,
        width: int = 400,
        height: int = 300,
        layers: List[str] = None,
        markers: List[Dict[str, Any]] = None,
        paths: List[Dict[str, Any]] = None,
    ) -> str:
        """
        生成静态地图 URL
        
        Args:
            center: 地图中心点 "经度,纬度"
            zoom: 缩放级别 [3-18]
            width: 图片宽度 [1-1024]
            height: 图片高度 [1-1024]
            layers: 底图类型列表，如 ["vec_c", "eva_c"]
            markers: 标注点列表
                [{"lon": 116.4, "lat": 39.9, "style": "l", "label": "A"}, ...]
            paths: 折线列表
                [{"points": "116.4,39.9;116.5,39.9", "style": "0xff0000,6,0.6"}, ...]
        
        Returns:
            静态地图图片 URL
        """
        params = {}
        
        # 中心点
        if center:
            params["center"] = center
        
        # 缩放级别
        params["zoom"] = str(zoom)
        
        # 尺寸
        params["width"] = str(width)
        params["height"] = str(height)
        
        # 底图类型
        if layers:
            params["layers"] = ",".join(layers)
        
        # 标注点
        if markers:
            marker_strs = []
            style_strs = []
            
            for i, marker in enumerate(markers):
                # 标注点坐标
                lon = marker.get("lon")
                lat = marker.get("lat")
                if lon and lat:
                    marker_strs.append(f"{lon},{lat}")
                
                # 标注点样式
                style_parts = []
                
                # 尺寸: l(大), m(中), s(小), -1(自定义)
                size = marker.get("size", "m")
                style_parts.append(size)
                
                # 标签: 数字或字母
                label = marker.get("label", "")
                style_parts.append(label)
                
                # 自定义图标 URL
                icon = marker.get("icon")
                if icon:
                    style_parts.append(icon)
                
                style_strs.append(",".join(style_parts))
            
            if marker_strs:
                params["markers"] = "|".join(marker_strs)
            if style_strs:
                params["markerStyles"] = "|".join(style_strs)
        
        # 折线
        if paths:
            path_strs = []
            path_style_strs = []
            
            for path in paths:
                # 坐标点
                points = path.get("points", "")
                if points:
                    path_strs.append(points)
                
                # 样式: 颜色,线宽,透明度
                style = path.get("style", "0xff0000,6,0.6")
                path_style_strs.append(style)
            
            if path_strs:
                params["paths"] = "|".join(path_strs)
            if path_style_strs:
                params["pathStyles"] = "|".join(path_style_strs)
        
        # API Key
        params["tk"] = self.key
        
        # 构建 URL
        query_string = urllib.parse.urlencode(params)
        return f"{self.API_URL}?{query_string}"
    
    def get_simple_url(
        self,
        lon: float,
        lat: float,
        zoom: int = 10,
        width: int = 400,
        height: int = 300,
    ) -> str:
        """
        获取简单静态地图 URL
        
        Args:
            lon: 经度
            lat: 纬度
            zoom: 缩放级别
            width: 宽度
            height: 高度
        
        Returns:
            地图 URL
        """
        return self.get_url(
            center=f"{lon},{lat}",
            zoom=zoom,
            width=width,
            height=height,
        )
    
    def get_vector_url(
        self,
        lon: float,
        lat: float,
        zoom: int = 10,
        width: int = 400,
        height: int = 300,
    ) -> str:
        """
        获取矢量地图 URL（带注记）
        """
        return self.get_url(
            center=f"{lon},{lat}",
            zoom=zoom,
            width=width,
            height=height,
            layers=[self.LAYER_VEC_C, self.LAYER_EVA_C],
        )
    
    def get_satellite_url(
        self,
        lon: float,
        lat: float,
        zoom: int = 10,
        width: int = 400,
        height: int = 300,
    ) -> str:
        """
        获取影像地图 URL（带注记）
        """
        return self.get_url(
            center=f"{lon},{lat}",
            zoom=zoom,
            width=width,
            height=height,
            layers=[self.LAYER_IMG_C, self.LAYER_EIA_C],
        )
    
    def get_marker_url(
        self,
        lon: float,
        lat: float,
        zoom: int = 10,
        width: int = 400,
        height: int = 300,
        label: str = "A",
    ) -> str:
        """
        获取带标注点的地图 URL
        """
        return self.get_url(
            center=f"{lon},{lat}",
            zoom=zoom,
            width=width,
            height=height,
            layers=[self.LAYER_VEC_C, self.LAYER_EVA_C],
            markers=[{"lon": lon, "lat": lat, "label": label}],
        )
