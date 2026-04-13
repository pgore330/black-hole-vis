#!/usr/bin/env python3
"""
Animated Black Hole - Rotating Camera View
Creates a 3D animation by rendering from different camera angles
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from multiprocessing import Pool, cpu_count
import time
import os

class AnimatedBlackHole:
    """
    Ray tracer with camera rotation for 3D animation
    """

    def __init__(self, mass=1.0, spin=0.8, width=800, height=800):
        self.M = mass
        self.a = spin * mass
        self.width = width
        self.height = height
        self.rs = 2 * self.M
        self.r_outer = self.M + np.sqrt(max(self.M**2 - self.a**2, 0.01))
        self.disk_inner = 3.0 * self.M
        self.disk_outer = 12.0 * self.M
        self.disk_thickness = 0.15

    def rotate_point(self, point, angle_h, angle_v):
        """Rotate point around origin (camera rotation)"""
        # Horizontal rotation (around Y axis)
        cos_h, sin_h = np.cos(angle_h), np.sin(angle_h)
        rot_h = np.array([
            [cos_h, 0, sin_h],
            [0, 1, 0],
            [-sin_h, 0, cos_h]
        ])

        # Vertical rotation (around X axis)
        cos_v, sin_v = np.cos(angle_v), np.sin(angle_v)
        rot_v = np.array([
            [1, 0, 0],
            [0, cos_v, -sin_v],
            [0, sin_v, cos_v]
        ])

        return rot_v @ rot_h @ point

    def trace_ray(self, pixel_coords, camera_angle_h, camera_angle_v, camera_distance=25.0, time_offset=0.0):
        """Ray trace with camera rotation"""
        x_pixel, y_pixel = pixel_coords

        # Camera coordinates
        aspect = self.width / self.height
        x_cam = ((x_pixel / self.width) - 0.5) * 2 * aspect * 12
        y_cam = ((y_pixel / self.height) - 0.5) * 2 * 12

        # Initial ray in camera space
        pos_cam = np.array([x_cam, y_cam, camera_distance])
        vel_cam = np.array([0.0, 0.0, -1.0])

        # Rotate to world space
        pos = self.rotate_point(pos_cam, camera_angle_h, camera_angle_v)
        vel = self.rotate_point(vel_cam, camera_angle_h, camera_angle_v)

        dt = 0.08
        max_steps = 800

        for step in range(max_steps):
            r = np.linalg.norm(pos)

            if r < self.r_outer * 1.5:
                return np.array([0.0, 0.0, 0.0])

            if r > 80:
                return np.array([0.005, 0.005, 0.02])

            # Disk intersection
            if abs(pos[2]) < self.disk_thickness:
                r_cyl = np.sqrt(pos[0]**2 + pos[1]**2)
                if self.disk_inner < r_cyl < self.disk_outer:
                    return self.get_disk_color(pos, r_cyl, time_offset)

            # Gravity
            if r > 0.1:
                r2 = r * r
                r3 = r2 * r
                gm_over_r3 = (1.5 * self.rs) / r3
                r_hat = -pos / r
                accel = r_hat * gm_over_r3

                # Frame dragging
                if abs(self.a) > 0.01:
                    tangent = np.array([-pos[1], pos[0], 0])
                    tangent_norm = np.linalg.norm(tangent)
                    if tangent_norm > 0.01:
                        tangent = tangent / tangent_norm
                        dragging = self.a * self.rs / (r3 + 1e-10)
                        accel += tangent * dragging * 0.5

                vel = vel + accel * dt
                vel = vel / np.linalg.norm(vel)

            pos = pos + vel * dt

        return np.array([0.005, 0.005, 0.02])

    def get_disk_color(self, pos, r, time_offset):
        """Disk coloring with temperature and doppler"""
        norm_r = (r - self.disk_inner) / (self.disk_outer - self.disk_inner)
        temp_factor = 1.0 / (norm_r + 0.1)

        if temp_factor > 2.5:
            color = np.array([0.9, 0.95, 1.0])
            base_intensity = 1.8
        elif temp_factor > 1.5:
            color = np.array([1.0, 0.98, 0.85])
            base_intensity = 1.5
        elif temp_factor > 0.8:
            color = np.array([1.0, 0.8, 0.4])
            base_intensity = 1.2
        else:
            color = np.array([1.0, 0.5, 0.2])
            base_intensity = 0.9

        phi = np.arctan2(pos[1], pos[0])
        v_rot = np.sqrt(self.M / r) * 0.3
        doppler_shift = np.sin(phi + time_offset * 0.5) * v_rot
        doppler_factor = 1.0 + doppler_shift * 1.5

        intensity = base_intensity * (1.0 - norm_r**0.7) * doppler_factor

        # Turbulence
        turbulence = np.sin(phi * 8 + r * 5 + time_offset * 2) * 0.15
        turbulence += np.sin(phi * 15 - r * 3 + time_offset * 3) * 0.1
        intensity *= (1.0 + turbulence)

        # Spiral arms
        spiral = np.sin(phi * 3 - np.log(r + 1) * 5 + time_offset) * 0.2
        intensity *= (1.0 + spiral)

        intensity *= np.exp(-norm_r * 0.5)

        return color * intensity

    def render_frame(self, camera_angle_h, camera_angle_v, time_offset, num_processes=None):
        """Render a single frame"""
        if num_processes is None:
            num_processes = max(1, cpu_count() - 1)

        pixels = [(x, y, camera_angle_h, camera_angle_v, 25.0, time_offset)
                  for y in range(self.height)
                  for x in range(self.width)]

        with Pool(num_processes) as pool:
            results = pool.starmap(self._trace_wrapper, pixels)

        image = np.array(results).reshape(self.height, self.width, 3)
        return self.post_process(image)

    def _trace_wrapper(self, x, y, angle_h, angle_v, distance, time_offset):
        """Wrapper for multiprocessing"""
        return self.trace_ray((x, y), angle_h, angle_v, distance, time_offset)

    def post_process(self, image):
        """Apply bloom and tone mapping"""
        image = np.clip(image, 0, 10)

        try:
            from scipy.ndimage import gaussian_filter
            bright_mask = np.mean(image, axis=2) > 0.8
            glow = np.zeros_like(image)
            glow[bright_mask] = image[bright_mask] * 0.5

            for i in range(3):
                glow[:,:,i] = gaussian_filter(glow[:,:,i], sigma=10)

            image = image + glow
        except ImportError:
            pass

        image = image / (image + 1.0)
        image = np.power(image, 0.9)
        return np.clip(image, 0, 1)


def create_animation(num_frames=60, fps=30):
    """
    Create rotating animation
    """
    print("=" * 70)
    print("BLACK HOLE 3D ANIMATION - ROTATING CAMERA")
    print("=" * 70)
    print()

    # Smaller resolution for animation (faster rendering)
    renderer = AnimatedBlackHole(mass=1.0, spin=0.8, width=600, height=600)

    print(f"Animation parameters:")
    print(f"  Frames: {num_frames}")
    print(f"  FPS: {fps}")
    print(f"  Duration: {num_frames/fps:.1f}s")
    print(f"  Resolution: {renderer.width}x{renderer.height}")
    print()

    # Create output directory for frames
    os.makedirs('frames', exist_ok=True)

    # Render each frame
    frames = []
    for frame in range(num_frames):
        progress = frame / num_frames
        print(f"\nFrame {frame+1}/{num_frames} ({progress*100:.1f}%)")

        # Camera rotation (full 360 degree rotation)
        angle_h = progress * 2 * np.pi  # Horizontal rotation
        angle_v = np.pi / 6 + np.sin(progress * 2 * np.pi) * 0.15  # Slight vertical motion

        # Time for disk animation
        time_offset = progress * 10

        # Render frame
        start = time.time()
        frame_img = renderer.render_frame(angle_h, angle_v, time_offset)
        elapsed = time.time() - start

        print(f"  Rendered in {elapsed:.1f}s")

        frames.append(frame_img)

        # Save frame
        plt.imsave(f'frames/frame_{frame:04d}.png', frame_img)

    print("\n" + "=" * 70)
    print("Rendering complete!")
    print(f"Frames saved in: frames/")
    print()

    # Create animation
    print("Creating animation file...")

    fig, ax = plt.subplots(figsize=(10, 10), facecolor='black')
    ax.axis('off')

    im = ax.imshow(frames[0])
    title = ax.set_title('Black Hole - 3D View', color='white', fontsize=16, pad=20)

    def update(frame):
        im.set_array(frames[frame])
        return [im]

    anim = animation.FuncAnimation(fig, update, frames=num_frames,
                                   interval=1000/fps, blit=True, repeat=True)

    # Save as MP4 (requires ffmpeg)
    try:
        output_file = 'blackhole_animation.mp4'
        anim.save(output_file, writer='ffmpeg', fps=fps, bitrate=3000,
                  extra_args=['-vcodec', 'libx264'])
        print(f"✓ Animation saved as: {output_file}")
    except Exception as e:
        print(f"Could not save MP4 (ffmpeg may not be installed): {e}")

    # Save as GIF (fallback)
    try:
        output_file = 'blackhole_animation.gif'
        anim.save(output_file, writer='pillow', fps=fps)
        print(f"✓ Animation saved as: {output_file}")
    except Exception as e:
        print(f"Could not save GIF: {e}")

    print()
    print("Opening preview...")
    plt.show()


def main():
    # Adjust these parameters:
    # - num_frames: more frames = smoother but slower (30-120)
    # - fps: frames per second (24-60)

    # Quick preview (low quality, fast)
    # create_animation(num_frames=24, fps=12)

    # Good quality (default)
    create_animation(num_frames=60, fps=30)

    # High quality (slow)
    # create_animation(num_frames=120, fps=30)


if __name__ == "__main__":
    main()
