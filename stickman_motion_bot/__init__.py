"""Standalone 2D Skeletal IK & Multi-Actor Stickman Motion Bot for History & Storytelling.

Completely isolated from stickman_video_bot, emulator_bot, custom_video_bot,
uploader_bot, and publisher. Zero shared runtime state or output folders.
"""

from .canvas_engine import render_canvas_motion_video
from .schemas import ActorTrack, CameraTrack, MotionProject, MotionScene, WorldProp

__all__ = [
    "ActorTrack",
    "CameraTrack",
    "MotionProject",
    "MotionScene",
    "WorldProp",
    "render_canvas_motion_video",
]
