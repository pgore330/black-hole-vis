#!/usr/bin/env python3
"""
Advanced Black Hole Ray Tracer with Realistic Gravitational Lensing
Uses Kerr metric approximation for rotating black holes
"""

import numpy as np
import matplotlib.pyplot as plt
from multiprocessing import Pool, cpu_count
import time

class KerrBlackHole:
    """
    Schwarzschild/Kerr black hole ray tracer
    Implements geodesic equation for light paths around spinning black holes
    """

    def __init__(self, mass=1.0, spin=0.8, width=1200, height=1200):
        self.M = mass  # Black hole mass
        self.a = spin * mass  # Angular momentum parameter (0 to M)
        self.width = width
        self.height = height

        # Derived parameters
        self.rs = 2 * self.M  # Schwarzschild radius
        self.r_inner = self.M + np.sqrt(self.M**2 - self.a**2)  # Inner event horizon
        self.r_outer = self.M + np.sqrt(self.M**2 - self.a**2)  # Outer event horizon

        # Accretion disk parameters
        self.disk_inner = 3.0 * self.M
        self.disk_outer = 12.0 * self.M
        self.disk_thickness = 0.15

    def trace_ray(self, pixel_coords, camera_distance=25.0, time_offset=0.0):
        """
        Ray trace a single pixel with proper geodesic integration
        """
        x_pixel, y_pixel = pixel_coords

        # Convert pixel to camera coordinates
        aspect = self.width / self.height
        x_cam = ((x_pixel / self.width) - 0.5) * 2 * aspect * 12
        y_cam = ((y_pixel / self.height) - 0.5) * 2 * 12

        # Initial position and direction
        pos = np.array([x_cam, y_cam, camera_distance], dtype=np.float64)
        vel = np.array([0.0, 0.0, -1.0], dtype=np.float64)

        # Integration parameters
        dt = 0.08
        max_steps = 800

        for step in range(max_steps):
            r = np.linalg.norm(pos)

            # Check if hit event horizon
            if r < self.r_outer * 1.5:
                return np.array([0.0, 0.0, 0.0])  # Black

            # Check if escaped to infinity
            if r > 80:
                # Far field - dark blue background
                return np.array([0.005, 0.005, 0.02])

            # Check intersection with accretion disk (z = 0 plane)
            if abs(pos[2]) < self.disk_thickness:
                r_cylindrical = np.sqrt(pos[0]**2 + pos[1]**2)

                if self.disk_inner < r_cylindrical < self.disk_outer:
                    return self.get_disk_color(pos, r_cylindrical, time_offset)

            # Compute gravitational acceleration (Schwarzschild approximation)
            if r > 0.1:
                # Effective potential for photon orbits
                r2 = r * r
                r3 = r2 * r

                # Gravitational force (simplified Kerr metric)
                gm_over_r3 = (1.5 * self.rs) / r3

                # Direction toward black hole
                r_hat = -pos / r

                # Acceleration includes geodesic effects
                accel = r_hat * gm_over_r3

                # Add frame dragging effect for Kerr black hole
                if abs(self.a) > 0.01:
                    # Simplified frame dragging
                    tangent = np.array([-pos[1], pos[0], 0])
                    tangent_norm = np.linalg.norm(tangent)
                    if tangent_norm > 0.01:
                        tangent = tangent / tangent_norm
                        dragging_strength = self.a * self.rs / (r3 + 1e-10)
                        accel += tangent * dragging_strength * 0.5

                # Update velocity and position (leapfrog integration)
                vel = vel + accel * dt
                vel = vel / np.linalg.norm(vel)  # Normalize (light speed = 1)

            pos = pos + vel * dt

        return np.array([0.005, 0.005, 0.02])  # Background

    def get_disk_color(self, pos, r, time_offset):
        """
        Calculate disk color with temperature gradient, doppler shift, and turbulence
        """
        # Normalized radius
        norm_r = (r - self.disk_inner) / (self.disk_outer - self.disk_inner)

        # Temperature gradient (blackbody radiation)
        # Inner regions are hotter (shorter wavelength = bluer)
        temp_factor = 1.0 / (norm_r + 0.1)

        # Base color from temperature
        if temp_factor > 2.5:
            # Very hot - blue white
            color = np.array([0.9, 0.95, 1.0])
            base_intensity = 1.8
        elif temp_factor > 1.5:
            # Hot - white yellow
            color = np.array([1.0, 0.98, 0.85])
            base_intensity = 1.5
        elif temp_factor > 0.8:
            # Medium - yellow orange
            color = np.array([1.0, 0.8, 0.4])
            base_intensity = 1.2
        else:
            # Cool - red orange
            color = np.array([1.0, 0.5, 0.2])
            base_intensity = 0.9

        # Angle in disk
        phi = np.arctan2(pos[1], pos[0])

        # Doppler shift from rotation (disk rotates counter-clockwise)
        # Velocity increases closer to black hole (Keplerian rotation)
        v_rot = np.sqrt(self.M / r) * 0.3  # Rotation speed
        doppler_shift = np.sin(phi) * v_rot

        # Blue shift = brighter, red shift = dimmer
        doppler_factor = 1.0 + doppler_shift * 1.5

        # Radial intensity falloff
        intensity = base_intensity * (1.0 - norm_r**0.7) * doppler_factor

        # Add turbulence and detail
        turbulence = np.sin(phi * 8 + r * 5 + time_offset * 2) * 0.15
        turbulence += np.sin(phi * 15 - r * 3 + time_offset * 3) * 0.1
        turbulence += np.sin(phi * 25 + r * 8) * 0.05
        intensity *= (1.0 + turbulence)

        # Add spiral arms
        spiral = np.sin(phi * 3 - np.log(r + 1) * 5 + time_offset) * 0.2
        intensity *= (1.0 + spiral)

        # Distance-based brightness falloff
        intensity *= np.exp(-norm_r * 0.5)

        return color * intensity

    def render(self, camera_distance=25.0, time_offset=0.0, num_processes=None):
        """
        Render the full image with multiprocessing
        """
        if num_processes is None:
            num_processes = max(1, cpu_count() - 1)

        print(f"Rendering {self.width}x{self.height} with {num_processes} processes...")
        start_time = time.time()

        # Create list of all pixels
        pixels = [(x, y, camera_distance, time_offset)
                  for y in range(self.height)
                  for x in range(self.width)]

        # Process in parallel
        with Pool(num_processes) as pool:
            results = pool.starmap(self._trace_wrapper, pixels)

        # Reshape results into image
        image = np.array(results).reshape(self.height, self.width, 3)

        elapsed = time.time() - start_time
        print(f"Rendering complete in {elapsed:.1f}s ({elapsed/60:.1f} minutes)")

        return image

    def _trace_wrapper(self, x, y, camera_distance, time_offset):
        """Wrapper for multiprocessing"""
        return self.trace_ray((x, y), camera_distance, time_offset)

    def apply_post_processing(self, image):
        """Apply bloom and tone mapping"""
        # Clip
        image = np.clip(image, 0, 10)

        # Simple bloom
        try:
            from scipy.ndimage import gaussian_filter

            # Extract bright regions
            bright_mask = np.mean(image, axis=2) > 0.8
            glow = np.zeros_like(image)
            glow[bright_mask] = image[bright_mask] * 0.5

            # Blur the glow
            for i in range(3):
                glow[:,:,i] = gaussian_filter(glow[:,:,i], sigma=15)

            image = image + glow
        except ImportError:
            pass

        # Tone mapping (HDR to LDR)
        image = image / (image + 1.0)

        # Increase contrast
        image = np.power(image, 0.9)

        return np.clip(image, 0, 1)


def main():
    print("=" * 70)
    print("ADVANCED BLACK HOLE RAY TRACER - KERR METRIC")
    print("=" * 70)
    print()

    # Create black hole renderer
    # Adjust resolution here: 800x800 = fast, 1200x1200 = good, 1600x1600 = great
    renderer = KerrBlackHole(mass=1.0, spin=0.8, width=1200, height=1200)

    print("Black hole parameters:")
    print(f"  Mass: {renderer.M}")
    print(f"  Spin: {renderer.a/renderer.M:.2f} (0 = Schwarzschild, 1 = maximal)")
    print(f"  Schwarzschild radius: {renderer.rs:.2f}")
    print(f"  Disk inner radius: {renderer.disk_inner:.2f}")
    print(f"  Disk outer radius: {renderer.disk_outer:.2f}")
    print()

    # Render
    image = renderer.render(camera_distance=25.0, time_offset=0.0)

    # Post-process
    print("Applying post-processing...")
    image = renderer.apply_post_processing(image)

    # Display
    fig, ax = plt.subplots(figsize=(12, 12), facecolor='black')
    ax.imshow(image)
    ax.axis('off')
    ax.set_title('Kerr Black Hole with Accretion Disk - Ray Traced',
                 color='white', fontsize=16, pad=20)

    plt.tight_layout()

    # Save
    output_file = 'blackhole_raytraced.png'
    plt.savefig(output_file, dpi=150, bbox_inches='tight',
                facecolor='black', edgecolor='none')
    print(f"\nImage saved as: {output_file}")

    plt.show()


if __name__ == "__main__":
    main()
