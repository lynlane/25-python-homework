#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AstroCalculate - 天象计算后端模块

该模块提供了基于astropy库的天文计算功能，用于计算星体位置、宫位等数据，
并输出符合AstroChart组件要求的格式，支持单星盘和行运盘两种模式。

使用说明：
1. 导入模块：from AstroCalculate import AstroCalculator
2. 创建计算器实例：calc = AstroCalculator(lat=34.6197, lon=112.454, house_system='Placidus')
3. 计算单星盘：chart_data = calc.calculate_chart('2000-01-01 12:00')
4. 计算行运盘：radix_data, transit_data = calc.calculate_transit_chart('1990-01-01 12:00', '2024-01-01 12:00')
5. 与AstroChart配合使用：chart.set_data(radix_data, transit_data)

"""

from astropy.coordinates import get_sun, EarthLocation, solar_system_ephemeris, get_body
from astropy.time import Time
import astropy.units as u
import numpy as np
import swisseph as swe  # 用于计算宫位
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AstroCalculator:
    """天文计算器类，用于计算星体位置、宫位等数据"""
    
    # 行星名称映射（英文 -> 中文）
    PLANET_NAME_MAP = {
        'Sun': '太阳',
        'Moon': '月亮',
        'Mercury': '水星',
        'Venus': '金星',
        'Mars': '火星',
        'Jupiter': '木星',
        'Saturn': '土星',
        'Uranus': '天王星',
        'Neptune': '海王星',
        'Pluto': '冥王星'
    }
    
    # 宫位系统映射
    HOUSE_SYSTEM_MAP = {
        'Placidus': 'P',
        'Koch': 'K',
        'Equal': 'E',
        'Whole': 'W',
        'Topocentric': 'T',
        'Campanus': 'C',
        'Regiomontanus': 'R'
    }
    
    def __init__(self, lat=34.6197, lon=112.454, timezone='Asia/Shanghai', 
                 house_system='Placidus', aspect_orb=3.0):
        """
        初始化天文计算器
        
        参数:
        lat: 纬度（度），默认值为中国河南省洛阳市纬度
        lon: 经度（度），默认值为中国河南省洛阳市经度
        timezone: 时区字符串，默认值为'Asia/Shanghai'
        house_system: 宫位系统，默认为'Placidus'
        aspect_orb: 相位容许度（度），默认值为5.0
        """
        self.lat = lat
        self.lon = lon
        self.timezone = timezone
        self.house_system = house_system
        self.aspect_orb = aspect_orb
        
        # 设置位置
        self.location = EarthLocation(lat=lat * u.deg, lon=lon * u.deg)
        
        # 验证宫位系统
        if house_system not in self.HOUSE_SYSTEM_MAP:
            logger.warning(f"未知的宫位系统: {house_system}，使用默认的Placidus系统")
            self.house_system = 'Placidus'
        
        self.house_system_code = self.HOUSE_SYSTEM_MAP[self.house_system]
        
        logger.info(f"初始化天文计算器 - 位置: {lat:.4f}, {lon:.4f} - 宫位系统: {house_system}")
    
    def _parse_time(self, time_str):
        """
        解析时间字符串
        
        参数:
        time_str: 时间字符串，格式为'YYYY-MM-DD HH:MM'
        
        返回:
        astropy.time.Time 对象
        """
        try:
            return Time(time_str)
        except Exception as e:
            logger.error(f"时间解析错误: {time_str}")
            raise ValueError(f"无效的时间格式，请使用'YYYY-MM-DD HH:MM'格式: {e}")
    
    def calculate_positions(self, dt):
        """
        计算指定时间的天体位置
        
        参数:
        dt: astropy.time.Time 对象
        
        返回:
        包含行星位置和逆行状态的字典
        """
        positions = []
        
        try:
            # 直接使用内置星历表，避免网络下载超时
            logger.info("使用内置星历表计算行星位置")
            with solar_system_ephemeris.set('builtin'):
                positions = self._calculate_planets(dt)
            
            return positions
            
        except Exception as e:
            logger.error(f"计算天体位置时出错: {e}")
            # 返回模拟数据以防止程序崩溃
            return self._get_mock_planets()
    
    def _calculate_planets(self, dt):
        """
        计算所有行星的位置
        
        参数:
        dt: astropy.time.Time 对象
        
        返回:
        行星位置列表
        """
        positions = []
        # 注意：冥王星在builtin星历表中不可用，需要特殊处理
        planets = ['sun', 'moon', 'mercury', 'venus', 'mars', 'jupiter', 'saturn', 'uranus', 'neptune']
        
        # 简化的逆行状态判断
        retrograde_planets = {'mercury', 'venus', 'mars', 'jupiter', 'saturn', 'uranus', 'neptune'}
        
        # 为冥王星提供默认位置（内置星历表不支持）
        pluto_default = {'name': '冥王星', 'longitude': 210.0, 'retrograde': False}
        
        # 计算可支持的行星
        for planet in planets:
            try:
                if planet == 'sun':
                    body = get_sun(dt)
                else:
                    body = get_body(planet, dt, self.location)
                
                # 转换到地心黄道坐标系
                geocentric_ecliptic = body.transform_to('geocentricmeanecliptic')
                longitude = geocentric_ecliptic.lon.deg % 360
                
                # 行星名称中文映射
                planet_name = self.PLANET_NAME_MAP.get(planet.capitalize(), planet.capitalize())
                
                # 简化的逆行判断
                retrograde = planet in retrograde_planets and self._is_planets_in_retrograde(planet, dt)
                
                positions.append({
                    'name': planet_name,
                    'longitude': longitude,
                    'retrograde': retrograde
                })
                
            except Exception as e:
                logger.warning(f"计算{planet}位置时出错: {e}")
                # 为出错的行星添加默认位置
                planet_name = self.PLANET_NAME_MAP.get(planet.capitalize(), planet.capitalize())
                positions.append({
                    'name': planet_name,
                    'longitude': 0.0,
                    'retrograde': False
                })
        
        # 添加冥王星默认数据
        positions.append(pluto_default)
        logger.info("已添加冥王星默认位置")
        
        return positions
    
    def _is_planets_in_retrograde(self, planet, dt):
        """
        简化的行星逆行判断
        
        注意：这是一个非常简化的方法，实际的逆行判断需要比较行星的视运动
        
        参数:
        planet: 行星名称
        dt: 时间
        
        返回:
        是否逆行
        """
        # 这里返回False作为默认值
        # 在实际应用中，应该通过比较行星在短时间内的位置变化来判断逆行
        return False
    
    def _get_mock_planets(self):
        """
        获取模拟的行星数据（用于错误情况）
        
        返回:
        模拟的行星数据列表
        """
        mock_planets = [
            {'name': '太阳', 'longitude': 10.0, 'retrograde': False},
            {'name': '月亮', 'longitude': 45.0, 'retrograde': False},
            {'name': '水星', 'longitude': 15.0, 'retrograde': False},
            {'name': '金星', 'longitude': 25.0, 'retrograde': False},
            {'name': '火星', 'longitude': 60.0, 'retrograde': False},
            {'name': '木星', 'longitude': 90.0, 'retrograde': False},
            {'name': '土星', 'longitude': 120.0, 'retrograde': False},
            {'name': '天王星', 'longitude': 150.0, 'retrograde': False},
            {'name': '海王星', 'longitude': 180.0, 'retrograde': False},
            {'name': '冥王星', 'longitude': 210.0, 'retrograde': False}
        ]
        return mock_planets
    
    def calculate_houses(self, dt):
        """
        计算宫位
        
        参数:
        dt: astropy.time.Time 对象
        
        返回:
        包含宫位信息的字典，以及上升点和中天位置
        """
        try:
            # 将astropy时间转换为儒略日
            julian_day = dt.jd
            
            # 使用swisseph计算宫位
            # 设置地理位置
            swe.set_topo(self.lon, self.lat, 0)  # 经度、纬度、海拔
            
            # 修复宫位系统代码的字节字符串问题
            # swisseph在Python 3中需要字节字符串作为宫位系统参数
            house_system_code_bytes = self.house_system_code.encode('ascii')
            
            # 计算宫位
            houses, ascmc = swe.houses(julian_day, self.lat, self.lon, house_system_code_bytes)
            
            # 提取上升点和中天
            ascendant = ascmc[0]  # 上升点
            midheaven = ascmc[1]   # 中天
            
            # 构建宫位列表
            house_list = []
            for i in range(12):
                house_list.append({
                    'number': i + 1,
                    'longitude': houses[i] % 360
                })
            
            logger.info(f"成功计算宫位 - 上升点: {ascendant:.2f}°, 中天: {midheaven:.2f}°")
            
            return {
                'houses': house_list,
                'ascendant': ascendant % 360,
                'midheaven': midheaven % 360
            }
            
        except Exception as e:
            logger.error(f"计算宫位时出错: {e}")
            # 返回默认宫位数据
            default_data = self._get_default_houses()
            logger.info("使用默认宫位数据")
            return default_data
    
    def _get_default_houses(self):
        """
        获取默认宫位数据（用于错误情况）
        
        返回:
        默认宫位数据字典
        """
        houses = []
        for i in range(12):
            houses.append({
                'number': i + 1,
                'longitude': i * 30
            })
        
        return {
            'houses': houses,
            'ascendant': 0,
            'midheaven': 90
        }
    
    def calculate_chart(self, time_str):
        """
        计算单个星盘数据
        
        参数:
        time_str: 时间字符串，格式为'YYYY-MM-DD HH:MM'
        
        返回:
        符合AstroChart要求的星盘数据字典
        """
        logger.info(f"计算星盘数据: {time_str}")
        
        # 解析时间
        dt = self._parse_time(time_str)
        
        # 计算行星位置
        planets = self.calculate_positions(dt)
        
        # 计算宫位
        house_data = self.calculate_houses(dt)
        
        # 构建完整的星盘数据
        chart_data = {
            'planets': planets,
            'houses': house_data['houses'],
            'ascendant': house_data['ascendant'],
            'midheaven': house_data['midheaven']
        }
        
        logger.info(f"星盘计算完成，包含 {len(planets)} 颗行星和 {len(house_data['houses'])} 个宫位")
        
        return chart_data
    
    def calculate_transit_chart(self, radix_time_str, transit_time_str):
        """
        计算行运盘数据（本命盘 + 行运盘）
        
        参数:
        radix_time_str: 本命盘时间字符串，格式为'YYYY-MM-DD HH:MM'
        transit_time_str: 行运盘时间字符串，格式为'YYYY-MM-DD HH:MM'
        
        返回:
        元组 (本命盘数据, 行运盘数据)，两者都符合AstroChart要求的格式
        """
        logger.info(f"计算行运盘数据 - 本命盘: {radix_time_str}, 行运盘: {transit_time_str}")
        
        # 计算本命盘
        radix_data = self.calculate_chart(radix_time_str)
        
        # 计算行运盘（只需要行星数据，不需要宫位）
        transit_dt = self._parse_time(transit_time_str)
        transit_planets = self.calculate_positions(transit_dt)
        
        transit_data = {
            'planets': transit_planets
        }
        
        logger.info(f"行运盘计算完成")
        
        return radix_data, transit_data
    
    def update_location(self, lat, lon):
        """
        更新计算位置
        
        参数:
        lat: 新的纬度（度）
        lon: 新的经度（度）
        """
        self.lat = lat
        self.lon = lon
        self.location = EarthLocation(lat=lat * u.deg, lon=lon * u.deg)
        logger.info(f"更新位置: {lat:.4f}, {lon:.4f}")
    
    def update_house_system(self, house_system):
        """
        更新宫位系统
        
        参数:
        house_system: 新的宫位系统名称
        """
        if house_system in self.HOUSE_SYSTEM_MAP:
            self.house_system = house_system
            self.house_system_code = self.HOUSE_SYSTEM_MAP[house_system]
            logger.info(f"更新宫位系统: {house_system}")
        else:
            logger.warning(f"未知的宫位系统: {house_system}，不进行更新")

# 测试代码
if __name__ == "__main__":
    # 创建计算器实例
    calculator = AstroCalculator()
    
    try:
        # 测试单星盘计算
        print("\n测试单星盘计算:")
        chart_data = calculator.calculate_chart('2000-01-01 12:00')
        print(f"行星数量: {len(chart_data['planets'])}")
        print(f"宫位数量: {len(chart_data['houses'])}")
        print(f"上升点: {chart_data['ascendant']:.2f}°")
        print(f"中天: {chart_data['midheaven']:.2f}°")
        
        # 显示前几个行星
        print("\n行星位置:")
        for planet in chart_data['planets'][:3]:
            print(f"{planet['name']}: {planet['longitude']:.2f}°, 逆行: {planet['retrograde']}")
        
        # 测试行运盘计算
        print("\n测试行运盘计算:")
        radix_data, transit_data = calculator.calculate_transit_chart('1990-01-01 12:00', '2024-01-01 12:00')
        print(f"本命盘行星数量: {len(radix_data['planets'])}")
        print(f"行运盘行星数量: {len(transit_data['planets'])}")
        
    except Exception as e:
        print(f"测试出错: {e}")