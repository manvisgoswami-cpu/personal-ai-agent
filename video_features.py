"""Video features: 3D cinematic (Blender), voice-over (free TTS), video editing (FFmpeg).
Sab free/open-source. Jo tool install nahi, uska saaf message milta hai."""
import json, os, shutil, subprocess, sys, textwrap
from pathlib import Path

BASE = Path(__file__).parent
OUT = BASE / "output"
OUT.mkdir(exist_ok=True)

def _run(cmd, timeout=3600):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout + r.stderr)[-3000:]

def check_tools():
    tools = {}
    for name in ("ffmpeg", "blender", "python"):
        tools[name] = shutil.which(name) or shutil.which(name + ".exe") or "NAHI MILA"
    try:
        import edge_tts  # noqa
        tools["edge-tts (voice)"] = "OK"
    except ImportError:
        tools["edge-tts (voice)"] = "NAHI — pip install edge-tts"
    return "\n".join(f"{k}: {v}" for k, v in tools.items())

# ---------- Voice-over (free) ----------
def voice_over(text, out_name="voice.mp3", voice="hi-IN-SwaraNeural"):
    """edge-tts se free Hindi voice-over. Awazein: hi-IN-SwaraNeural (mahila),
    hi-IN-MadhurNeural (purush). Internet chahiye."""
    out = OUT / out_name
    code, log = _run([sys.executable, "-m", "edge_tts", "--voice", voice,
                      "--text", text, "--write-media", str(out)], timeout=600)
    if code != 0 or not out.exists():
        return f"Voice nahi bani. Pehle chalao: pip install edge-tts\n{log}"
    return f"Voice-over taiyaar: {out}"

def voice_over_file(text_file, out_name="voice.mp3", voice="hi-IN-SwaraNeural"):
    text = Path(text_file).read_text(encoding="utf-8")
    return voice_over(text, out_name, voice)

# ---------- 3D Cinematic (Blender, free) ----------
BLENDER_SCENE = '''
import bpy, math, random, sys
argv = sys.argv[sys.argv.index("--") + 1:]
out_path, seconds, theme = argv[0], float(argv[1]), argv[2]
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete()
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT" if hasattr(scene, "eevee") else "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = 1280, 720
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, int(seconds * 24)
scene.render.filepath = out_path
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"; scene.render.ffmpeg.codec = "H264"

def mat(name, color):
    m = bpy.data.materials.new(name); m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (*color, 1)
    return m

# Zameen
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
bpy.context.object.data.materials.append(mat("ground", (0.25, 0.45, 0.25)))
# Ghar/dhaba jaisi building
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 4, 1))
house = bpy.context.object; house.scale = (2.2, 1.4, 1.1)
house.data.materials.append(mat("house", (0.85, 0.65, 0.45)))
bpy.ops.mesh.primitive_cone_add(radius1=3.4, depth=1.6, location=(0, 4, 3.1))
bpy.context.object.data.materials.append(mat("roof", (0.7, 0.25, 0.15)))
# Ped
for x in (-6, 6, -9, 9):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.25, depth=2.4, location=(x, 2, 1.2))
    bpy.context.object.data.materials.append(mat("trunk", (0.4, 0.25, 0.12)))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.5, location=(x, 2, 3.6))
    bpy.context.object.data.materials.append(mat("leaves", (0.15, 0.55, 0.2)))
# Character (3D cartoon style: shareer + sir, chalte hue)
bpy.ops.mesh.primitive_capsule_add(radius=0.45, depth=0.9, location=(-3, 0, 1.0)) \
    if hasattr(bpy.ops.mesh, "primitive_capsule_add") else \
    bpy.ops.mesh.primitive_cylinder_add(radius=0.45, depth=1.4, location=(-3, 0, 1.0))
body = bpy.context.object; body.data.materials.append(mat("body", (0.9, 0.45, 0.15)))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.42, location=(-3, 0, 2.05))
head = bpy.context.object; head.data.materials.append(mat("skin", (0.95, 0.75, 0.55)))
for obj in (body, head):
    obj.keyframe_insert("location", frame=1)
    obj.location.x = 3
    obj.keyframe_insert("location", frame=int(seconds * 24))
# Roshni (cinematic sun)
bpy.ops.object.light_add(type="SUN", location=(6, -6, 12))
sun = bpy.context.object; sun.data.energy = 4
sun.rotation_euler = (math.radians(50), 0, math.radians(35))
# Camera (cinematic dolly move)
bpy.ops.object.camera_add(location=(-7, -11, 3.2))
cam = bpy.context.object; scene.camera = cam
cam.rotation_euler = (math.radians(78), 0, math.radians(-8))
cam.keyframe_insert("location", frame=1)
cam.location = (5, -9, 4.2)
cam.keyframe_insert("location", frame=int(seconds * 24))
bpy.ops.render.render(animation=True)
print("RENDER DONE", out_path)
'''

def make_3d_scene(out_name="scene.mp4", seconds=10, theme="village"):
    """Blender se asli 3D cinematic scene render karta hai (free).
    Blender install: blender.org se. Render time laptop par depend karta hai."""
    blender = shutil.which("blender") or shutil.which("blender.exe")
    if not blender:
        return ("Blender install nahi hai. blender.org se free install karo, "
                "phir dobara bolo. Bina Blender ke 3D render nahi hoga.")
    script = OUT / "blender_scene.py"
    script.write_text(BLENDER_SCENE, encoding="utf-8")
    out = OUT / out_name
    code, log = _run([blender, "-b", "--python", str(script), "--",
                      str(out), str(seconds), theme])
    if not out.exists():
        return f"Render fail hua:\n{log}"
    return f"3D cinematic scene taiyaar: {out}"

# ---------- Video editing (FFmpeg, free) ----------
def _ffmpeg(args, out):
    if not shutil.which("ffmpeg"):
        return "FFmpeg install nahi hai. ffmpeg.org se free install karo."
    code, log = _run(["ffmpeg", "-y", *args, str(out)])
    return f"Taiyaar: {out}" if out.exists() else f"Edit fail:\n{log}"

def trim_video(src, start, end, out_name="trim.mp4"):
    return _ffmpeg(["-i", src, "-ss", str(start), "-to", str(end), "-c", "copy"], OUT / out_name)

def merge_videos(files, out_name="merged.mp4"):
    lst = OUT / "merge_list.txt"
    lst.write_text("\n".join(f"file '{Path(f).resolve()}'" for f in files), encoding="utf-8")
    return _ffmpeg(["-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy"], OUT / out_name)

def add_voice(video, audio, out_name="with_voice.mp4"):
    return _ffmpeg(["-i", video, "-i", audio, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-shortest"], OUT / out_name)

def add_music(video, music, volume=0.15, out_name="with_music.mp4"):
    return _ffmpeg(["-i", video, "-i", music, "-filter_complex",
                    f"[1:a]volume={volume}[m];[0:a][m]amix=inputs=2:duration=first",
                    "-c:v", "copy"], OUT / out_name)

def add_captions(video, srt_file, out_name="captioned.mp4"):
    return _ffmpeg(["-i", video, "-vf", f"subtitles={srt_file}", "-c:a", "copy"], OUT / out_name)

def make_vertical(video, out_name="vertical.mp4"):
    """Reels/Shorts ke liye 9:16."""
    return _ffmpeg(["-i", video, "-vf",
                    "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
                    "-c:a", "copy"], OUT / out_name)

def make_thumbnail(video, text, out_name="thumbnail.jpg"):
    return _ffmpeg(["-i", video, "-ss", "1", "-vframes", "1", "-vf",
                    f"drawtext=text='{text}':fontsize=64:fontcolor=white:"
                    "borderw=3:x=(w-text_w)/2:y=h-140"], OUT / out_name)

def loop_to_duration(video, minutes, out_name="long.mp4"):
    """Chhote 3D clips ko loop karke lambi video (voice-over ke saath use karo)."""
    return _ffmpeg(["-stream_loop", "-1", "-i", video, "-t", str(int(minutes * 60)),
                    "-c", "copy"], OUT / out_name)

# ---------- Pura pipeline: kahani -> long video ----------
def make_long_video(story_text, title="meri-kahani", minutes=10, voice="hi-IN-SwaraNeural"):
    """1) Voice-over banao 2) 3D scene render karo 3) Loop + voice jod kar long video.
    Imaandaari: 3D scene ek hi environment ka hoga, kahani ke har scene ka alag
    render chahiye to make_3d_scene baar-baar chalao aur merge_videos karo."""
    steps = []
    steps.append(voice_over(story_text, f"{title}-voice.mp3", voice))
    steps.append(make_3d_scene(f"{title}-scene.mp4", seconds=30))
    scene = OUT / f"{title}-scene.mp4"
    if scene.exists():
        steps.append(loop_to_duration(str(scene), minutes, f"{title}-long.mp4"))
        steps.append(add_voice(str(OUT / f"{title}-long.mp4"),
                               str(OUT / f"{title}-voice.mp3"), f"{title}-final.mp4"))
    return "\n".join(steps)
