# Black Hole Visualization Guide

## What You Have

I've created a complete black hole visualization suite with multiple rendering options:

### 🎯 **Recommended Order**

1. **Start with the advanced ray tracer** (best quality, realistic physics)
2. **Then create the 3D animation** (if you want a rotating view)

---

## Files Overview

### Main Scripts

| Script | Quality | Speed | Description |
|--------|---------|-------|-------------|
| `blackhole_advanced.py` | ⭐⭐⭐⭐⭐ | 2-5 min | **BEST** - Proper Kerr metric, multiprocessing |
| `blackhole_animation.py` | ⭐⭐⭐⭐ | 10-30 min | 3D rotating animation (60 frames) |
| `blackhole.py` | ⭐⭐⭐ | 1-2 min | Original ray tracer |
| `blackhole_fast.py` | ⭐⭐ | 10 sec | Fast analytical approximation |
| `demo.py` | ⭐ | instant | Quick preview |

### Utility Scripts

- `test_setup.py` - Check dependencies
- `requirements.txt` - Install Python packages

---

## Quick Start

### 1. Install Dependencies (if needed)

```bash
pip install -r requirements.txt
```

### 2. Test Setup

```bash
python3 test_setup.py
```

### 3. Run Advanced Ray Tracer (RECOMMENDED)

```bash
python3 blackhole_advanced.py
```

**What it does:**
- Uses proper Kerr metric for rotating black holes
- Multiprocessing for faster rendering
- Realistic gravitational lensing
- Temperature gradients (blue-white hot → red-orange cool)
- Doppler shift effects
- Spiral structure in accretion disk

**Output:** `blackhole_raytraced.png`

**Time:** ~2-5 minutes (depends on CPU cores)

### 4. Create 3D Animation (OPTIONAL)

```bash
python3 blackhole_animation.py
```

**What it does:**
- Rotates camera 360° around black hole
- Renders 60 frames (2 second loop at 30fps)
- Shows disk from different angles
- Animated accretion disk rotation

**Output:** 
- `blackhole_animation.mp4` (if ffmpeg installed)
- `blackhole_animation.gif` (fallback)
- `frames/` directory with individual frames

**Time:** ~10-30 minutes depending on CPU

---

## Customization

### Advanced Ray Tracer

Edit `blackhole_advanced.py`:

```python
# Line ~271: Adjust resolution
renderer = KerrBlackHole(mass=1.0, spin=0.8, width=1200, height=1200)
# Try: 800x800 (fast), 1600x1600 (slow, high quality)

# Line ~272: Change black hole spin
spin=0.8  # 0.0 = non-rotating, 0.99 = near maximal
```

### Animation

Edit `blackhole_animation.py`:

```python
# Line ~264: Change animation quality
create_animation(num_frames=60, fps=30)
# Try: num_frames=24 for quick preview
# Try: num_frames=120 for smoother animation

# Line ~175: Change resolution
renderer = AnimatedBlackHole(mass=1.0, spin=0.8, width=600, height=600)
# Try: 400x400 (faster), 800x800 (slower, better quality)
```

---

## Physics Behind It

### Gravitational Lensing
Light bends around the black hole due to spacetime curvature. The code traces photon paths through curved spacetime using geodesic equations.

### Kerr Metric
For rotating black holes (spin parameter `a`), we use the Kerr metric which includes:
- Frame dragging (spacetime rotation)
- Ergosphere effects
- More realistic photon orbits

### Accretion Disk
- **Inner edge:** ~3x Schwarzschild radius (innermost stable orbit)
- **Outer edge:** ~12x Schwarzschild radius
- **Temperature:** Decreases with distance from black hole
- **Rotation:** Keplerian velocity profile (v ∝ 1/√r)
- **Doppler shift:** Approaching side appears brighter (blue-shifted)

### Features You'll See
1. **Event horizon** - Black center
2. **Primary disk** - Bright ring in front
3. **Secondary disk** - Dimmer ring behind/above (light bent over the top)
4. **Photon ring** - Bright ring just outside event horizon
5. **Relativistic beaming** - One side brighter due to rotation
6. **Spiral arms** - Turbulent structure in disk

---

## Troubleshooting

### "Module not found"
```bash
pip install numpy matplotlib scipy pillow
```

### Animation won't save as MP4
Install ffmpeg:
```bash
# Mac
brew install ffmpeg

# Linux
sudo apt install ffmpeg
```
Falls back to GIF automatically if ffmpeg not found.

### Too slow
- Reduce resolution in the code
- For animation: reduce `num_frames` or image size
- Use `blackhole_fast.py` for quick preview

### Out of memory
- Reduce resolution
- Close other applications
- Use fewer CPU cores (edit `num_processes` parameter)

---

## What Makes This Realistic?

Unlike the fast version you saw before, the advanced ray tracer:

✓ Uses proper geodesic integration (light paths in curved spacetime)  
✓ Implements Kerr metric for rotating black holes  
✓ Includes frame dragging effects  
✓ Realistic temperature-based coloring  
✓ Doppler shift from rotation  
✓ Turbulence and spiral structure  
✓ Proper bloom and HDR tone mapping  

This is similar to the techniques used for rendering Gargantua in "Interstellar"!

---

## Tips

- **First time?** Run `blackhole_advanced.py` - it's the best quality
- **Want animation?** Be patient, it takes time but looks amazing
- **Quick preview?** Use `demo.py` or `blackhole_fast.py`
- **Experimenting?** Lower resolution for faster iteration

Enjoy! 🌌
