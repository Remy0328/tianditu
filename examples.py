#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
天地图 API 使用示例
"""

from tianditu import (
    TiandituClient,
    Geocoder,
    ReverseGeocoder,
    POISearch,
    Administrative,
    BusRoute,
    DriveRoute,
    StaticMap,
)


def example_geocoder():
    """地理编码示例"""
    print("=" * 60)
    print("示例1: 地理编码 (地址 → 经纬度)")
    print("=" * 60)
    
    API_KEY = "你的API密钥"  # 替换为你的密钥
    
    geocoder = Geocoder(API_KEY)
    
    # 单个地址查询
    result = geocoder.geocode("北京市海淀区莲花池西路28号")
    if result:
        print(f"地址: 北京市海淀区莲花池西路28号")
        print(f"经度: {result.get('lon')}")
        print(f"纬度: {result.get('lat')}")
        print(f"匹配级别: {result.get('level')}")


def example_reverse_geocoder():
    """逆地理编码示例"""
    print("\n" + "=" * 60)
    print("示例2: 逆地理编码 (经纬度 → 地址)")
    print("=" * 60)
    
    API_KEY = "你的API密钥"
    
    geocoder = ReverseGeocoder(API_KEY)
    
    # 经纬度查询地址
    result = geocoder.geocode(116.37304, 39.92594)
    if result:
        print(f"坐标: (116.37304, 39.92594)")
        print(f"地址: {result.get('formatted_address')}")
        print(f"组件: {result.get('addressComponent')}")


def example_poi_search():
    """POI搜索示例"""
    print("\n" + "=" * 60)
    print("示例3: POI搜索")
    print("=" * 60)
    
    API_KEY = "你的API密钥"
    
    poi = POISearch(API_KEY)
    
    # 普通搜索
    result = poi.search_all("银行", district="北京", count=5)
    if result and result.get("pois"):
        print("搜索 '银行' 结果:")
        for p in result["pois"][:5]:
            print(f"  - {p.get('name')}: {p.get('address')}")


def example_administrative():
    """行政区划查询示例"""
    print("\n" + "=" * 60)
    print("示例4: 行政区划查询")
    print("=" * 60)
    
    API_KEY = "你的API密钥"
    
    admin = Administrative(API_KEY)
    
    # 查询北京市
    result = admin.query("北京", child_level=1)
    if result and "data" in result:
        districts = result["data"].get("district", [])
        if districts:
            print(f"查询: {districts[0].get('name')}")
            print(f"中心点: {districts[0].get('center')}")


def example_bus_route():
    """公交规划示例"""
    print("\n" + "=" * 60)
    print("示例5: 公交路线规划")
    print("=" * 60)
    
    API_KEY = "你的API密钥"
    
    bus = BusRoute(API_KEY)
    
    # 起点终点坐标
    start = "116.35506,39.92277"  # 假设的起点
    end = "116.39751,39.90854"    # 假设的终点
    
    result = bus.route_fast(start, end)
    if result:
        print(f"起点: {start}")
        print(f"终点: {end}")
        print(f"结果码: {result.get('resultCode')}")


def example_drive_route():
    """驾车规划示例"""
    print("\n" + "=" * 60)
    print("示例6: 驾车路线规划")
    print("=" * 60)
    
    API_KEY = "你的API密钥"
    
    drive = DriveRoute(API_KEY)
    
    # 起点终点坐标 (lon, lat)
    start = (116.35506, 39.92277)
    end = (116.39751, 39.90854)
    
    result = drive.route_fastest(start, end)
    if result:
        print(f"起点: {start}")
        print(f"终点: {end}")
        print(f"距离: {result.get('distance', '未知')}")
        print(f"时间: {result.get('time', '未知')}")
        print(f"路线步骤数: {len(result.get('steps', []))}")


def example_static_map():
    """静态地图示例"""
    print("\n" + "=" * 60)
    print("示例7: 静态地图URL生成")
    print("=" * 60)
    
    API_KEY = "你的API密钥"
    
    static_map = StaticMap(API_KEY)
    
    # 生成简单地图 URL
    url = static_map.get_simple_url(116.404, 39.915, zoom=12)
    print(f"简单地图URL: {url[:80]}...")
    
    # 生成带标注的地图 URL
    url = static_map.get_marker_url(116.404, 39.915, zoom=12, label="A")
    print(f"带标注地图URL: {url[:80]}...")


def example_unified_client():
    """统一客户端示例"""
    print("\n" + "=" * 60)
    print("示例8: 使用统一客户端")
    print("=" * 60)
    
    API_KEY = "你的API密钥"
    
    client = TiandituClient(API_KEY)
    
    # 地理编码
    result = client.geocode("北京天安门")
    print(f"地理编码: {result}")
    
    # POI搜索
    result = client.search_poi("餐厅", district="北京", count=3)
    if result and result.get("pois"):
        print(f"POI结果: {len(result['pois'])} 条")


def main():
    """主函数"""
    print("天地图 Web 服务 API - Python SDK")
    print("=" * 60)
    print("\n⚠️ 使用前请先:")
    print("1. 到 https://uums.tianditu.gov.cn/register 申请 API Key")
    print("2. 替换示例代码中的 '你的API密钥'")
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
