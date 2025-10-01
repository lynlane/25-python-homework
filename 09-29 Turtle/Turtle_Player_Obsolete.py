"""
此版本仅支持播放画面，保留它是出于某种怀旧。
"""


import pathlib
import turtle
import time
import math
import cv2
import numpy as np


class ContourSupplier:
    """视频轮廓提取器，从视频中提取帧并转换为轮廓"""

    def __init__(self, video_path, threshold=50, max_points=0, min_area=-1):
        self.video_path = video_path
        self.threshold = threshold
        self.max_points = max_points
        self.min_area = min_area

        # 打开视频文件
        self.cap = cv2.VideoCapture(str(video_path))
        if not self.cap.isOpened():
            raise ValueError(f"无法打开视频文件: {video_path}")

        # 获取视频属性
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        self.current_frame = 0

    def get_frame(self):
        """获取当前帧并转换为灰度图"""
        ret, frame = self.cap.read()
        if not ret:
            return None

        self.current_frame = int(self.cap.get(cv2.CAP_PROP_POS_FRAMES))
        # 转换为灰度图
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        # 应用阈值处理，将图像转换为黑白
        _, thresh = cv2.threshold(gray, self.threshold, 255, cv2.THRESH_BINARY_INV)
        return thresh

    def find_contours(self, frame):
        """从帧中找到轮廓"""
        contours, _ = cv2.findContours(frame, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        filtered = []

        for contour in contours:
            # 计算轮廓面积
            area = cv2.contourArea(contour)
            if self.min_area > 0 and area < self.min_area:
                continue

            # 简化轮廓（如果设置了最大点数）
            if self.max_points > 0 and len(contour) > self.max_points:
                epsilon = 0.001 * cv2.arcLength(contour, True)
                contour = cv2.approxPolyDP(contour, epsilon, True)

            # 转换为(x, y)坐标列表
            points = [(point[0][0], point[0][1]) for point in contour]
            filtered.append(points)

        return filtered

    def read(self):
        """读取一帧并返回其轮廓"""
        frame = self.get_frame()
        if frame is None:
            return []
        return self.find_contours(frame)

    def seek(self, frame_number):
        """跳转到指定帧"""
        if 0 <= frame_number < self.total_frames:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
            self.current_frame = frame_number


class VectorVideoLiveDecoder:
    """视频解码器，管理视频播放和帧处理"""

    def __init__(self, contour_supplier):
        self.contour_supplier = contour_supplier
        self.total_frames = contour_supplier.total_frames
        self.framerate = contour_supplier.fps
        self.dimensions = (contour_supplier.width, contour_supplier.height)
        self.current_frame = 0

    def read(self):
        """读取当前帧的轮廓"""
        contours = self.contour_supplier.read()
        self.current_frame = self.contour_supplier.current_frame
        return contours

    def seek(self, frame_number, relative=0):
        """跳转到指定帧，relative=1表示相对当前位置"""
        if relative:
            frame_number = self.current_frame + frame_number
        self.contour_supplier.seek(frame_number)
        self.current_frame = frame_number


def draw_path(tortoise: turtle.Turtle, decoder: VectorVideoLiveDecoder, scale: float = 1.0):
    """绘制一帧视频的轮廓路径"""
    contours = decoder.read()
    total_contours = len(contours)
    total_points = 0
    drawn_contours = 0

    # 获取视频帧尺寸，计算中心偏移量
    frame_width, frame_height = decoder.dimensions
    center_x = frame_width / 2
    center_y = frame_height / 2

    for contour in contours:
        if len(contour) < 2:
            continue

        total_points += len(contour)
        drawn_contours += 1

        # 处理坐标：缩放 + Y轴反转 + 居中偏移
        scaled_points = [
            ((x - center_x) * scale,
             -(y - center_y) * scale)
            for x, y in contour
        ]

        # 绘制轮廓
        tortoise.penup()
        tortoise.goto(scaled_points[0])
        tortoise.pendown()

        for point in scaled_points[1:]:
            tortoise.goto(point)

    return total_contours, total_points, drawn_contours


def play_animation():
    # 配置参数
    video_path = pathlib.Path("res/video.mp4")
    threshold = 20    # 二值化阈值
    scale = 0.7
    time_tolerance = 0.01
    max_points = 999999999999
    min_area = 5  # 过滤小面积轮廓，减少噪点
    start_frame = 0
    end_frame = -1
    debug_mode = False

    # 检查视频文件是否存在
    if not video_path.exists():
        print(f"错误：视频文件不存在 - {video_path.absolute()}")
        return

    # 初始化轮廓提供者和解码器
    try:
        contour_provider = ContourSupplier(
            video_path,
            threshold=threshold,
            max_points=max_points,
            min_area=min_area
        )
    except Exception as e:
        print(f"初始化视频失败: {e}")
        return

    decoder = VectorVideoLiveDecoder(contour_provider)
    final_frame = end_frame if end_frame > start_frame else decoder.total_frames

    # 初始化Turtle绘图
    tortoise = turtle.Turtle()
    tortoise.speed(0)  # 最快速度
    tortoise.hideturtle()
    tortoise.pencolor("white")
    tortoise.pensize(1)

    turtle.bgcolor("black")
    screen = tortoise.getscreen()
    screen.tracer(0, 0)  # 关闭自动刷新

    # 调整窗口大小以适应视频
    screen.setup(
        width=decoder.dimensions[0] * scale + 100,
        height=decoder.dimensions[1] * scale + 100
    )

    # 初始化时间同步
    start_time = time.time() - start_frame / decoder.framerate
    decoder.seek(start_frame)
    frame_count_digits = int(math.log10(final_frame) + 1) if final_frame > 0 else 3

    # 统计信息变量
    max_render_time = 0 #处理一帧画面所花费的最长时间
    dropped_frames = 0  # 为了跟上视频播放而丢弃的帧
    total_render_time = 0 #所有有效处理的帧的渲染时间之和

    try:
        # 播放主循环
        while decoder.current_frame < final_frame:
            frame_start_time = time.time()

            # 清除并绘制新帧
            tortoise.clear()
            total_contours, total_points, drawn_contours = draw_path(tortoise, decoder, scale)

            # 时间同步
            current_time = time.time()
            elapsed_time = current_time - start_time
            target_time = decoder.current_frame / decoder.framerate
            time_offset = elapsed_time - target_time
            frame_render_time = current_time - frame_start_time

            total_render_time += frame_render_time
            if frame_render_time > max_render_time:
                max_render_time = frame_render_time

            # 帧同步
            skipped_frames = 0
            if time_offset > time_tolerance:
                skipped_frames = int(time_offset * decoder.framerate) + 1
                decoder.seek(skipped_frames, 1)
            elif time_offset < -time_tolerance:
                time.sleep(-time_offset - time_tolerance)

            screen.update()  # 手动刷新屏幕

            # 调试信息输出
            new_time_offset = time.time() - start_time - target_time

            if skipped_frames != 0:
                dropped_frames += skipped_frames

            # 构建状态信息
            status = (f"\r进度: {decoder.current_frame:0{frame_count_digits}}/{final_frame}, "
                      f"渲染用时: {frame_render_time * 1000: 8.2f}ms, "
                      f"时间偏差: {new_time_offset * 1000: 8.2f}ms, "
                      f"已放弃: {dropped_frames} 帧")

            if debug_mode:
                status += (f" Contours/Drawn/Points: {total_contours:03}/{drawn_contours:03}/"
                           f"{total_points:05}")

            print(status, end='')

    except KeyboardInterrupt:
        print("\n播放已终止")
    finally:
        # 释放资源
        contour_provider.cap.release()
        screen.bye()

    # 输出统计信息
    total_processed = decoder.current_frame - start_frame - dropped_frames
    if total_processed > 0:
        avg_frame_time = total_render_time / total_processed
        print(f"\n播放完成。丢弃帧: {dropped_frames}/{decoder.current_frame - start_frame}, "
              f"最大帧时间: {int(max_render_time * 1000)}ms, "
              f"平均帧时间: {int(avg_frame_time * 1000)}ms")
    else:
        print("\n播放完成。未处理有效帧。")


if __name__ == "__main__":
    play_animation()
