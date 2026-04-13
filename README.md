# Black Hole Visualization - Gargantua Style

A Python-based visualization of a rotating black hole with an accretion disk, inspired by the Gargantua black hole from the movie "Interstellar".

## Features

- **Gravitational Lensing**: Simulates light bending around the black hole
- **Accretion Disk**: Temperature gradient from hot inner regions (blue-white) to cooler outer regions (red-orange)
- **Doppler Effects**: Simplified redshift/blueshift simulation
- **Realistic Rendering**: Ray tracing approach for authentic appearance

## Installation

1. Make sure you have Python 3.7+ installed
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Option 1: Advanced Ray-Traced Version (BEST QUALITY) ⭐

Run the advanced ray tracer with Kerr metric and multiprocessing:

```bash
python blackhole_advanced.py
```

This uses proper geodesic integration and produces the most realistic gravitational lensing. Takes 2-5 minutes. Image saved as `blackhole_raytraced.png`.

### Option 2: 3D Animation (ROTATING CAMERA) 🎬

Create a rotating animation around the black hole:

```bash
python blackhole_animation.py
```

Renders 60 frames showing the black hole from different angles. Takes 10-30 minutes depending on your CPU. Saves as `blackhole_animation.mp4` or `.gif`.

### Option 3: Original Ray-Traced Version

Run the main visualization with full ray tracing:

```bash
python blackhole.py
```

The script will render the black hole and display it in a window. Image saved as `blackhole_render.png`.

### Option 4: Fast Analytical Version (Quick Preview)

For a faster render using analytical approximations:

```bash
python blackhole_fast.py
```

This version renders in seconds instead of minutes. Image saved as `blackhole_fast_render.png`.

### Performance

- **Resolution factor** (in code): Controls render quality
  - `0.25` - Fast preview (~15-30 seconds)
  - `0.5` - Good quality (~1-2 minutes) **[default]**
  - `1.0` - Full quality (~5-10 minutes)

You can adjust this in the `main()` function by changing the `resolution` variable.

## How It Works

1. **Ray Tracing**: Each pixel traces a ray from the camera through space
2. **Gravitational Deflection**: Rays bend according to simplified Schwarzschild metric
3. **Disk Intersection**: When rays hit the accretion disk, color is calculated based on:
   - Temperature (distance from black hole)
   - Doppler shift (rotation direction)
   - Turbulence (variation in brightness)
4. **Event Horizon**: Rays that get too close are absorbed (appear black)

## Customization

Edit the `BlackHoleRenderer` class parameters to customize:

- `disk_inner_radius` / `disk_outer_radius`: Disk size
- `inclination`: Viewing angle
- `black_hole_radius`: Size of the event horizon
- Temperature colors in `get_disk_color()`

## Requirements

- Python 3.7+
- NumPy
- Matplotlib
- SciPy (optional, for post-processing bloom effects)

## Examples

The default rendering produces an image similar to Gargantua, with:
- A dark central region (event horizon)
- A bright, warped accretion disk
- Light bending above and below the black hole
- Temperature gradient from blue-white (hot) to red-orange (cool)

Enjoy exploring the visualization! 🌌
