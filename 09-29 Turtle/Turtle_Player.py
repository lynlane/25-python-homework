import pathlib
import turtle
import time
import math
import cv2
import numpy as np
import pygame
import threading
from threading import Lock, Event
import sys
import ctypes  # 用于设置线程优先级（Windows）

# 全局线程控制：用于终止线程和同步状态
stop_event = Event()  # 控制线程停止的事件
frame_lock = Lock()  # 保护视频帧数据访问的锁
sync_data = {  # 线程间共享的同步数据（需通过锁访问）
    "current_video_time": 0.0,
    "current_audio_time": 0.0,
    "sync_diff": 0.0,
    "need_seek_frames": 0,  # 视频线程需跳帧的数量
    "video_alive": True  # 视频线程存活状态标记
}


def set_thread_priority(thread, priority=0x00010000):
    """设置线程优先级（Windows系统，提升视频绘制线程优先级避免卡顿）"""
    if sys.platform != "win32":
        return  # 仅Windows支持
    try:
        thread_id = ctypes.c_longlong(thread.ident)
        handle = ctypes.windll.kernel32.OpenThread(0x001F0000, False, thread_id)
        if handle:
            ctypes.windll.kernel32.SetThreadPriority(handle, priority)
            ctypes.windll.kernel32.CloseHandle(handle)
        print(f"线程 {thread.name} 优先级已设置为：中")
    except Exception as e:
        print(f"设置线程优先级失败：{e}")


class ContourSupplier:
    """视频轮廓提取器：兼容旧版本OpenCV，无CAP_PROP_TIMEOUT依赖"""

    def __init__(self, video_path, threshold=50, max_points=0, min_area=-1):
        self.video_path = video_path
        self.threshold = threshold
        self.max_points = max_points
        self.min_area = min_area
        self.cap = None
        self.total_frames = 0
        self.fps = 0.0
        self.frame_duration = 0.0
        self.width = 0
        self.height = 0
        self.current_frame = 0
        self.current_video_time = 0.0
        self.init_success = False  # 初始化成功标记

        # 初始化视频解码器（增加重试逻辑）
        self._init_video_capture()

    def _init_video_capture(self):
        """初始化视频捕获（兼容旧版本OpenCV）"""
        retry_count = 3
        for i in range(retry_count):
            try:
                self.cap = cv2.VideoCapture(str(self.video_path))
                if self.cap.isOpened():
                    # 读取视频基础属性（避免使用可能不兼容的属性）
                    self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
                    self.fps = self.cap.get(cv2.CAP_PROP_FPS)
                    # 修复FPS异常（避免0或负数导致的帧率控制错误）
                    self.fps = max(self.fps, 1.0)  # 最低1帧/秒
                    self.frame_duration = 1 / self.fps
                    self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    self.init_success = True
                    print(f"视频解码器初始化成功：帧率{self.fps:.1f}，总帧数{self.total_frames}")
                    break
                else:
                    print(f"视频解码器初始化失败（重试{i + 1}/{retry_count}）")
                    time.sleep(0.5)
            except Exception as e:
                print(f"视频初始化异常（重试{i + 1}/{retry_count}）：{e}")
                time.sleep(0.5)
        if not self.init_success:
            raise ValueError(f"重试{retry_count}次后仍无法打开视频文件：{self.video_path}")

    def get_frame(self):
        """读取一帧视频（无CAP_PROP_TIMEOUT，改用超时线程实现）"""
        if stop_event.is_set() or self.current_frame >= self.total_frames:
            return None

        # 用线程超时机制替代CAP_PROP_TIMEOUT（兼容旧版本OpenCV）
        frame = None
        ret = False

        def read_frame():
            nonlocal ret, frame
            try:
                ret, frame = self.cap.read()
            except:
                ret = False

        # 创建临时线程读取帧，避免主读取线程阻塞
        read_thread = threading.Thread(target=read_frame, daemon=True)
        read_thread.start()
        read_thread.join(timeout=1.0)  # 1秒超时

        if not ret or frame is None:
            print(f"视频线程：第{self.current_frame}帧读取失败（已跳过）")
            # 读取失败时主动跳帧，避免死循环
            with frame_lock:
                self.current_frame += 1
                self.current_video_time = self.current_frame * self.frame_duration
                sync_data["current_video_time"] = self.current_video_time
            return None

        # 更新当前帧号和视频时间（加锁保护）
        with frame_lock:
            self.current_frame += 1
            self.current_video_time = self.current_frame * self.frame_duration
            sync_data["current_video_time"] = self.current_video_time

        # 图像预处理（简化计算，提升绘制速度）
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, self.threshold, 255, cv2.THRESH_BINARY_INV)
        return thresh

    def find_contours(self, frame):
        """从帧中找到轮廓并进行过滤"""
        # 提取轮廓
        contours, _ = cv2.findContours(frame, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
        filtered = []

        frame_area = self.width * self.height

        # 遍历每个轮廓并进行过滤
        for contour in contours:
            # 计算轮廓面积
            area = cv2.contourArea(contour)

            # 根据最小面积过滤
            if self.min_area > 0 and area < self.min_area:
                continue

            # 如果设置了最大点数限制，简化轮廓
            if self.max_points > 0 and len(contour) > self.max_points:
                epsilon = 0.001 * cv2.arcLength(contour, True)
                contour = cv2.approxPolyDP(contour, epsilon, True)

            # 转换为(x, y)坐标列表并添加到结果
            points = [(point[0][0], point[0][1]) for point in contour]
            filtered.append(points)

        # 每50帧打印一次轮廓数量（避免日志过多）
        if self.current_frame % 50 == 0:
            print(f"视频线程：帧 {self.current_frame}: 提取轮廓数={len(filtered)}")

        return filtered

    def read_contours(self):
        """读取一帧并返回轮廓（对外接口）"""
        frame = self.get_frame()
        if frame is None:
            return []
        return self.find_contours(frame)

    def seek(self, frame_offset):
        """跳帧操作（+有效性检查）"""
        with frame_lock:
            target_frame = self.current_frame + frame_offset
            # 确保目标帧在有效范围内
            target_frame = max(0, min(target_frame, self.total_frames - 1))
            if target_frame == self.current_frame:
                return  # 目标帧与当前帧一致，无需跳帧
            # 跳帧前检查解码器状态
            if not self.cap.isOpened():
                print("视频解码器已关闭，无法跳帧")
                return
            # 执行跳帧
            ret = self.cap.set(cv2.CAP_PROP_POS_FRAMES, target_frame)
            if ret:
                self.current_frame = target_frame
                self.current_video_time = target_frame * self.frame_duration
                sync_data["current_video_time"] = self.current_video_time
                print(f"视频线程：成功跳帧 {frame_offset} 帧，当前帧：{self.current_frame}")
            else:
                print(f"视频线程：跳帧 {frame_offset} 帧失败，重试")

    def release(self):
        """释放视频资源（+安全检查）"""
        if self.cap is not None and self.cap.isOpened():
            self.cap.release()
            print("视频解码器资源已释放")
        self.init_success = False


class AudioSyncThread(threading.Thread):
    """音频播放与同步控制线程，轻量设计"""

    def __init__(self, audio_path, video_fps, enable_sync=True):
        super().__init__(name="AudioSyncThread", daemon=True)
        self.audio_path = audio_path
        self.video_fps = video_fps
        self.enable_sync = enable_sync
        self.audio_total_duration = 0.0
        self.audio_start_time = 0.0
        self.audio_alive = True

    def init_audio(self):
        """初始化音频"""
        try:
            pygame.mixer.init(frequency=44100, buffer=1024)
            pygame.mixer.music.load(str(self.audio_path))
            # 获取音频时长（容错处理）
            audio_info = pygame.mixer.Sound(str(self.audio_path))
            self.audio_total_duration = max(audio_info.get_length(), 0.1)
            print(f"音频初始化成功：总时长{self.audio_total_duration:.2f}秒")
        except pygame.error as e:
            raise ValueError(f"音频初始化失败：{e}（请确保音频为WAV格式）") from e

    def calculate_sync_diff(self):
        """计算音画偏差"""
        current_audio_time = time.time() - self.audio_start_time
        current_audio_time = min(current_audio_time, self.audio_total_duration)
        with frame_lock:
            current_video_time = sync_data["current_video_time"]
        sync_diff = current_audio_time - current_video_time
        with frame_lock:
            sync_data["current_audio_time"] = current_audio_time
            sync_data["sync_diff"] = sync_diff
        return sync_diff

    def smooth_sync_adjust(self, sync_diff):
        """平滑同步调整"""
        sync_tolerance = 0.08
        adjust_window = 8
        frame_duration = 1 / self.video_fps

        if abs(sync_diff) <= sync_tolerance:
            return

        with frame_lock:
            if sync_diff > 0:
                total_need_skip = int(sync_diff / frame_duration)
                total_need_skip = min(total_need_skip, adjust_window)
                if total_need_skip > 0 and sync_data["need_seek_frames"] == 0:
                    sync_data["need_seek_frames"] = total_need_skip
                    print(f"音频线程：超前{sync_diff:.2f}秒，下发跳{total_need_skip}帧指令")
            else:
                total_need_delay = min(abs(sync_diff), 1)
                if total_need_delay > 0:
                    time.sleep(total_need_delay)
                    print(f"音频线程：滞后{abs(sync_diff):.2f}秒，已延迟{total_need_delay:.2f}秒")

    def run(self):
        """线程主逻辑"""
        try:
            self.init_audio()
            pygame.mixer.music.play()
            self.audio_start_time = time.time()
            print("音频线程：开始播放")

            while pygame.mixer.music.get_busy() and not stop_event.is_set():
                if self.enable_sync:
                    sync_diff = self.calculate_sync_diff()
                    self.smooth_sync_adjust(sync_diff)
                time.sleep(0.2)

            print("音频线程：播放结束")
        except Exception as e:
            print(f"音频线程：异常，{e}")
            stop_event.set()
        finally:
            pygame.mixer.music.stop()
            pygame.mixer.quit()
            self.audio_alive = False
            print("音频线程：资源已释放")


class VideoDrawThread(threading.Thread):
    """视频绘制线程"""

    def __init__(self, contour_supplier, scale=0.5):
        super().__init__(name="VideoDrawThread", daemon=True)
        self.contour_supplier = contour_supplier
        self.scale = scale
        self.tortoise = None
        self.screen = None
        self.video_fps = contour_supplier.fps
        self.frame_duration = contour_supplier.frame_duration
        self.video_center = (contour_supplier.width / 2, contour_supplier.height / 2)
        self.last_draw_time = time.time()

    def init_turtle(self):
        """初始化Turtle（确保在主线程或当前线程执行）"""
        try:
            self.screen = turtle.Screen()
            self.screen.tracer(0, 0)
            self.screen.bgcolor("black")
            # 限制窗口大小避免绘制压力
            window_width = min(self.contour_supplier.width * self.scale + 100, 1200)
            window_height = min(self.contour_supplier.height * self.scale + 100, 800)
            self.screen.setup(width=window_width, height=window_height)
            self.screen.title("轮廓动画（音画同步）")

            self.tortoise = turtle.Turtle()
            self.tortoise.speed(0)
            self.tortoise.hideturtle()
            self.tortoise.pencolor("white")
            self.tortoise.pensize(1)
            self.tortoise.penup()

            # 绑定窗口关闭事件
            self.screen.onscreenclick(lambda x, y: self.on_window_close())
            print("Turtle窗口初始化成功")
        except Exception as e:
            raise RuntimeError(f"Turtle初始化失败：{e}") from e

    def on_window_close(self):
        """窗口关闭事件处理"""
        print("视频线程：检测到窗口关闭操作")
        stop_event.set()
        if self.screen is not None:
            try:
                self.screen.bye()
            except Exception:
                pass

    def adjust_coordinate(self, points):
        """坐标转换优化"""
        if not points:
            return []
        cx, cy = self.video_center
        scale = self.scale
        return [((x - cx) * scale, (cy - y) * scale) for x, y in points]

    def draw_frame(self, contours):
        """绘制帧（+异常捕获）"""
        if not contours or stop_event.is_set():
            return
        if time.time() - self.last_draw_time > self.frame_duration * 3:
            print(f"视频线程：绘制超时（已跳过当前帧）")
            self.last_draw_time = time.time()
            return

        try:
            self.tortoise.clear()
            for contour in contours:
                adj_points = self.adjust_coordinate(contour)
                if len(adj_points) < 2:
                    continue
                self.tortoise.goto(adj_points[0])
                self.tortoise.pendown()
                for point in adj_points[1:]:
                    self.tortoise.goto(point)
                self.tortoise.penup()
            self.screen.update()
            self.last_draw_time = time.time()
        except Exception as e:
            # 仅当捕获到特定的".!canvas"无效命令错误时才终止音频线程
            if ".!canvas" in str(e):
                print(f"视频线程：检测到窗口已关闭（{str(e)}），终止所有线程")
                stop_event.set()
            else:
                print(f"视频线程：绘制帧异常，{e}（已跳过）")

    def run(self):
        """视频线程主逻辑"""
        try:
            if not self.contour_supplier.init_success:
                print("视频线程：视频解码器未初始化成功，终止")
                sync_data["video_alive"] = False
                return
            self.init_turtle()
            print("视频线程：开始绘制（按Ctrl+C或关闭窗口终止）")

            last_frame_time = time.time()
            frame_skip_count = 0
            max_skip_count = 10

            while not stop_event.is_set():
                # 检查视频是否播放完成
                with frame_lock:
                    if self.contour_supplier.current_frame >= self.contour_supplier.total_frames:
                        print("视频线程：所有帧绘制完成")
                        break

                # 处理跳帧指令
                with frame_lock:
                    need_seek = sync_data["need_seek_frames"]
                    if need_seek != 0 and frame_skip_count < max_skip_count:
                        self.contour_supplier.seek(need_seek)
                        sync_data["need_seek_frames"] = 0
                        frame_skip_count += 1
                    elif frame_skip_count >= max_skip_count:
                        print("已达最大连续跳帧数，暂停跳帧")
                        frame_skip_count = 0

                # 读取当前帧轮廓
                contour_read_start = time.time()
                contours = self.contour_supplier.read_contours()
                if time.time() - contour_read_start > self.frame_duration * 2:
                    print("轮廓读取超时（已跳过）")
                    contours = []

                # 绘制帧
                if contours:
                    self.draw_frame(contours)
                    frame_skip_count = 0
                else:
                    time.sleep(self.frame_duration * 0.5)

                # 控制帧率
                elapsed = time.time() - last_frame_time
                if elapsed < self.frame_duration:
                    sleep_time = self.frame_duration - elapsed - 0.001
                    if sleep_time > 0:
                        time.sleep(sleep_time)
                last_frame_time = time.time()

        except Exception as e:
            # 检查是否是窗口关闭导致的特定异常
            if ".!canvas" in str(e):
                print(f"视频线程：窗口已关闭（{str(e)}），终止所有线程")
                stop_event.set()
            else:
                print(f"视频线程：异常，{e}")
                stop_event.set()
        finally:
            sync_data["video_alive"] = False
            self.contour_supplier.release()
            if self.screen is not None:
                try:
                    self.screen.bye()
                except Exception:
                    pass
            print("视频线程：资源已释放，线程退出")


def main():
    """主函数 优化线程管理"""
    # 配置参数
    video_path = pathlib.Path("res/video.mp4")
    audio_path = pathlib.Path("res/video.wav")
    enable_audio = 1  # 开启声音
    enable_sync = 1  # 音画同步
    contour_threshold = 50  # 二值化阈值
    contour_max_points = 45  # 若轮廓点数超过此阈值，进行概括
    contour_min_area = 3  # 仅考虑大于此值的面积
    screen_scale = 0.4  # 画面缩放比例

    # 前置检查
    if not video_path.exists():
        print(f"错误：视频文件不存在 → {video_path.absolute()}")
        return
    if video_path.suffix.lower() not in [".mp4", ".avi", ".mov"]:
        print(f"错误：不支持的视频格式 → {video_path.suffix}")
        return

    if enable_audio and (not audio_path.exists() or audio_path.suffix.lower() != ".wav"):
        print(f"错误：音频文件不存在或格式错误 → {audio_path.absolute()}")
        return

    # 初始化视频解码器
    contour_supplier = None
    try:
        contour_supplier = ContourSupplier(
            video_path=video_path,
            threshold=contour_threshold,
            min_area=contour_min_area,
            max_points=contour_max_points
        )
    except Exception as e:
        print(f"视频解码器初始化失败：{e}")
        return

    # 启动线程
    threads = []
    try:
        # 启动视频线程
        video_thread = VideoDrawThread(
            contour_supplier=contour_supplier,
            scale=screen_scale
        )
        video_thread.start()
        threads.append(video_thread)
        time.sleep(1.5)  # 等待视频线程初始化
        set_thread_priority(video_thread)

        # 启动音频线程
        audio_thread = None
        if enable_audio:
            audio_thread = AudioSyncThread(
                audio_path=audio_path,
                video_fps=contour_supplier.fps,
                enable_sync=enable_sync
            )
            audio_thread.start()
            threads.append(audio_thread)
        print("主程序：所有线程已启动")

        # 主线程监控
        while not stop_event.is_set():
            if not video_thread.is_alive() and sync_data.get("video_alive", False):
                print("主程序：视频线程异常退出，触发停止信号")
                stop_event.set()
                break

            if enable_audio and audio_thread is not None and not audio_thread.is_alive():
                print("主程序：音频线程已退出，继续播放视频")
                enable_audio = False

            with frame_lock:
                if contour_supplier.current_frame >= contour_supplier.total_frames:
                    print("主程序：视频播放完成")
                    stop_event.set()
                    break

            time.sleep(0.5)

    except Exception as e:
        print(f"主程序异常：{e}")
        stop_event.set()
    finally:
        print("\n主程序：开始清理资源")
        stop_event.set()

        # 等待线程退出
        for thread in threads:
            if thread.is_alive():
                thread.join(timeout=2)
                print(f"主程序：{thread.name} 线程已退出")

        # 释放资源
        if contour_supplier is not None:
            contour_supplier.release()

        print("主程序：所有资源清理完成，程序退出")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n主程序：捕获Ctrl+C，强制退出")
        stop_event.set()
    except Exception as e:
        print(f"\n主程序全局异常：{e}")
